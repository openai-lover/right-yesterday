"""Start Meko only inside an existing private network namespace, inspect it, then stop it.
The script never prints bearer tokens and it never links a cloud workspace.
"""
from pathlib import Path
import os,sys,subprocess,sys,json,time,signal,socket,tempfile,secrets,datetime
from http.client import HTTPConnection

def local_check():
    if not __debug__:raise RuntimeError('Python assertions must be enabled.')
    assert sys.platform=='linux' and os.geteuid()!=0 and os.environ.get('MEKO_CALL_HOME')=='false'
    assert [name for _,name in socket.if_nameindex()]==['lo']
    assert Path('/proc/net/route').read_text().strip().count('\n')==0
    assert os.environ.get('MEKO_HOME')
    root=Path(os.environ['MEKO_HOME'])
    root.mkdir(mode=0o700,exist_ok=True)
    config=root/'config.toml'
    if not config.exists():
        config.write_text('[update]\nchannel = "off"\n[web]\naccess = "local"\n[server]\nport = 7777\n')
    assert 'channel = "off"' in config.read_text()
def start():
    proc=subprocess.Popen(['meko','serve','--port','7777'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(200):
        if proc.poll() is not None:raise RuntimeError('Meko stopped during initialization. No host changes attempted.')
        try:
            conn=HTTPConnection('127.0.0.1',7777,timeout=1)
            conn.request('GET','/healthz')
            res=conn.getresponse()
            if res.status==200:return proc
        except OSError:pass
        finally:conn.close()
        time.sleep(.2)
    stop(proc)
    raise TimeoutError('No health acknowledgment')
def stop(proc):
    proc.terminate()
    try:proc.wait(timeout=16)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()
def token_info():
    result=subprocess.run(['meko','token','--json'],capture_output=True,text=True,check=True)
    return json.loads(result.stdout)
def probe():
    info=token_info()
    print('WSL guest UID',os.geteuid(),'interfaces',socket.if_nameindex())
    print('Token CLI field names only',sorted(info))
    cloud=info.get('cloud')
    print('cloud fields',sorted(cloud) if isinstance(cloud,dict) else type(cloud).__name__)
    if isinstance(cloud,dict) and type(cloud.get('linked'))==bool:print('Cloud linked',cloud['linked'])
    if isinstance(cloud,bool):print('Cloud linked',cloud)
    result=subprocess.run(['meko','token'],capture_output=True,text=True,check=True)
    c=HTTPConnection('127.0.0.1',7777,timeout=5)
    c.request('GET','/api/v1/datapacks',headers={'Authorization':'Bearer '+result.stdout.strip()})
    resp=c.getresponse()
    catalog=json.loads(resp.read())
    print('Catalog status and keys only',resp.status,sorted(catalog) if isinstance(catalog,dict) else sorted(catalog[0]) if catalog else 'empty')
    c.close()

def data_pack(info):
    import meko_local as ml
    ml.offline(info)
    assert info['running']
    os.environ['RY_MEKO_LOCAL_TOKEN']=info['token']
    os.environ['RY_MEKO_LOCAL_URL']='http://127.0.0.1:7777/mcp'
    c=HTTPConnection('127.0.0.1',7777,timeout=5)
    c.request('GET','/api/v1/datapacks',headers={'Authorization':'Bearer '+info['token']})
    res=c.getresponse()
    assert res.status==200
    content=json.loads(res.read())['data']
    c.close()
    if type(content)==dict:
        content=content.get('datapacks',content.get('items',[]))
    assert isinstance(content,list) and len(content)==1,'Dedicated test instance must have only its initial local datapack.'
    item=content[0]
    assert item.get('location','local')=='local'
    value=item.get('datapack_id') or item.get('id')
    if not value:raise RuntimeError('Unknown datapack schema '+str(list(item)))
    os.environ['RY_DATAPACK']=value
def who(role):
    data_pack(token_info())
    from meko_local import Meko
    return Meko('right-yesterday-'+role)
def role(task,case,handle=None,resume=None):
    from pipeline import fixture,decisions
    role_name='review' if task.startswith('review') else 'assess' if task.startswith('assess') else 'intake'
    client=who(role_name)
    if task=='intake':
        intake=fixture(case)
        key=client.store('original-approvals',intake)
        client.trace('Read synthetic orders and approvals',dict(source=key,orders=len(intake['orders'])))
    elif task.startswith('assess'):
        records=list(decisions(client.load(handle)))
        for r in records:client.trace(r['id']+' | evidence '+handle,r)
        key=client.store('determinations',dict(sources=handle,records=records))
        client.trace('Save immutable assessment',dict(results=key,count=len(records)))
    else:
        data=client.load(handle)
        records=data['records']
        original=client.load(data['sources'])
        assert records==list(decisions(original))
        replaced={r['prior'] for r in records if r['prior']}
        current=client.load(resume) if resume else dict(assessments=handle,mock=[],reviews=[])
        assert current['assessments']==handle
        already=set(current['mock'])
        checked={r['id'] for r in current['reviews']}
        valid={r['id'] for r in records if r['status']=='Keep' and r['id'] not in replaced}
        assert already<=valid
        for entry in records:
            k=entry['id']
            if k in checked:continue
            eligible=k in valid
            if eligible and k not in already:
                current['mock'].append(k);already.add(k)
            current['reviews'].append(dict(id=k,outcome='superseded' if k in replaced else 'mock logged' if eligible else 'blocked'))
            if task=='review-stop' and eligible:break
        assert len(already)==len(current['mock'])
        if task!='review-stop':assert set(current['mock'])==valid
        key=client.store('review-checkpoint',current)
        client.trace('Review through '+str(len(current['reviews'])),dict(checkpoint=key,handled=len(current['reviews']),simulated=len(current['mock'])))
    report=client.call('conversation_get',include_messages=True)
    summary=dict(task=task,pid=os.getpid(),conversation=client.conversation,turns=report['message_count'],artifact=key)
    if role_name=='review':
        summary['reviewed']=len(current['reviews']);summary['mock']=len(current['mock'])
        summary['resumedFrom']=resume
    print(json.dumps(summary),flush=True)
    if task=='assess-stop':os._exit(72)
    if task=='review-stop':os._exit(73)
def job(task,case,*args):
    tick=time.monotonic()
    p=subprocess.run([sys.executable,__file__,'role',task,str(case),*args],capture_output=True,text=True,timeout=70)
    if p.returncode!={'assess-stop':72,'review-stop':73}.get(task,0):
        raise RuntimeError(task+' '+p.stderr[-970:])
    item=json.loads(p.stdout)
    item.update(exit=p.returncode,ms=round((time.monotonic()-tick)*1000))
    return item
def experiment(case):
    global server
    from pipeline import fixture,decisions
    os.environ['RY_BATCH']='ry-'+secrets.token_hex(6)
    first=job('intake',case)
    second=job('assess-stop',case,first['artifact'])
    cut=job('review-stop',case,second['artifact'])
    stop(server)
    server=start()
    resumed=job('review',case,second['artifact'],cut['artifact'])
    repeated=job('review',case,second['artifact'],resumed['artifact'])
    assert resumed['artifact']==repeated['artifact']
    assert repeated['conversation']==resumed['conversation']==cut['conversation']
    assert repeated['turns']==resumed['turns']
    reader=who('review')
    check=reader.load(repeated['artifact'])
    literature=reader.load(check['assessments'])
    originals=reader.load(literature['sources'])
    facts=literature['records']
    assert originals==fixture(case)
    assert len(check['reviews'])==len(facts)
    assert facts==list(decisions(originals))
    assert len(set(check['mock']))==len(check['mock'])
    assert 'D2-PO09' not in check['mock'] or not any(v['order']=='09' and v['prior']=='D2-PO09' for v in facts)
    query=reader.call('conversation_get',include_messages=True)
    assert query['message_count']==repeated['turns']
    return dict(case=case,events=[first,second,cut,resumed,repeated],sources=originals,decisions=facts,
       checkpoint=check,serverRestarted=True,replayAdded=0,verified=True)
def evidence():
    info=token_info()
    data_pack(info)
    version=subprocess.run(['meko','--version'],capture_output=True,text=True,check=True).stdout.splitlines()[0]
    report=dict(engine=version,interfaces=[n for _,n in socket.if_nameindex()],cloudLinked=False,serviceInstalled=False,
            time=datetime.datetime.now(datetime.timezone.utc).isoformat())
    print(json.dumps({'meta':report}),flush=True)
    for case in [0,7,1,2,3,4,5,6,8]:
        print(json.dumps(experiment(case)),flush=True)

if __name__=='__main__':
    local_check()
    if sys.argv[1]=='role':
        role(sys.argv[2],int(sys.argv[3]),*sys.argv[4:])
    else:
        server=start()
        try:
            if sys.argv[1]=='probe':probe()
            elif sys.argv[1]=='evidence':evidence()
            else:raise ValueError('Use probe or evidence')
        finally:stop(server)
