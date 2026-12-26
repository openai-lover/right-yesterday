"""Independent expected outcomes and negative controls for the offline verifier."""
import json, copy, sys, io, contextlib
from pathlib import Path
from analysis_case import simulate
from pipeline import fixture, decide
import verify

data=json.loads(Path(__file__).with_name('verification.json').read_text(encoding='utf8'))
expected=['KHH','KVV','KVV','KKK','KHH','KHH','KKK','KVH','KVV']
codes={'K':'Keep','H':'Hold','V':'Verify'}
for c,labels in zip(data['cases'],expected):
    for n,label in enumerate(labels):
        latest={v['order']:v['status'] for v in c['decisions'] if v['known']<=n+2}
        assert len(latest)==17
        for key,state in latest.items():
            assert state==('Hold' if key in ('07','12') else codes[label] if key=='09' else 'Keep')
print('PASS 459 order decisions against manually stated expected outcomes for 27 cutoffs.')
count=0
for use in ('Display','Installation','Conflict','Missing'):
    for applies in range(1,5):
        for when in range(1,5):
            result=simulate(dict(kind=use,applies=applies,when=when))
            for day in [2,3,4]:
                active=[v for v in result['decisions'] if v['order']=='09' and v['known']<=day][-1]
                # Original signed D1 applies on day 1. An equally early installation claim conflicts with D1.
                if when>day or applies>2 or use=='Display':expected='Keep'
                elif applies==1 or use in ('Conflict','Missing'):expected='Verify'
                else:expected='Hold'
                assert active['status']==expected,(use,applies,when,day,active)
                count+=1
print('PASS',count,'day, effective date, receipt date and approval combinations for order 09.')
base=fixture(0)
order=base['orders'][8]
base['docs']=[]
assert decide(base,order,3)['status']=='Verify'
print('PASS no approvals means Verify. No permission to act.')
def wrong(case,change):
    folder=copy.deepcopy(data)
    change(folder['cases'][case])
    verify.load=lambda:folder
    try:
        with contextlib.redirect_stdout(io.StringIO()):verify.main()
    except (AssertionError,KeyError,ValueError,IndexError,TypeError):
        return
    raise AssertionError('An altered record passed the verifier')
def reject_writes(*args,**kwargs):raise RuntimeError('Verification tried to save a changed archive')
Path.write_text=reject_writes
for mutate in [
 lambda c:c.pop('sources'),
 lambda c:c['events'][3].update(resumedFrom='invalid'),
 lambda c:c['events'][4].update(conversation='wrong'),
 lambda c:c['events'][1].update(exit=0),
 lambda c:c['decisions'][8].update(status='Hold'),
 lambda c:c['checkpoint']['mock'].append('D2-PO09'),
 lambda c:c['checkpoint']['mock'].append(c['checkpoint']['mock'][0]),
 lambda c:c['checkpoint']['reviews'].pop(),
 lambda c:c.update(serverRestarted=False)
]:wrong(0,mutate)
print('PASS 9 modified evidence bundles rejected before output. No writes.')
