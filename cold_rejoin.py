"""Reconstruct a procurement audit from an isolated Meko Local service.
A returning process receives only the shared run label. No case number or artifact handles.
"""
import os,sys,subprocess,json,time,hashlib,datetime,secrets,socket
from run_meko import start,stop,job,who,local_check
from pipeline import fixture, decisions

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()

def turns(client):
    info=client.call('conversation_get',include_messages=True)
    msgs=info.get('messages',[])
    assert info['message_count']==len(msgs) and msgs
    assert all(x['conversation_id']==client.conversation for x in msgs)
    assert len({x['message_id'] for x in msgs})==len(msgs)
    return [dict(label=x['input'],value=json.loads(x['output']),id=x['message_id']) for x in msgs]

def read(client,key):
    value=client.load(key)
    assert digest(value)==key
    return value

def expected(records,handle,n):
    assert 0<n<=len(records)
    out=dict(assessments=handle,mock=[],reviews=[])
    old={x['prior'] for x in records if x['prior']}
    for x in records[:n]:
        k=x['id']
        eligible=x['status']=='Keep' and k not in old
        if eligible:out['mock'].append(k)
        out['reviews'].append(dict(id=k,outcome='superseded' if k in old else 'mock logged' if eligible else 'blocked'))
    return out

def validate_checkpoint(row,candidate,facts,handle):
    v=row['value']
    n=v['handled']
    if not isinstance(n,int) or not 0<n<=len(facts):raise ValueError('bad prefix length')
    if row['label']!='Review through '+str(n):raise ValueError('bad trace label')
    if digest(candidate)!=v['checkpoint']:raise ValueError('bad payload digest')
    if candidate!=expected(facts,handle,n) or v['simulated']!=len(candidate['mock']):
        raise ValueError('inconsistent decision prefix')
    return n

def load_trace():
    intake,assessment,review=[who(k) for k in ['intake','assess','review']]
    first,second,third=map(turns,[intake,assessment,review])
    assert len(first)==1 and len(second)>=11
    a=first[0]['value']['source']
    b=second[-1]['value']['results']
    originals=read(intake,a)
    bundle=read(assessment,b)
    facts=[e['value'] for e in second[:-1]]
    assert len(originals['orders'])==first[0]['value']['orders']
    assert all(e['label']==e['value']['id']+' | evidence '+a for e in second[:-1])
    assert second[-1]['value']['count']==len(facts)
    assert bundle==dict(sources=a,records=facts) and facts==list(decisions(originals))
    prev=0
    for row in third:
        candidate=read(review,row['value']['checkpoint'])
        n=validate_checkpoint(row,candidate,facts,b)
        if n<=prev:raise ValueError('non-increasing review history')
        prev=n
    return review,dict(sources=originals,trace=second,reviewTrace=third,sourceKey=a,assessmentKey=b),candidate

def rejoin(wait=False):
    started=time.monotonic()
    client,log,prefix=load_trace()
    n=len(prefix['reviews'])
    facts=[e['value'] for e in log['trace'][:-1]]
    full=expected(facts,log['assessmentKey'],len(facts))
    # Both processes must read the same persisted prefix before either is released.
    if wait:
        print('READY',flush=True)
        assert sys.stdin.readline().strip()=='WRITE'
    key=client.store('review-checkpoint',full)
    ack=client.trace('Review through '+str(len(facts)),dict(checkpoint=key,handled=len(facts),simulated=len(full['mock'])))
    print(json.dumps(dict(pid=os.getpid(),loaded=n,final=len(facts),key=key,ack=ack,conversation=client.conversation,
        mockBefore=len(prefix['mock']),mockAfter=len(full['mock']),ms=round((time.monotonic()-started)*1000))),flush=True)

def worker(mode):
    # Only the opaque run label crosses the application boundary.
    env={k:v for k,v in os.environ.items() if not k.startswith('RY_') or k=='RY_BATCH'}
    return subprocess.Popen([sys.executable,'-B',__file__,mode],env=env,stdout=subprocess.PIPE,stdin=subprocess.PIPE,stderr=subprocess.PIPE,text=True)

def finish(p):
    out,err=p.communicate(timeout=20)
    if p.returncode!=0:raise RuntimeError('Worker failed '+err[-420:])
    return json.loads(out)

def test(case):
    global server
    os.environ['RY_BATCH']='cold-'+secrets.token_hex(5)
    s=job('intake',case)
    o=job('assess-stop',case,s['artifact'])
    c=job('review-stop',case,o['artifact'])
    before=server.pid
    stop(server)
    server=start()
    assert before!=server.pid
    pair=[worker('race') for _ in range(2)]
    for p in pair:assert p.stdout.readline().strip()=='READY'
    for p in pair:p.stdin.write('WRITE\n');p.stdin.flush()
    race=[finish(p) for p in pair]
    repeat=finish(worker('return'))
    review,log,cp=load_trace()
    assert len(log['reviewTrace'])==2
    assert len({p['pid'] for p in race+[repeat]})==3
    assert {x['loaded'] for x in race}=={1}
    assert {x['key'] for x in race+[repeat]}=={digest(cp)}
    assert {x['conversation'] for x in race+[repeat]}=={c['conversation']}
    assert repeat['loaded']==repeat['final']==len(cp['reviews'])
    assert log['sources']==fixture(case) and log['sourceKey']==s['artifact'] and log['assessmentKey']==o['artifact']
    assert log['reviewTrace'][0]['value']['checkpoint']==c['artifact']
    # A validly stored final object with an invalid mock ledger must still be refused.
    altered=json.loads(json.dumps(cp));altered['mock'][0]='D2-PO07'
    k=review.store('bad-trial',altered)
    review.trace('Review through '+str(len(cp['reviews'])),dict(checkpoint=k,handled=len(cp['reviews']),simulated=len(cp['mock'])))
    p=worker('return')
    out,err=p.communicate(timeout=20)
    assert p.returncode!=0 and 'inconsistent decision prefix' in err and not out
    assert len(turns(review))==3
    return dict(case=case,serverBefore=before,serverAfter=server.pid,initial=[s,o,c],pair=race,repeat=repeat,log=log,
        checkpoint=cp,rejected=dict(case='A stored mock list contains an action for held PO07',pid=p.pid,
            exit=p.returncode,turnsBefore=3,turnsAfter=3,hash=k),externalDispatch=0)

if __name__=='__main__':
    local_check()
    mode=sys.argv[1]
    if mode in ('race','return'):
        rejoin(mode=='race')
    elif mode in ('full','trial'):
        server=start()
        try:
            print(json.dumps(dict(engine=subprocess.check_output(['meko','--version'],text=True).splitlines()[0],
                utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),interfaces=[k for _,k in socket.if_nameindex()],
                uid=os.getuid(),sharedInputs=['run label'],cloudLinked=False)),flush=True)
            for i in range(9 if mode=='full' else 1):
                print(json.dumps(test(i)),flush=True)
        finally:stop(server)
    else:raise ValueError(mode)
