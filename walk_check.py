"""Check packaged browser data against the original private records. Standard library only."""
from pathlib import Path
import json, hashlib, re

root=Path(__file__).resolve().parent
def text(name):
    return (root/name).read_text(encoding='utf-8-sig')
def doc(name):
    return json.loads(text(name))
def nd(name):
    return [json.loads(s) for s in text(name).splitlines() if s]
def digest(p):
    with (root/p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    if not __debug__:
        raise ValueError('Run Python without optimization.')
    result=doc('walk-audit.json')
    for name,value in result['sha256'].items():
        assert digest(name)==value,name
    D=json.loads(text('walk-source.js').removeprefix('const D='))
    checks=doc('walk-ui.json')
    video=doc('walk-log.json')
    assert not any(checks[x] for x in ('flags','errors','requests'))
    assert {x['width'] for x in checks['tests']}=={320,390,768,1440,1600}
    assert not video['errors'] and not video['requests']
    assert video['fps']==24 and video['frames']==24*video['seconds']
    assert digest('demo.mp4') in text('film-check.txt')
    shots=video['scenes']
    assert all(b['first']==a['last']+1 for a,b in zip(shots,shots[1:]))
    assert shots[-1]['last']+1==video['frames']
    assert all(x['first']<=a['frame']<=x['last']+1 for x in shots for a in x['actions'])
    assert all(x['caption'] in text('demo.vtt') for x in shots)
    if 'counts' in D:
        head,*runs=nd('sdk-matrix.ndjson')
        assert len(runs)==60 and D['run']==runs[0] and D['earlier']==runs[1] and D['lost']==runs[4]
        assert [x['spec']['a'] for x in runs[:6]]==[47]*6 and [x['spec']['b'] for x in runs[:6]]==[38]*6
        duplicates=[0,0,0]
        for r in runs:
            for e in r['events']:
                if e['type']=='receipt':
                    rows=e['record']['events'][-1]['store']['rows']
                    duplicates[e['i']]+=int(sum(k=='A' for _,k,_ in rows)>1)
        assert duplicates==D['counts']['duplicates']==[0,20,0]
        records=[e['record']['events'] for e in runs[0]['events'] if e['type']=='receipt']
        _,split,atomic=records
        assert split[0]['reply']['crash'] and 'receipt' not in split[0]['reply']
        assert split[0]['store']['rows']==[[1,'A',47]] and not split[0]['store']['index']
        assert not atomic[0]['store']['rows'] and not atomic[0]['store']['index']
        assert [x['reply']['receipt'] for x in split[1:4]]==[2,3,3]
        assert [x['reply']['receipt'] for x in atomic[1:4]]==[1,2,2]
        inv=next(x for x in runs[0]['events'] if x['type']=='reclaimed')
        flatten=lambda m:{v for rr in m.values() for v in rr}
        before,after=map(flatten,[inv['before'],inv['after']])
        owned={t['id'] for t in inv['owned']}
        assert (len(before),len(owned),len(after))==(15,10,4)
        assert before-after-owned=={runs[0]['events'][1]['frozen']} and not after&owned
        assert inv['after']==runs[0]['events'][0]['protected']
        assert (len(shots),video['seconds'],checks['checks'])==(14,95,70)
        print('PASS verified SDK cases, duplicate counts, reply sequence and full inventory.')
    else:
        run=doc('tool-record.json')
        assert run==D['run']
        _,control,*other=nd('postgres.ndjson')
        assert control['case']==0
        assert D['control']['messages']==[x for x in control['messages'] if x['value']['order']=='09']
        assert D['control']['paper'] in control['source']['docs']
        assert D['control']['paper']['attached']
        assert all(control[k]==v for k,v in D['queue'].items())
        assert sorted(w['fresh'] for w in control['workers'])==[0,13]
        assert not control['dispatched'] and not control['replayedRows']
        trace=[x for x in run['trace'] if x['value']['order']=='09']
        assert [x['value']['status'] for x in trace]==['Keep','Verify','Hold']
        assert [x['value']['on'] for x in trace]==[2,2,2]
        assert [(x['value']['known'],x['value']['status'],x['id']) for x in trace]==[(a['cutoff'],a['computed'],a['message']) for a in run['corrected']['sql']]
        tools={x['number']:x for x in run['tools']}
        assert tools[38]['hits']==0 and tools[39]['hits']==1
        assert tools[5]['record']==tools[33]['record']==tools[35]['record']
        assert tools[9]['record']==tools[40]['record']==run['corrected']['source']
        assert tools[41]['record']==tools[44]['record']==run['receipt'] and tools[45]['record']==run['ack']
        assert shots[14]['actions'][0]['action']=='[data-pick=Hold]' and shots[-1]['actions'][0]['action']=='#inspect'
        assert (len(shots),video['seconds'],checks['checks'])==(19,133,120)
        print('PASS Meko memory, original artifact, dated SQL comparisons, recorded handoff and separate queue.')
    print('PASS',len(shots),'steps,',video['frames'],'frames and',checks['checks'],'browser states.')
if __name__=='__main__':
    main()
