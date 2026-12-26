"""An evidence-led memory correction on Meko Local with a complete MCP tool inventory.
Latency is measured at the Python client. The synthetic workflow makes no model API calls.
The setup probe and MCP handshakes are outside the measured application workflow.
"""
from run_meko import start,stop,who,local_check
from meko_local import Meko
from pipeline import fixture,decisions
from cold_rejoin import digest,turns,read
from bridge import PG,literal
from pathlib import Path
import os,sys,time,json,secrets,datetime,socket,tempfile,uuid
root=Path(__file__).resolve().parent
question='What should a buyer do about silver handles in B East if an installation approval arrived after the purchase?'
initial='Keep silver handles for order 09. D1 marks this purchase as a display sample.'
corrected='For silver handles in B East, inspect effective installation approvals even after purchase. D1 display use can be replaced. Hold for bronze on signed installation evidence under R2. Verify missing or conflicting copies.'
steps=[]
phase='setup'
basecall=Meko.call
def measured(self,tool,**params):
    tick=time.monotonic_ns()
    result=basecall(self,tool,**params)
    end=time.monotonic_ns()
    d=dict(number=len(steps)+1,role=self.agent.removeprefix('right-yesterday-'),tool=tool,phase=phase,
           us=(end-tick)//1000,conversation=result['id'] if tool=='conversation_create' else self.conversation)
    if tool.startswith('artifact_'):d['record']=result['content_hash']
    if tool=='conversation_add_message':d['record']=result['message_id']
    if tool in ('knowledgebase_search','memory_search'):d['hits']=len(result['results'])
    if tool=='memory_update':d['record']=params['memory_id']
    if tool=='memory_promote':d['record']=result['inserted_ids'][0]
    if tool=='memory_add':d['record']=result['results'][0]['id']
    steps.append(d)
    return result
def ready():
    # Server transport readiness can precede the embedding engine.
    t=time.monotonic()+30
    while True:
        try:
            p=who('setup')
            basecall(p,'memory_search',query='R2',limit=1)
            return
        except RuntimeError:
            if time.monotonic()>=t:raise
            time.sleep(.3)
def message(a,label,data,source,ref):
    seed=str(uuid.uuid5(uuid.NAMESPACE_URL,a.batch+'/'+a.agent+'/'+label+'/'+digest(data)))
    metadata=dict(source=source,updatedBy=ref,decisionEngine='policy')
    v=a.call('conversation_add_message',input=label,output=json.dumps(data,sort_keys=True),
             metadata=json.dumps(metadata),seed=seed)
    assert v['status']=='accepted' and v['conversation_id']==a.conversation
    return v['message_id']
def run(pg,s):
    global phase
    os.environ['RY_BATCH']='revision-'+secrets.token_hex(6)
    ready();Meko.call=measured
    phase='Intake'
    buyer=who('buyer')
    received=fixture(7)
    current=buyer.store('approval-history',received)
    assert digest(received)==current
    message(buyer,'Collect signed records and the missing cover',dict(original=current),current,'intake')
    event=buyer.call('memory_add',text=initial,metadata=json.dumps(dict(scope='lesson')))['results'][0]
    mid=event['id']
    assert event['event']=='ADD' and event['memory']==initial
    message(buyer,'Record a display-only reminder',dict(text=initial,memory=mid),current,'first receipt')
    phase='Assessment'
    a=who('assessor')
    hit=a.call('memory_search',query=question,limit=5)['results']
    assert len(hit)==1 and hit[0]['id']==mid and hit[0]['memory']==initial
    records=list(decisions(read(a,current)))
    refs=[]
    for row in records:
        refs.append(message(a,'Assess '+row['id'],row,current,mid))
    traced=turns(a)
    assert [x['id'] for x in traced]==refs and [x['value'] for x in traced]==records
    events=[v for v in traced if v['value']['order']=='09']
    assert [v['value']['status'] for v in events]==['Keep','Verify','Hold']
    phase='Correction'
    author=who('editor')
    original=read(author,current)
    # The promotion gate is narrow. A complete, signed, superseding installation record is required.
    pg.sql((root/'audit_pg.sql').read_text())
    k=digest(traced)
    pg.sql("BEGIN; INSERT INTO evidence VALUES ('"+k+"','"+current+"',"+literal(original)+","+literal(traced)+"); SELECT open_checks('"+k+"'); COMMIT;")
    snapshots=pg.get("SELECT json_agg(t ORDER BY cutoff) FROM (SELECT cutoff,computed,message FROM comparison WHERE po='09') t;")
    assert snapshots==[dict(cutoff=x['value']['known'],computed=x['value']['status'],message=x['id']) for x in events]
    decision=events[-1]['value']
    assert any(d['source'] in decision['evidence'] and d['order']=='09' and d['use']=='Installation' and d['attached'] for d in original['docs'])
    message(author,'Reject the stale display instruction',dict(old=mid,sql=snapshots),current,refs[-1])
    buyer.call('memory_update',memory_id=mid,text=corrected)
    seen=author.call('memory_search',query=question,limit=5)['results']
    assert len(seen)==1 and seen[0]['id']==mid and seen[0]['memory']==corrected
    assert buyer.call('memory_promote',memory_ids=[mid])['inserted_ids']==[mid]
    message(author,'Approve the checked correction',dict(updated=mid,text=corrected),current,events[-1]['id'])
    old=s[0].pid
    stop(s[0]);s[0]=start()
    Meko.call=basecall
    ready();Meko.call=measured
    phase='Restart'
    reviewer=who('next-reader')
    assert not reviewer.call('memory_search',query=question,limit=5)['results']
    hits=reviewer.call('knowledgebase_search',query=question,limit=5)['results']
    assert hits[0]['chunk_text']==corrected and hits[0]['metadata_filters']['memory_id']==mid
    assert not any(x['chunk_text']==initial for x in hits)
    # A search hit is a reminder. The reviewer reopens each approval before making a decision.
    confirm=read(reviewer,current)
    observed=[r for r in decisions(confirm) if r['order']=='09']
    assert [x['value'] for x in events]==observed
    phase='Handoff'
    next_data=dict(answer=hits[0]['chunk_text'],lesson=hits[0]['id'],memory=mid,sql=snapshots,source=current)
    h=reviewer.store('effect-of-correction',next_data)
    qa=who('quality')
    assert read(qa,h)==next_data
    ack=message(qa,'Read the corrected source after restart',dict(verified=h),current,mid)
    final=turns(qa)
    assert len(final)==1 and final[0]['id']==ack and final[0]['value']['verified']==h
    return dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),uid=os.geteuid(),
        meko=[old,s[0].pid],postgres=pg.about(),interfaces=[k for _,k in socket.if_nameindex()],
        sample=7,original=received,trace=traced,question=question,stale=initial,corrected=next_data,
        receipt=h,ack=ack,roleCount=len({x['role'] for x in steps}),tools=steps,modelRequests=0,dispatch=0,
        timing='Successful application tools. Excludes setup probes, protocol negotiation and identity checks.',
        agent='Rule-based. SQL guards promotion. The two candidate memory texts are authored fixtures.')
if __name__=='__main__':
    local_check()
    with tempfile.TemporaryDirectory(prefix='ryv5-',dir='/tmp') as tmp:
        pg=PG(tmp);s=[]
        try:
            pg.control('start');s.append(start())
            out=run(pg,s);print(json.dumps(out))
        finally:
            if s:stop(s[0])
            pg.close()

