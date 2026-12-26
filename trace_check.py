"""Read-only checks of a disconnected Meko Local run. Rebuild the browser data on success."""
from pathlib import Path
from cold_rejoin import digest
from policy_original import decisions,fixture
from record_calls import question,initial,corrected
import json,copy
root=Path(__file__).resolve().parent
def verify(t):
    assert t['sample']==7 and type(t['uid'])==int and t['uid']>0 and t['interfaces']==['lo'] and t['dispatch']==0
    assert len(set(t['meko']))==2 and t['postgres']['socketOnly'] and t['postgres']['durability']=='on'
    assert t['roleCount']==5 and t['modelRequests']==0
    assert t['original']==fixture(7)
    rows=t['trace']
    assert len(rows)==19 and [x['value'] for x in rows]==list(decisions(fixture(7)))
    assert all(x['label']=='Assess '+x['value']['id'] and x['id'] for x in rows) and len({x['id'] for x in rows})==19
    r=t['corrected']
    assert t['stale']==initial and r['answer']==corrected and t['question']==question
    assert r['source']==digest(t['original']) and t['receipt']==digest(r) and r['lesson']
    order=[x for x in rows if x['value']['order']=='09']
    assert r['sql']==[dict(cutoff=x['value']['known'],computed=x['value']['status'],message=x['id']) for x in order]
    assert [x['computed'] for x in r['sql']]==['Keep','Verify','Hold']
    v=t['tools']
    phases=[('Intake',6),('Assessment',23),('Correction',7),('Restart',4),('Handoff',6)]
    assert [x['phase'] for x in v]==[p for p,n in phases for _ in range(n)]
    assert [x['number'] for x in v]==list(range(1,47))
    assert all(type(x['us'])==int and x['us']>=0 for x in v)
    roles=['buyer','assessor','editor','next-reader','quality']
    assert [x['role'] for x in v]==['buyer']*6+['assessor']*23+['editor']*3+['buyer','editor','buyer','editor']+['next-reader']*6+['quality']*4
    assert len({x['conversation'] for x in v})==5
    for role in roles:assert len({x['conversation'] for x in v if x['role']==role})==1
    assert [x['tool'] for x in v]==(
        ['conversation_create','artifact_put','artifact_get','conversation_add_message','memory_add','conversation_add_message']+
        ['conversation_create','memory_search','artifact_get']+['conversation_add_message']*19+['conversation_get']+
        ['conversation_create','artifact_get','conversation_add_message','memory_update','memory_search','memory_promote','conversation_add_message']+
        ['conversation_create','memory_search','knowledgebase_search','artifact_get']+
        ['artifact_put','artifact_get','conversation_create','artifact_get','conversation_add_message','conversation_get'])
    assert [x['record'] for x in v[9:28]]==[x['id'] for x in rows]
    assert all(v[i-1]['record']==r['memory'] for i in [5,33,35])
    assert [v[i-1]['hits'] for i in [8,34,38,39]]==[1,1,0,1]
    assert all(v[i-1]['record']==r['source'] for i in [2,3,9,31,40])
    assert all(v[i-1]['record']==t['receipt'] for i in [41,42,44])
    assert v[44]['record']==t['ack']
    assert len({x['record'] for x in v if x['tool']=='conversation_add_message'})==24
    return order
def report(t):
    order=verify(t)
    v=t['tools']
    text=['# Order 09 · A correction in five roles','',
        'One synthetic approval history was opened by five deterministic roles on Meko Local. '+str(len(v))+' completed application calls are listed below. Latency is elapsed client time for the tool response. Identity checks, setup probes, transport negotiation and SQL operations are outside these timings. The local index uses embedding and reranking. No generative model was requested.','','## Source check','',
        'Saved reminder before correction — '+t['stale'],'',
        'Shared reminder after correction — '+t['corrected']['answer'],'',
        'The words of both reminders are supplied by the test. The editor checks whether promotion is allowed against the signed records and the SQL projection. Each role is a separate client identity, without a claim of access isolation.','',
        '| Day | Decision | Evidence | Why | Meko message |','|---|---|---|---|---|']
    for x in order:
        d=x['value']
        text.append('| '+str(d['known'])+' | '+d['status']+' | '+', '.join(d['evidence'])+' | '+d['reason']+' | '+x['id']+' |')
    text+=['','## Tool calls','','| Number | Phase | Role | Operation | Milliseconds | Record / matches |','|---|---|---|---|---:|---|']
    for x in v:
        text.append('| '+' | '.join(map(str,[x['number'],x['phase'],x['role'],x['tool'],x['us']/1000,x.get('record',x.get('hits',''))]))+' |')
    return '\n'.join(text)+'\n'
if __name__=='__main__':
    assert __debug__
    t=json.loads((root/'tool-record.json').read_text(encoding='utf-8-sig'))
    text=report(t)
    for change in [
        lambda x:x['tools'].pop(3),lambda x:x['tools'][37].update(hits=1),lambda x:x['tools'][32].update(record='different'),
        lambda x:x['corrected'].update(answer=x['stale']),lambda x:x['corrected']['sql'][1].update(computed='Keep'),
        lambda x:x['trace'][8]['value'].update(status='Hold'),lambda x:x['meko'].__setitem__(1,x['meko'][0]),
        lambda x:x['tools'][38].update(role='buyer'),lambda x:x['tools'][43].update(record='bad')]:
        altered=copy.deepcopy(t);change(altered)
        try:verify(altered)
        except AssertionError:continue
        raise AssertionError('Unexpectedly accepted a changed capture')
    (root/'trail-data.js').write_text('const TRAIL='+json.dumps(t,separators=(',',':'))+';',encoding='utf8')
    (root/'operations.md').write_text(text,encoding='utf8')
    print('PASS 5 roles, 46 application MCP calls, 24 conversation turns, 19 decisions on 17 orders.')
    print('PASS SQL verifies 3 cutoffs for order 09. Same memory updated and promoted. Fresh reviewer found 0 working and 1 knowledge result.')
    print('PASS 9 altered bundles refused. No human performance claim. No actual dispatch.')

