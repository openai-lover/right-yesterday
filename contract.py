"""Offline contract tests. All MCP replies originate here. No network client runs."""
import os, json, base64, tempfile, hashlib, sys
from unittest.mock import patch
from pathlib import Path
import meko_local as app

ROOT=Path(__file__).resolve().parent
def rejects(fn,*args):
    try: fn(*args)
    except (ValueError,RuntimeError):
        return
    raise AssertionError('Invalid operation accepted')

class PacketFixture:
    def __init__(self):
        self.sessions={}
        self.objects={}
        self.turns={}
        self.retries=0
        self.dropped=False
    def rpc(self,client,method,params,notice=False):
        if method=='initialize':
            return dict(protocolVersion='2025-03-26',serverInfo={'name':'Meko','version':'fixture'})
        if method=='notifications/initialized':
            assert notice
            return
        if method=='tools/list':
            return dict(tools=[dict(name=t) for t in ('artifact_put','artifact_get','conversation_create','conversation_add_message')])
        assert method=='tools/call'
        tool=params['name']
        args=params['arguments']
        assert args['datapack_id']=='fixture-only'
        role=args['agent_id']
        if tool=='conversation_create':
            key=args['session_id']
            value={'id':self.sessions.setdefault(key,'conversation-'+str(len(self.sessions)+1))}
        else:
            conversation=args['conversation_id']
            assert conversation==self.sessions[client.batch+'-'+role]
            if tool=='artifact_put':
                blob=base64.b64decode(args['content_base64'],validate=True)
                ref=hashlib.sha256(blob).hexdigest()
                self.objects.setdefault(ref,dict(content_hash=ref,size_bytes=len(blob),content_base64=args['content_base64']))
                value=dict(content_hash=ref,size_bytes=len(blob))
            elif tool=='artifact_get':
                value=self.objects.get(args['content_hash'],dict(error='ARTIFACT_NOT_FOUND',detail='Fixture has no such handle'))
            elif tool=='conversation_add_message':
                key=args['seed']
                if key in self.turns:
                    self.retries+=1
                    assert self.turns[key]==args
                self.turns[key]=args
                if role.endswith('assess') and not self.dropped and len(self.turns)==6:
                    self.dropped=True
                    raise TimeoutError('Acknowledgment deliberately lost after storage')
                value=dict(status='accepted',message_id=key,conversation_id=conversation)
            else:raise AssertionError(tool)
        text=json.dumps(value)
        return dict(content=[dict(type='text',text=text)],structuredContent=dict(result=text),isError=False)

def run():
    for envelope in [dict(isError=True),dict(structuredContent=dict(result='{"error":"quota"}'),isError=False),
                     dict(content=[dict(text='Error: invalid payload')]),dict(structuredContent=dict(result='not JSON'))]:
        rejects(app.decode,envelope)
    for payload in [dict(content=[dict(text='{"id":1}')]),dict(structuredContent=dict(result='{"id":1}')),dict(structuredContent={'id':1})]:
        assert app.decode(payload)==dict(id=1)
    for status in [{},{'cloud':True},{'cloud':{'linked':True}},{'cloud':'unknown'}]:
        rejects(app.offline,status)
    for url in ['http://localhost:7777/mcp','http://127.0.0.1:7777/path','http://127.0.0.1:7777/mcp?x','https://example.com/mcp']:
        rejects(app.endpoint,url)
    print('PASS strict endpoint, unlinked cloud gate, three response shapes, four failure envelopes')
    fixture=PacketFixture()
    settings=dict(RY_DATAPACK='fixture-only',RY_MEKO_LOCAL_URL='http://127.0.0.1:7777/mcp',RY_BATCH='synthetic')
    with patch.dict(os.environ,settings,clear=True),patch.object(app,'check_local',lambda:app.offline({'cloud':False})), \
          patch.object(app,'HTTPConnection',side_effect=AssertionError('Network disabled')), \
          patch.object(app.Meko,'rpc',lambda client,*args,**kw:fixture.rpc(client,*args,**kw)):
        source=app.run('intake')
        try: app.run('assess',source)
        except TimeoutError: pass
        else: raise AssertionError('Lost acknowledgment not simulated')
        assert len(fixture.turns)==6
        decisions=app.run('assess',source)
        assert len(fixture.turns)==19 and fixture.retries==5
        print('PASS stored fifth assessment before timeout, reconnected the same conversation, replayed five turns without duplicates')
        report=app.run('review',decisions)
        again=app.run('review',decisions)
        assert report==again
        client=app.Meko('right-yesterday-review')
        data=client.load(report)
        assert len(data['reviews'])==18 and len(data['mock'])==14
        assert all(not item['id'].endswith('PO09') for item in data['mock'])
        assert len(fixture.turns)==20 and len(fixture.sessions)==3 and len(fixture.objects)==3
        print('PASS 3 roles, 3 immutable artifacts, 20 unique turns, 18 reviews, 14 eligible mock actions, zero duplicates')
        rejects(client.load,'unknown')
        original=fixture.objects[decisions].copy()
        fixture.objects[decisions]['size_bytes']+=1
        rejects(client.load,decisions)
        fixture.objects[decisions]=original
        altered=client.load(decisions)
        altered['records'][-1]['status']='Keep'
        broken=client.store('altered',altered)
        rejects(app.run,'review',broken)
        print('PASS missing artifact, truncated payload and inconsistent procurement decision rejected')
        evidence=dict(mode='offline fixture • no Meko instance',sessions=fixture.sessions,
            lost_acknowledgments=1,repeated_turns=fixture.retries,
            unique_turns=len(fixture.turns),decisions=len(data['reviews']),mock_actions=len(data['mock']),
            turns=[dict(role=v['agent_id'],label=v['input'],conversation=v['conversation_id']) for v in fixture.turns.values()])
        (ROOT/'contract.json').write_text(json.dumps(evidence,indent=2),encoding='utf8')
        (ROOT/'contract.js').write_text('const CONTRACT='+json.dumps(evidence)+';',encoding='utf8')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as path:
        home=Path.cwd()
        try:
            os.chdir(path)
            run()
        finally: os.chdir(home)
