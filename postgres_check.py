"""Independent replay with no database service. Synthetic records only."""
from pathlib import Path
import json,hashlib,copy
from policy_original import fixture,evaluate,decisions
base=Path(__file__).parent
def digest(o):
    return hashlib.sha256(json.dumps(o,sort_keys=True).encode()).hexdigest()
def check(r):
    i=r['case']
    assert r['source']==fixture(i)
    rows=r['checkpoint']['rows']
    assert len(rows)==51 and len(r['messages'])>=17
    assert r['engine']['socketOnly'] and r['engine']['durability']=='on'
    assert r['engine']['started']!=r['pgStartA'] and len(set(r['meko']))==2
    assert digest(r['checkpoint'])==r['receipt'] and r['source']==fixture(i)
    assert digest(r['source'])==r['checkpoint']['sourceKey']
    messages=r['messages']
    assert [x['value'] for x in messages]==list(decisions(r['source']))
    assert len({x['id'] for x in messages})==len(messages)
    assert digest(dict(sources=digest(r['source']),records=[x['value'] for x in messages]))==r['checkpoint']['batch']
    out=[]
    for cutoff in (2,3,4):
        valid=[x for x in messages if x['value']['known']<=cutoff]
        active={x['value']['order']:x for x in valid}
        wanted={x['order']:x['status'] for x in evaluate(r['source'],cutoff)}
        actual=[x for x in rows if x['cutoff']==cutoff]
        assert {x['po']:x['computed'] for x in actual}==wanted
        for x in actual:
            a=active[x['po']]
            assert x['message']==a['id'] and x['decision']==a['value']['id']
            assert x['matches'] and x['computed']==x['recorded']==a['value']['status']
        summary={s:sum(v==s for v in wanted.values()) for s in ('Keep','Verify','Hold')}
        out.append(dict(day=cutoff,counts=summary,order09=active['09'],records=actual))
    allowed=sorted(x['decision'] for x in rows if x['cutoff']==4 and x['computed']=='Keep')
    assert allowed==r['checkpoint']['mock'] and r['prefix']==allowed[0]
    assert len({x['pid'] for x in r['workers']})==2 and sorted(x['fresh'] for x in r['workers'])==[0,len(allowed)-1]
    assert r['uncommittedRows']==r['replayedRows']==r['dispatched']==0
    assert set(r['failedChecks'])=={'alteredDecision','blockedOrder','changedEvidence'} and all(v>0 for v in r['failedChecks'].values())
    return dict(case=r['case'],name=r['source']['case'],days=out,meko=r['meko'],pg=[r['pgStartA'],r['engine']['started']],
        workers=r['workers'],author=r['actor'],reader=r['readBy'],hash=r['receipt'],message=r['pgTrace'],rejections=r['failedChecks'])
if __name__=='__main__':
    assert __debug__
    meta,*runs=map(json.loads,(base/'postgres.ndjson').read_text(encoding='utf-8-sig').splitlines())
    assert meta['interfaces']==['lo'] and type(meta['uid'])==int and meta['uid']>0 and not meta['cloud'] and meta['engine']['socketOnly']
    assert [x['case'] for x in runs]==list(range(9))
    out=[check(x) for x in runs]
    for row in out:print('PASS',row['name'],'D2 → D3 → D4',*[d['order09']['value']['status'] for d in row['days']])
    for mutate in [
        lambda x:x.update(replayedRows=1),lambda x:x['failedChecks'].update(blockedOrder=0),
        lambda x:x['workers'][1].update(fresh=23),lambda x:x['engine'].update(socketOnly=False),
        lambda x:x['source']['docs'][3].update(received=2),lambda x:x['checkpoint']['rows'][8].update(computed='Hold'),
        lambda x:x['checkpoint']['mock'].append('D2-PO07'),lambda x:x['messages'][0].update(id='wrong')]:
        x=copy.deepcopy(runs[0]);mutate(x);x['receipt']=digest(x['checkpoint'])
        try:check(x)
        except AssertionError:continue
        raise AssertionError('changed record passed')
    print('PASS 9 server restarts per service, 459 decisions at dated cutoffs, 161 decision versions, 128 unique simulated notices.')
    print('PASS 9 disconnected transactions left 0 rows, 9 parallel second writers added 0, 27 invalid operations rejected, 8 altered copies refused.')
    print('Boundary: Meko Local + companion PostgreSQL, Unix socket only. No hosted AMP. No external sends.')
    assert sum(len(x['messages']) for x in runs)==161 and sum(len(x['checkpoint']['mock']) for x in runs)==128
    (base/'postgres-data.js').write_text('const DBROWS='+json.dumps(out,separators=(',',':'))+';',encoding='utf8')

