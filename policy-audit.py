"""Offline audit of two Meko/PG evidence releases. No hosted service required."""
from pathlib import Path
import json,hashlib,sys,io,csv,copy,re
from collections import Counter
base=Path(__file__).resolve().parent
if not __debug__: raise SystemExit('Run without -O. The audit needs assertions.')
orders=['%02d'%n for n in range(1,18)]
days=[2,3,4]
# Fixed expectations for order 09, independently tabulated from the scenario texts.
expected09=['KHH','KVV','KVV','KKK','KHH','KHH','KKK','KVH','KVV']
meanings=dict(K='Keep',V='Verify',H='Hold')
edits={'07':'Black','09':'Gold','12':''}
def read(n):return [json.loads(l) for l in (base/n).read_text(encoding='utf-8-sig').splitlines()]
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()
def interpret(src,po,day):
    """Read the source directly, independently of either production implementation."""
    evidence=['PO-'+po,'R2']
    item=next(o for o in src['orders'] if o['id']==po)
    if any(item[k]!=v for k,v in dict(block='B',wing='East',item='Handle').items()) or item['finish']=='Bronze':
        return 'Keep',evidence
    # Local precaution for an incomplete finish specification. R2 does not define it.
    if item['finish'] not in ['Black','Gold','Silver']:return 'Verify',evidence
    applicable=[d for d in src['docs'] if d['order']==po and d['received']<=day and d['effective']<=2]
    by_effective={}
    for doc in applicable:by_effective.setdefault(doc['effective'],[]).append(doc)
    if not by_effective:return 'Verify',evidence
    chosen=by_effective[max(by_effective)]
    evidence+=sorted(d['source'] for d in chosen)
    if any(d['use']!=chosen[0]['use'] for d in chosen):return 'Verify',evidence
    if any(not any(b['doc']==a['doc'] and b['attached'] is True for b in chosen) for a in chosen):return 'Verify',evidence
    return {'Installation':'Hold','Display':'Keep'}[chosen[0]['use']],evidence
def operations(r):
    expect=[]
    def role(name,ops):
        expect.extend(('right-yesterday-'+name,op) for op in ops.split())
    role('buyer','conversation_create artifact_put artifact_get conversation_add_message')
    role('reviewer','conversation_create artifact_get '+'conversation_add_message '*len(r['messages'])+'conversation_get artifact_put artifact_get conversation_add_message')
    role('quality','conversation_create artifact_get artifact_get conversation_add_message conversation_get')
    assert [(s['role'],s['operation']) for s in r['spans']]==expect
    assert all(type(s['micros'])==int and s['micros']>=0 for s in r['spans'])
def audit(r,n,archived=False):
    assert r['case']==n
    src=r['source']; sid=digest(src); msgs=r['messages']
    assert src['rule']=='R2 • From day 2, installed handles on B East must be bronze. Display samples are exempt.'
    assert [o['id'] for o in src['orders']]==orders
    assert len({d['source'] for d in src['docs']})==len(src['docs'])
    if archived:
        data=r['checkpoint']
        assert digest(data)==r['receipt'] and data['sourceKey']==sid
        assert data['batch']==digest(dict(sources=sid,records=[m['value'] for m in msgs]))
        ids=[m['id'] for m in msgs]
    else:
        data=r
        assert r['sourceKey']==sid and r['batch']==digest(msgs)
        assert r['checkpoint']==digest(dict(source=sid,batch=r['batch'],rows=r['rows']))
        a=r['ack']
        assert a['value']==dict(report=r['checkpoint'],source=sid) and a['label']=='Acknowledge checked evidence'
        ids=[a['id']]+[m['id'] for m in msgs]
        operations(r)
    assert len(set(ids))==len(ids) and all(re.fullmatch('[0-9a-f]{32}',s) for s in ids)
    rows=data['rows']
    assert [(x['cutoff'],x['po']) for x in rows]==[(day,po) for day in days for po in orders]
    seen={}; i=0
    for x in rows:
        po=x['po'];day=x['cutoff']
        state,ev=interpret(src,po,day)
        expected={'07':'Hold','12':('Verify' if n>=9 else 'Hold'),'09':meanings[expected09[n%9][day-2]]}.get(po,'Keep')
        assert state==expected==x['computed']==x['recorded'] and x['matches'] is True
        old=seen.get(po); before=old['value'] if old else None
        if before is None or (before['evidence'],before['status'])!=(ev,state):
            m=msgs[i];i+=1;v=m['value']
            assert v['id']==f'D{day}-PO{po}' and v['known']==day and v['order']==po and v['on']==2
            assert v['prior']==(before and before['id']) and v['status']==state and v['evidence']==ev
            assert v['responsible']=='Rules reviewer' and all(v[k] for k in ('reason','next','rejected'))
            assert sorted(v['alternatives']+[state])==['Hold','Keep','Verify']
            assert m['label']==v['id']+(' | evidence '+sid if archived else ' under R2')
            seen[po]=m
        assert x['decision']==seen[po]['value']['id'] and x['message']==seen[po]['id']
    assert i==len(msgs)
    return rows
def failures(r):
    # Perturb a copy in memory. Some probes also rebuild both envelope checksums.
    edits=[('rows',0,'message','0'*32),('rows',0,'cutoff',4),('rows',0,'po','03'),('rows',0,'matches',False),
           ('rows',0,'recorded','Hold'),('rows',0,'computed','Hold'),('rows',0,'decision','D2-PO02'),
           ('messages',1,'id',r['messages'][0]['id']),('messages',0,'label','D2-PO03 under R2'),
           ('spans',0,'role','other'),('spans',0,'micros',-1),('spans',1,'operation','artifact_get'),
           ('value',-1,'evidence',['PO-09','R2']),('value',-1,'prior',None),('value',-1,'status','Keep'),
           ('value',-1,'on',4),('value',-1,'known',3),('value',-1,'alternatives',['Hold','Hold']),
           ('ack',None,'report','x'),('ack',None,'source','x')]
    for table,i,k,bad in edits:
        t=copy.deepcopy(r)
        d=t['ack']['value'] if table=='ack' else t['messages'][i]['value'] if table=='value' else t[table][i]
        assert d[k]!=bad
        d[k]=bad
        if table!='ack':
            t['batch']=digest(t['messages'])
            t['ack']['value']['report']=t['checkpoint']=digest(dict(source=t['sourceKey'],batch=t['batch'],rows=t['rows']))
        try:audit(t,16)
        except AssertionError:continue
        raise AssertionError((table,i,k))
    return len(edits)
def replay(r):
    # Only after the independent check, replay both versions locally. Never treat the old
    # code applied to the contrast inputs as a measured historical Meko run.
    import pipeline,policy_original
    from policy_source import panel
    src=r['source']
    assert src==panel(r['case'])
    values=[m['value'] for m in r['messages']]
    assert values==list(pipeline.decisions(src))
    return {(day,x['order']):x['status'] for day in days for x in policy_original.evaluate(src,day)}
def main():
    old=read('postgres.ndjson')[1:]
    lines=read('policy-runs.ndjson'); head=lines[0]; runs=lines[1:-1]
    assert len(old)==9 and len(runs)==18 and head['devices']==['lo'] and head['uid']!=0
    assert head['modelCalls']==0 and head['database']['socketOnly'] and head['database']['durability']=='on'
    assert lines[-1]==dict(cloud='unlinked',queue=0,counts=918)
    initial=[audit(r,n,True) for n,r in enumerate(old)]
    assert sum(len(r['messages']) for r in old)==161
    def project(rows):return {(x['cutoff'],x['po']):x['computed'] for x in rows}
    source=[project(batch) for batch in initial]
    stale=[(i,day,po) for i,f in enumerate(source) for day,po in f if f[day,po]!=f[2,po]]
    assert len(stale)==14 and {p for i,d,p in stale}=={'09'} and len(set(i for i,d,p in stale))==7
    totals=Counter(x for f in source for x in f.values())
    assert totals==dict(Keep=391,Hold=61,Verify=7)
    assert [sum(f[d,p]=='Keep' for f in source for p in orders) for d in (2,4)]==[135,128]
    table=io.StringIO(newline='');w=csv.writer(table,lineterminator='\n')
    w.writerow('line panel history day order finish original_measured day2_frozen earlier_code_replayed independent current_pg current_meko decision message quality_receipt'.split())
    counts=Counter(); results=Counter(); changed=Counter()
    for n,r in enumerate(runs):
        rows=audit(r,n)
        ref=copy.deepcopy(old[n%9]['source'])
        if n>=9:
            ref['case']='Finish contrast / '+ref['case']
            for o in ref['orders']:
                if o['id'] in edits:o['finish']=edits[o['id']]
        assert r['source']==ref
        previous=replay(r)
        for x in rows:
            d,p=x['cutoff'],x['po']; key=d,p; state=x['computed']
            original=source[n%9][key]
            if n<9 or p not in ('07','09','12'):assert state==original==previous[key]
            else:
                counts[p]+=1
                if state!=previous[key]:changed[p]+=1
                if state!=original:assert p=='12'
            results[n//9,state]+=1
            w.writerow([n+2,'contrast' if n>=9 else 'original',ref['case'],d,'PO-'+p,ref['orders'][int(p)-1]['finish'] or '(missing)',original,source[n%9][2,p],previous[key],interpret(ref,p,d)[0],state,x['recorded'],x['decision'],x['message'],r['ack']['id']])
    assert counts==dict.fromkeys(('07','09','12'),27) and changed=={'07':27,'09':14,'12':27}
    calls=sum(len(r['spans']) for r in runs)
    versions=sum(len(r['messages']) for r in runs)
    assert calls==592 and versions==322
    negative=failures(runs[16])
    grid=base/'policy-grid.csv'
    if '--build' in sys.argv:grid.write_bytes(table.getvalue().encode())
    assert grid.read_bytes()==table.getvalue().encode()
    print('PASS 459 archived results verified directly from documents, message links, immutable case expectations and SQL rows.')
    print('Original panel:',dict(totals),'| 153 initial decisions + 8 revisions. 459 dated positions, one purchase list.')
    print('Frozen day-2 baseline: 445 matches / 14 misses. All misses concern PO-09 in 7 of 9 synthetic histories.')
    print('PASS 918 fresh checks, 459 per panel. Across both panels:',versions,'decision versions,',calls,'application MCP calls, 18 read-back receipts.')
    print('PASS controlled change of finish only on 81 positions. 68 differences from the old code replayed on the SAME contrast inputs:',dict(changed))
    print('PASS altered copies rejected:',negative,'| all 918 grid rows reproduced. No human outcomes measured.')
    print('PASS no new simulated notice, no dispatch. The earlier restart experiment remains separate.')
if __name__=='__main__':main()
