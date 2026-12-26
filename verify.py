"""Rebuild reports from verified artifact reads and compare every decision with the local rules."""
from pathlib import Path
import json,sys,hashlib
from policy_original import dbat,put,rows,write_report,decisions,fixture,decide
ROOT=Path(__file__).resolve().parent
def fingerprint(data):return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
def load():
    if len(sys.argv)==2:
        meta,*cases=map(json.loads,Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines())
        return dict(meta=meta['meta'],cases=sorted(cases,key=lambda c:c['case']))
    return json.loads((ROOT/'verification.json').read_text(encoding='utf8'))
def main():
    output=load()
    assert output['meta']['cloudLinked'] is False and output['meta']['interfaces']==['lo']
    assert len(output['cases'])==9
    n=t=notices=0
    checks=[]
    for i,c in enumerate(output['cases']):
        assert c['case']==i and c['verified'] and c['serverRestarted']
        original=c['sources']
        assert original==fixture(i)
        events=c['events']
        assert len({v['pid'] for v in events})==5
        assert [v['exit'] for v in events]==[0,72,73,0,0]
        assert events[2]['artifact']==events[3]['resumedFrom']
        assert events[3]['artifact']==events[4]['resumedFrom']==events[4]['artifact']
        assert events[2]['conversation']==events[3]['conversation']==events[4]['conversation']
        assert events[3]['turns']==events[4]['turns'] and c['replayAdded']==0
        assert events[0]['artifact']==fingerprint(original)
        saved={'sources':events[0]['artifact'],'records':c['decisions']}
        assert events[1]['artifact']==fingerprint(saved)
        assert c['decisions']==list(decisions(original))
        assert fingerprint(c['checkpoint'])==events[-1]['artifact']
        subset={'assessments':events[1]['artifact'],'mock':c['checkpoint']['mock'][:1],'reviews':c['checkpoint']['reviews'][:1]}
        assert fingerprint(subset)==events[2]['artifact']
        for d in [2,3,4]:
            at=[v for v in c['decisions'] if v['known']<=d]
            prior={v['prior'] for v in at}
            active=[v for v in at if v['id'] not in prior]
            assert len(active)==17
            for rec in active:
                line=next(v for v in original['orders'] if v['id']==rec['order'])
                audit=decide(original,line,d)
                for key in ['status','reason','evidence','next']:assert rec[key]==audit[key]
            valid=[v['id'] for v in active if v['status']=='Keep']
            checks.append({'case':i,'day':d,'orders':len(active),'eligible':len(valid),'status':next(v['status'] for v in active if v['order']=='09')})
            if d==4:assert valid==c['checkpoint']['mock']
        n+=len(c['decisions']);t+=len(events);notices+=len(valid)
        print('PASS',original['case'],'five process IDs, two forced exits, server restart, three dates, four artifact payloads verified, notices',len(valid),'replay +0')
        if i==0:
            db=dbat(':memory:')
            put(db,'records','batch',original)
            for v in c['decisions']:put(db,'checks',v['id'],v)
            for v in c['checkpoint']['reviews']:put(db,'reviews',v['id'],v)
            for k in valid:put(db,'mock',k,{'id':k,'action':'simulated only'})
            write_report(db,ROOT/'audit.md');db.close()
    print('PASS',len(output['cases']),'isolated synthetic cases,',n,'decision versions,',t,'worker executions,',notices,'simulated actions, no dispatch')
    serial=json.dumps(output,ensure_ascii=False)
    assert not any(term in serial.lower() for term in ['"token"', 'authorization','"password"','private key','bearer '])
    (ROOT/'cutoff.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
    (ROOT/'verification.json').write_text(json.dumps(output,indent=1),encoding='utf8')
    (ROOT/'evidence.js').write_text('const ARCHIVE='+serial+';',encoding='utf8')
if __name__=='__main__':main()
