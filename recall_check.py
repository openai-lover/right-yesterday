"""Rebuild the recall viewer from a separate isolated Meko Local experiment."""
from pathlib import Path
import json,hashlib,statistics
from policy_original import fixture,evaluate
base=Path(__file__).parent
v=json.loads((base/'recall.json').read_text(encoding='utf-8-sig'))
def fingerprint(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
assert __debug__ and v['uid']!=0 and v['interfaces']==['lo'] and v['cloudLinked']==False
assert len(set(v['roles']))==3 and len(set(v['serverPids']))==2 and v['dispatch']==0
assert v['promotedHiddenFromWorkingMemory']
rows=v['rows']
assert len(rows)==5 and v['receipt']==fingerprint(dict(records=rows))
assert len(set(x['memoryId'] for x in rows))==len(set(x['knowledgeId'] for x in rows))==len(set(x['ack'] for x in rows))==5
assert [x['decision']['status'] for x in rows]==['Hold','Verify','Verify','Keep','Keep']
for x in rows:
    assert x['origin']==v['roles'][0]
    original=fixture(x['case'])
    assert x['sourceKey']==fingerprint(original)
    assert x['decision']==next(line for line in evaluate(original,x['day']) if line['order']=='09')
    print('PASS',x['topic'],'memory rank',x['memoryRank'],'shared rank',x['kbRank'],'decision',x['decision']['status'])
print('First-rank hits',sum(x['memoryRank']==1 for x in rows),'of 5 before promotion,',sum(x['kbRank']==1 for x in rows),'of 5 after server restart.')
print('Median measured MCP knowledge search',statistics.median(x['recordedMs'] for x in rows),'ms. Five authored questions only. No user speed comparison.')
(base/'recall-data.js').write_text('const PROOF='+json.dumps(dict(meta={k:v[k] for k in ('serverPids','roles')},records=rows),separators=(',',':'))+';',encoding='utf8')
