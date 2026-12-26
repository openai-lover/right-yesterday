"""Local-only teaching and recall. Synthetic examples. No public or cloud datapack."""
from run_meko import start,stop,local_check,who,job
from pipeline import evaluate
import os,sys,json,secrets,time,datetime,socket

# These are manually authored reminders. The current approval still decides each outcome.
cards=[
 ('Install','A silver handle marked for installation in building B East requires a hold for bronze under drawing R2.',
  'Does a silver B East handle marked for installation meet the bronze requirement?',0,3,'Hold'),
 ('Missing','When an attachment is missing, block release and request a signed copy of the approval.',
  'What if the cover sheet arrives without the signed attachment?',7,3,'Verify'),
 ('Conflict','Contradictory purposes on two approvals with the same effective date require verification, even with identical reference numbers.',
  'How do we handle contradictory purposes under the same approval number and date?',8,3,'Verify'),
 ('Future','Future effective dates cannot change a past purchase. Check the purchase date before applying a later instruction.',
  'Can a future effective date change a past purchase?',6,3,'Keep'),
 ('Display','Display samples are exempt from the installed handle rule. A display exemption ends when signed installation evidence applies.',
  'Are display samples exempt before an installation notice applies?',0,2,'Keep')]

def ready():
    # The HTTP health endpoint comes up before the packaged context engine.
    deadline=time.monotonic()+24
    while True:
        try:
            who('intake').call('memory_search',query='R2 evidence',limit=1)
            return
        except RuntimeError:
            if time.monotonic()>=deadline:raise
            time.sleep(.5)

def main():
    server=start()
    try:
        os.environ['RY_BATCH']='lessons-'+secrets.token_hex(5)
        ready()
        teacher=who('intake')
        assessor=who('assess')
        keys=[]
        for topic,text,*_ in cards:
            event=teacher.call('memory_add',text=text,metadata=json.dumps(dict(scope='buyer-training',topic=topic)))['results'][0]
            assert event['event']=='ADD' and event['memory']==text
            keys.append(event['id'])
        assert len(set(keys))==len(cards)
        checked=[]
        for (topic,text,q,*_),key in zip(cards,keys):
            hits=assessor.call('memory_search',query=q,limit=5,filters=json.dumps(dict(scope='buyer-training')))['results']
            match=next((x for x in hits if x['id']==key),None)
            assert match and match['memory']==text
            checked.append(dict(memoryId=key,memoryRank=hits.index(match)+1,similarity=round(match['score'],6)))
        # Promote only entries whose exact text and scope were just verified.
        promotion=teacher.call('memory_promote',memory_ids=keys)
        assert set(promotion['inserted_ids'])==set(keys)
        previous=server.pid
        stop(server);server=start();ready()
        reviewer=who('review')
        output=dict(engine='Meko Local',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),uid=os.geteuid(),
            interfaces=[n for _,n in socket.if_nameindex()],cloudLinked=False,serverPids=[previous,server.pid],
            roles=[teacher.agent,assessor.agent,reviewer.agent],rows=[],dispatch=0)
        assert previous!=server.pid
        for (topic,text,q,c,d,expected),v in zip(cards,checked):
            started=time.monotonic()
            hits=reviewer.call('knowledgebase_search',query=q,limit=5)['results']
            elapsed=round(1000*(time.monotonic()-started),1)
            # A retrieved reminder is advisory. Only the original reviewed evidence controls release.
            found=next((x for x in hits if x['metadata_filters'].get('memory_id')==v['memoryId'] and x['chunk_text']==text),None)
            assert found
            case=job('intake',c)
            data=reviewer.load(case['artifact'])
            line=next(x for x in evaluate(data,d) if x['order']=='09')
            assert line['status']==expected
            info=dict(**v,topic=topic,question=q,answer=found['chunk_text'],knowledgeId=found['id'],
                origin=found['metadata_filters']['agent_id'],method=found['match_type'],kbRank=hits.index(found)+1,
                recordedMs=elapsed,day=d,case=c,sourceKey=case['artifact'],decision=line)
            info['ack']=reviewer.trace('Review guidance / '+topic,info)
            output['rows'].append(info)
        # Missing proof overrides a potentially similar installation reminder.
        assert output['rows'][1]['decision']['status']=='Verify'
        post=reviewer.call('memory_search',query='R2 installed handle',limit=5)['results']
        assert not any(x['id'] in keys for x in post)
        output['promotedHiddenFromWorkingMemory']=True
        output['receipt']=reviewer.store('recall-events',dict(records=output['rows']))
        print(json.dumps(output))
    finally:stop(server)
if __name__=='__main__':
    local_check()
    main()
