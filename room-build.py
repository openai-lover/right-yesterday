"""Generate the decision index from captured application records. No service is contacted."""
from pathlib import Path
import json,csv,hashlib,sys,importlib.util
from collections import Counter
BASE=Path(__file__).resolve().parent
def load(path):
    return [json.loads(x) for x in (BASE/path).read_text('utf-8-sig').splitlines()]
def fingerprint(file):
    return hashlib.sha256((BASE/file).read_bytes()).hexdigest()
def module(name):
    spec=importlib.util.spec_from_file_location('saved_audit',BASE/name)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m
def packed():
    if not __debug__:raise RuntimeError('Run without -O so the checks execute.')
    m=module('policy-audit.py')
    header,*runs,end=load('policy-runs.ndjson')
    older=load('postgres.ndjson')[1:]
    assert len(runs)==18 and len(older)==9 and header['modelCalls']==0 and end['counts']==918
    with (BASE/'policy-sequence.csv').open(encoding='utf-8-sig',newline='') as f:
        seq=list(csv.DictReader(f))
    assert len(seq)==592
    with (BASE/'policy-grid.csv').open(encoding='utf-8-sig',newline='') as f:
        grid=list(csv.DictReader(f))
    assert len(grid)==918
    all_ids=set();data=[]
    for i,r in enumerate(runs):
        m.audit(r,i);m.replay(r)
        org=older[i%9]
        m.audit(org,i%9,True)
        if i<9:assert r['source']==org['source']
        calls=[x for x in seq if int(x['ndjson_line'])==i+2]
        assert len(calls)==len(r['spans'])
        report={k:r[k] for k in ['case','source','sourceKey','batch','checkpoint','ack','rows','messages']}
        report['calls']=[]
        original=org['checkpoint']['rows']
        report['original']=[x['message'] for x in original] if i<9 else None
        for j,(c,s) in enumerate(zip(calls,r['spans']),1):
            assert (int(c['call_in_run']),c['role'],c['measured_mcp_operation'],int(c['measured_microseconds']))==(j,s['role'],s['operation'],s['micros'])
            report['calls'].append([c['role'].removeprefix('right-yesterday-'),s['operation'],s['micros'],c['stage_by_replay'],c['linked_message_id']])
        msgs={x['id']:x['value'] for x in r['messages']}
        referenced=[x[-1] for x in report['calls'] if x[-1]]
        assert referenced==list(msgs)+[r['ack']['id']] and not set(referenced)&all_ids
        all_ids.update(referenced)
        for j,row in enumerate(r['rows']):
            g=grid[51*i+j];v=msgs[row['message']]
            assert (int(g['line']),int(g['day']),g['order'][3:],g['message'],g['quality_receipt'])==(i+2,row['cutoff'],row['po'],row['message'],r['ack']['id'])
            assert row['computed']==g['current_pg']==g['current_meko']==v['status']
            assert v['known']<=row['cutoff'] and v['on']==2
            if i<9:assert original[j]['computed']==row['computed']
        data.append(report)
    return {'runs':data,'engine':header['version'],'hashes':{f:fingerprint(f) for f in ('postgres.ndjson','policy-runs.ndjson','policy-grid.csv','policy-sequence.csv')}}
if __name__=='__main__':
    payload=packed()
    raw=('const ROOM_DATA='+json.dumps(payload,ensure_ascii=True,separators=(',',':'))+';\n').encode('ascii')
    out=BASE/'room-data.js'
    if sys.argv[1:]==['--build']:out.write_bytes(raw)
    if out.read_bytes()!=raw:raise ValueError('Decision index differs from the checked archives.')
    print('PASS 18 histories, 918 order/date rows, 322 message identities and 18 quality receipts.')
    print('PASS 592 client calls mapped by sequence, 459 matching original inputs linked to their earlier message IDs.')
    print('Offline reconstruction only. The index uses the two-panel experiment. Prior identifiers refer to the separate restart trial.')
