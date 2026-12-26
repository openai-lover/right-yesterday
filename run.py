"""Build the offline, self-contained replay and audit from fresh, local role runs."""
import tempfile,copy,random,subprocess,sys,json,csv
from pathlib import Path
from pipeline import CASES,STATES,fixture,evaluate,decisions,dbat,one,rows,write_report,put
BASE=Path(__file__).resolve().parent
def run_role(db,stage,case=0,expected=0):
    rv=subprocess.run([sys.executable,'-S',str(BASE/'pipeline.py'),stage,str(db),str(case)],timeout=15)
    if rv.returncode!=expected:
        raise RuntimeError((stage,expected,rv.returncode))
def check_order_cutoff():
    rng=random.Random(129)
    expected=['Hold','Verify','Verify','Keep','Hold','Hold','Keep','Verify','Verify']
    results=[]
    for case in range(len(CASES)):
        data=fixture(case)
        observed=[]
        for cut in (2,3,4):
            current=evaluate(data,cut)
            target='Keep' if cut==2 else 'Hold' if case==7 and cut==4 else expected[case]
            assert len(current)==17 and current[8]['status']==target,(case,cut,current[8])
            assert [d['order'] for d in current if d['status']=='Hold']==(['07','09','12'] if target=='Hold' else ['07','12'])
            assert [d['order'] for d in current if d['status']=='Verify']==(['09'] if target=='Verify' else [])
            for j in range(10):
                alt=copy.deepcopy(data)
                if j==0:
                    alt['docs'].reverse()
                else:
                    rng.shuffle(alt['docs'])
                assert evaluate(alt,cut)==current
            observed.append([sum(v['status']==s for v in current) for s in STATES])
            results.append(dict(case=case,known=cut,expected=target,actual=current[8]['status'],counts=observed[-1],permutations=10,passed=True))
        print('PASS',CASES[case],'D2/D3/D4 [Keep, Hold, Verify]',observed)
    assert len(list(decisions(fixture(0))))==18
    return results

def trial(case,halt):
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'run.db'
        run_role(path,'intake',case)
        run_role(path,'assess-stop' if halt=='assessment' else 'assess',case,72 if halt=='assessment' else 0)
        db=dbat(path)
        sources=one(db,'records','batch')
        earlier=rows(db,'checks')
        if halt=='notice':
            run_role(path,'review-stop',case,73)
            assert len(rows(db,'mock'))==1 and len(rows(db,'reviews'))==0
        trace=[]
        for k in range(3):
            if k:
                run_role(path,'review',case)
            trace.append(dict(checks=len(rows(db,'checks')),reviews=len(rows(db,'reviews')),notices=len(rows(db,'mock'))))
        assert trace[1]==trace[2]
        assert rows(db,'checks')==earlier
        latest={d['order']:d for d in earlier}
        allowed={d['id'] for d in latest.values() if d['status']=='Keep'}
        assert {m['id'] for m in rows(db,'mock')}==allowed
        if case==0:
            assert 'D2-PO09' not in allowed and len(allowed)==14
        assert len(rows(db,'reviews'))==len(earlier)
        if case==0 and halt=='assessment':
            write_report(db,Path('sqlite-audit.md'))
            Path('traces.json').write_text(json.dumps({'decisions':earlier,'notices':rows(db,'mock'),'reviews':rows(db,'reviews'),
                'operations':db.execute('select * from operations').fetchall()},indent=2),encoding='utf8')
        db.close()
        print('PASS',CASES[case],halt,'stop -> fresh review -> repeat',trace)
        return dict(name=CASES[case],sources=sources,trace=earlier,recovery=trace)
def main():
    results=check_order_cutoff()
    batch=[trial(i,'assessment') for i in range(len(CASES))]
    second=trial(0,'notice')
    payload=dict(cases=batch,afterNotice=second['recovery'])
    Path('sqlite-evidence.js').write_text('const DATA='+json.dumps(payload,separators=(',',':'))+';\n',encoding='utf8')
    Path('tests.json').write_text(json.dumps(results,indent=2),encoding='utf8')
    with open('history.csv','w',encoding='utf8',newline='') as f:
        fields=batch[0]['sources']['docs'][0].keys()
        w=csv.DictWriter(f,fieldnames=['case',*fields])
        w.writeheader()
        for example in batch:
            for doc in example['sources']['docs']:
                w.writerow(dict(case=example['name'],**doc))
    print('PASS 9 cases × 3 dates × 10 orderings. 10 isolated recovery trials. No duplicate simulated notices.')
if __name__=='__main__':
    main()
