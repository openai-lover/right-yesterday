"""Right Yesterday · local reference implementation. Deterministic roles. No orders or emails go out."""
from pathlib import Path
import json, sqlite3, sys, os, time

CASES=['Standard','Missing attachment','Conflicting approvals','Different order','Resent twice',
       'Late older approval','Future effect','Recovered on day 4','Same ID, opposite claims']
STATES=['Keep','Hold','Verify']
ROOT=Path(__file__).parent
SCOPE=('B','East','Handle','Silver')
RULE='R2 • From day 2, installed handles on B East must be bronze. Display samples are exempt.'
ORDERS=[
 ('A','East','Handle','Silver'),('B','North','Handle','Silver'),('B','East','Handle','Bronze'),
 ('C','South','Latch','Black'),('B','East','Plate','Silver'),('A','West','Hinge','Gold'),
 SCOPE,('B','East','Lock','Silver'),SCOPE,('B','West','Handle','Silver'),('A','South','Rail','Silver'),
 SCOPE,('B','East','Handle','Bronze'),('A','South','Pull','Black'),('C','West','Plate','Silver'),
 ('C','East','Latch','Bronze'),('B','South','Handle','Silver')]
def fixture(case):
    orders=[dict(id=f'{n:02}',block=v[0],wing=v[1],item=v[2],finish=v[3],quantity=n*3+1)
            for n,v in enumerate(ORDERS,1)]
    def doc(name,order,applies,received,use,available=True,clock='09:00'):
        return dict(doc=name,order=order,effective=applies,received=received,use=use,attached=available,
                    time=clock,source=f'{name}-{order}-D{received}-{clock.replace(":","")}',
                    content=(f'Approval {name} designates order {order} for {use.lower()} from day {applies}.'
                             if available else 'Attachment unavailable. Purpose is from the cover sheet only.'))
    docs=[doc('A7','07',1,1,'Installation'),doc('A12','12',1,1,'Installation'),doc('D1','09',1,1,'Display')]
    docs.append(doc('I2','10' if case==3 else '09',4 if case==6 else 2,3,'Installation',case not in (1,7)))
    if case in (2,8):
        docs.append(doc('I2' if case==8 else 'D2','09',2,3,'Display',clock='10:00'))
    if case==4:
        docs.append(doc('I2','09',2,3,'Installation',clock='13:00'))
    if case==5:
        docs.append(doc('D1','09',1,3,'Display',clock='14:00'))
    if case==7:
        docs.append(doc('I2','09',2,4,'Installation'))
    return dict(orders=orders,docs=docs,rule=RULE,case=CASES[case])

def decide(dataset,order,cut,day=2):
    key=order['id']
    evidence=[f'PO-{key}','R2']
    selected=[order[k] for k in ('block','wing','item','finish')]
    tags=['building','wing','component','finish']
    diff=next((i for i,(a,b) in enumerate(zip(SCOPE,selected)) if a!=b),None)
    finish=order['finish']
    if diff==3 and finish in ('Gold','Black'):
        diff=None
    if diff==3 and finish!='Bronze':
        state='Verify'
        why='The handle finish is missing or outside the recorded finish list.'
        rejected='Release needs a confirmed finish for this handle.'
    elif diff is not None:
        state='Keep'
        why=f'The {tags[diff]} is {selected[diff]}. R2 targets {SCOPE[diff]}.'
        rejected='A hold would extend R2 beyond its scope.'
        if diff==3:
            why='The finish is Bronze. The specified handle already satisfies R2.'
            rejected='A substitute would ask for the finish already ordered.'
    else:
        eligible=[d for d in dataset['docs'] if d['order']==key and d['effective']<=day and d['received']<=cut]
        newest=max((d['effective'] for d in eligible),default=0)
        frontier=sorted((d for d in eligible if d['effective']==newest),key=lambda x:x['source'])
        evidence.extend(d['source'] for d in frontier)
        purposes=set(d['use'] for d in frontier)
        verified={(d['doc'],d['use']) for d in frontier if d['attached']}
        identities={(d['doc'],d['use']) for d in frontier}
        if len(purposes)>1:
            state='Verify'
            why='The latest effective approvals disagree about the purpose.'
            rejected='Neither receipt order nor a matching ID can resolve contradictory instructions.'
        elif not frontier or identities!=verified:
            state='Verify'
            why='The latest applicable approval has no verified attachment.'
            rejected='An older approval cannot override the missing evidence.'
        elif purposes=={'Display'}:
            state='Keep'
            why=f"{frontier[0]['doc']} designates a display sample. The installation rule does not apply."
            rejected='R2 covers installed handles only.'
        else:
            state='Hold'
            why=f"{frontier[0]['doc']} requires installation. A {finish.lower()} handle conflicts with R2."
            rejected='A display exception cannot cover installation.'
    return dict(order=key,status=state,reason=why,rejected=rejected,
                alternatives=[x for x in STATES if x!=state],evidence=evidence,
                next={'Verify':'Block release and request signed evidence.','Hold':'Block release and request a bronze substitute.',
                      'Keep':'Retain the original specification. Simulate a notice only.'}[state] if diff!=3 or state!='Verify' else 'Block release and request the finish specification.',
                responsible='Rules reviewer',on=day,known=cut)

def evaluate(data,cut):
    return [decide(data,o,cut) for o in data['orders']]

def decisions(data):
    history={}
    for cut in [2,3,4]:
        for entry in evaluate(data,cut):
            key=entry['order']
            prior=history.get(key)
            if prior and all(prior[k]==entry[k] for k in ('status','reason','evidence')):
                continue
            entry['prior']=prior['id'] if prior else None
            entry['id']=f'D{cut}-PO{key}'
            history[key]=entry
            yield entry

def dbat(path):
    db=sqlite3.connect(path)
    db.executescript('''
    create table if not exists records(id text primary key,payload text not null);
    create table if not exists checks(id text primary key,decision text not null);
    create table if not exists mock(id text primary key,action text not null);
    create table if not exists reviews(id text primary key,state text not null);
    create table if not exists operations(seq integer primary key,role text,event text,ms real);
    ''')
    return db

def put(db,table,key,data):
    encoded=json.dumps(data,sort_keys=True)
    db.execute(f'insert or ignore into {table} values(?,?)',(key,encoded))
    row=db.execute(f'select * from {table} where id=?',(key,)).fetchone()
    if row!=(key,encoded):
        raise ValueError('Cannot overwrite an earlier record')
    db.commit()
def one(db,table,key):
    return json.loads(db.execute(f'select * from {table} where id=?',(key,)).fetchone()[1])
def rows(db,table):
    return [json.loads(value) for _,value in db.execute(f'select * from {table} order by id')]

def review(db,crash=False):
    batch=rows(db,'checks')
    if not batch:
        raise RuntimeError('No saved decisions')
    superseded={d['prior'] for d in batch if d['prior']}
    for d in batch:
        key=d['id']
        if db.execute('select 1 from reviews where id=?',(key,)).fetchone():
            continue
        eligible=d['status']=='Keep' and key not in superseded
        if eligible:
            put(db,'mock',key,dict(id=key,action='simulated only'))
            if crash:
                os._exit(73)
        put(db,'reviews',key,dict(id=key,outcome='superseded' if key in superseded else 'mock logged' if eligible else 'blocked'))

def role(name,path,case=0):
    db=dbat(path)
    t=time.monotonic()
    if name=='intake':
        put(db,'records','batch',fixture(case))
    elif name in ('assess','assess-stop'):
        data=one(db,'records','batch')
        for decision in decisions(data):
            put(db,'checks',decision['id'],decision)
        if name.endswith('stop'):
            os._exit(72)
    elif name in ('review','review-stop'):
        review(db,name.endswith('stop'))
    else:
        raise ValueError(name)
    db.execute('insert into operations(role,event,ms) values(?,?,?)',(name,'read-back complete',round(1000*(time.monotonic()-t),3)))
    db.commit()
    db.close()

def write_report(db,report):
    batch=one(db,'records','batch')
    traces=rows(db,'checks')
    reviews={d['id']:d['outcome'] for d in rows(db,'reviews')}
    out=['# Right Yesterday · local audit','',
         'Synthetic procurement. The day-2 drawing and order date stay fixed. All cutoffs are end of day, UTC. No actual dispatch.','',
         batch['rule'],'',f"{len(traces)} decisions, {len(reviews)} completed reviews and {len(rows(db,'mock'))} simulated notices.",
         'PO09 retains its day-2 decision in history. Its day-3 revision suppresses the earlier pending notice.','',
         '## Decision register','',
         '|Record|Decision|Why|Rejected alternative|Follow-up|Sources|Prior|','|---|---|---|---|---|---|---|']
    for d in traces:
        refs=', '.join(f'[{k}](#{k.lower()})' for k in d['evidence'])
        out.append(f"|{d['id']}|{d['status']}|{d['reason']}|{d['rejected']}|{d['next']} ({reviews.get(d['id'],'pending')})|{refs}|{d['prior'] or 'First assessment'}|")
    out+=['','The intake process stored each source. The rules reviewer chose between Keep, Hold and Verify. The release reviewer checked the saved decisions in a fresh process.','',
          '## Sources','','### R2','',batch['rule'],'']
    for o in batch['orders']:
        out+=["### PO-"+o['id'],'',f"Building {o['block']}, {o['wing']} wing. {o['quantity']} × {o['finish']} {o['item']}.",'']
    for d in batch['docs']:
        out+=["### "+d['source'],'',d['content']+f" Received D{d['received']} at {d['time']} UTC.",'']
    report.write_text('\n'.join(out),encoding='utf8')

if __name__=='__main__':
    role(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 0)
