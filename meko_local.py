"""The MCP client was verified with Meko 1.20261215.0 in an isolated Linux guest."""
from http.client import HTTPConnection
from urllib.parse import urlsplit
import os, sys, json, base64, re, uuid, subprocess
from pipeline import decisions, fixture, review, dbat, put, rows, write_report
from pathlib import Path

def endpoint(raw):
    url=urlsplit(raw)
    if (url.scheme!='http' or url.hostname!='127.0.0.1' or url.port!=7777 or url.username or url.password
            or url.query or url.fragment or url.path!='/mcp' or url.netloc!='127.0.0.1:7777'):
        raise ValueError('Only the explicit loopback Meko Local endpoint is allowed.')
    return url.path

def decode(data):
    if data.get('isError'):
        raise RuntimeError('MCP tool failure')
    if 'structuredContent' in data:
        value=data['structuredContent']
        if isinstance(value,dict) and set(value)=={'result'}:
            value=value['result']
    else:
        value=data['content'][0]['text']
    if isinstance(value,str):
        if value.lstrip().lower().startswith('error:'):
            raise RuntimeError('MCP plain-text error')
        value=json.loads(value)
    if not isinstance(value,dict) or 'error' in value:
        raise RuntimeError('MCP application error')
    return value

def offline(status):
    cloud=status.get('cloud')
    if cloud is False or isinstance(cloud,dict) and cloud.get('linked') is False:
        return
    raise RuntimeError('Cannot establish that Meko Cloud is unlinked')

def check_local():
    # Output of this command can include secrets. Never log or persist it.
    token_info=subprocess.run(['meko','token','--json'],capture_output=True,text=True,timeout=8,check=True)
    offline(json.loads(token_info.stdout))

class Meko:
    def __init__(self,agent):
        check_local()
        self.batch=os.environ['RY_BATCH']
        if not re.fullmatch('[a-zA-Z0-9_-]{1,56}',self.batch):
            raise ValueError('Use a separate batch identifier')
        self.path=endpoint(os.environ['RY_MEKO_LOCAL_URL'])
        self.datapack=os.environ['RY_DATAPACK']
        if not self.datapack.strip():
            raise ValueError('An explicit local datapack is required')
        self.agent=agent
        self.session=None
        self.serial=0
        hello=self.rpc('initialize',dict(protocolVersion='2025-03-26',capabilities={},
                   clientInfo=dict(name='right-yesterday',version='1')))
        if hello.get('serverInfo',{}).get('name')!='Meko':
            raise RuntimeError('Not a Meko server')
        self.version=hello['protocolVersion']
        self.rpc('notifications/initialized',{},notice=True)
        names={v['name'] for v in self.rpc('tools/list',{})['tools']}
        if not {'artifact_put','artifact_get','conversation_create','conversation_add_message'}<=names:
            raise ValueError('Expected tools unavailable')
        new=self.call('conversation_create',title='Procurement / '+agent,session_id=self.batch+'-'+agent)
        self.conversation=new['id']
        if not self.conversation: raise ValueError('Missing conversation ID')
    def rpc(self,method,params,notice=False):
        self.serial+=1
        obj=dict(jsonrpc='2.0',method=method,params=params)
        if not notice:
            obj['id']=self.serial
        headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream',
                 'Authorization':'Bearer '+os.environ['RY_MEKO_LOCAL_TOKEN']}
        if self.session:
            headers['Mcp-Session-Id']=self.session
        if hasattr(self,'version'):
            headers['MCP-Protocol-Version']=self.version
        conn=HTTPConnection('127.0.0.1',7777,timeout=15)
        try:
            conn.request('POST',self.path,body=json.dumps(obj).encode(),headers=headers)
            response=conn.getresponse()
            if not 200<=response.status<300:
                raise RuntimeError('MCP returned '+str(response.status))
            self.session=response.getheader('Mcp-Session-Id') or self.session
            if notice:
                return
            text=response.read(1_000_000).decode('utf8')
            if 'text/event-stream' in response.getheader('Content-Type',''):
                result=next(item for item in (json.loads(s[5:]) for s in text.splitlines() if s.startswith('data:')) if item.get('id')==self.serial)
            else:
                result=json.loads(text)
            if result.get('id')!=self.serial or 'error' in result:
                raise RuntimeError('MCP did not acknowledge this operation')
            return result['result']
        finally:
            conn.close()
    def call(self,tool,**params):
        params.update(datapack_id=self.datapack,agent_id=self.agent)
        if hasattr(self,'conversation'):
            params['conversation_id']=self.conversation
        data=self.rpc('tools/call',dict(name=tool,arguments=params))
        return decode(data)
    def load(self,key):
        item=self.call('artifact_get',content_hash=key)
        if item.get('content_hash')!=key:
            raise ValueError('Mismatched artifact handle')
        raw=base64.b64decode(item['content_base64'],validate=True)
        if item.get('size_bytes')!=len(raw):
            raise ValueError('Incomplete artifact')
        return json.loads(raw)
    def store(self,name,data):
        body=json.dumps(data,sort_keys=True).encode()
        key=self.call('artifact_put',filename=name+'.json',content_type='application/json',
                  content_base64=base64.b64encode(body).decode())['content_hash']
        if self.load(key)!=data:
            raise ValueError('Artifact read-back differs')
        return key
    def trace(self,label,outcome):
        text=json.dumps(outcome,sort_keys=True)
        seed=str(uuid.uuid5(uuid.NAMESPACE_URL,self.batch+'|'+self.agent+'|'+label+'|'+text))
        turn=self.call('conversation_add_message',input=label,output=text,seed=seed)
        if (turn.get('status')!='accepted' or not turn.get('message_id') or
            turn.get('conversation_id')!=self.conversation):
            raise RuntimeError('Missing or foreign acknowledgment')
        return turn['message_id']
def run(role,key=None):
    server=Meko('right-yesterday-'+role)
    if role=='intake':
        data=fixture(0)
        result=server.store('intake',data)
        server.trace('Save synthetic intake',dict(records=len(data['orders']),ref=result))
    elif role=='assess':
        data=server.load(key)
        records=list(decisions(data))
        for d in records:
            server.trace(d['id']+' using '+key,d)
        result=server.store('decisions',dict(sources=key,records=records))
    elif role=='review':
        bundle=server.load(key)
        original=server.load(bundle['sources'])
        if bundle['records']!=list(decisions(original)):
            raise ValueError('The handed-off decisions cannot be reproduced')
        db=dbat('local-'+server.batch+'-review.db')
        put(db,'records','batch',original)
        for d in bundle['records']:
            put(db,'checks',d['id'],d)
        review(db)
        result=server.store('review',dict(decisions=key,reviews=rows(db,'reviews'),mock=rows(db,'mock')))
        write_report(db,Path('local-'+server.batch+'-review.md'))
        db.close()
        server.trace('Review '+key,dict(report=result))
    else:
        raise ValueError(role)
    return result
if __name__=='__main__':
    if sys.argv[1:]==['test']:
        assert endpoint('http://127.0.0.1:7777/mcp')=='/mcp'
        for uri in ['https://example.org/mcp','http://127.0.0.1:9000','http://127.0.0.1:7777/mcp?next=test']:
            try:
                endpoint(uri)
            except ValueError:
                continue
            raise AssertionError('Unexpected endpoint allowed')
        print('PASS local URL allowlist. No connection attempted.')
    elif os.environ.get('RY_ENABLE_LOCAL')=='1' and len(sys.argv)>1:
        print(run(*sys.argv[1:]))
    else:
        raise SystemExit('Local integration disabled. Use test for offline checks.')
