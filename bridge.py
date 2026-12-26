"""Round trip from Meko Local to an isolated PostgreSQL 16 and back into Meko.
Use a fresh dedicated Linux network namespace with loopback only. Operations use synthetic data.
"""
from pathlib import Path
import sys,os,json,secrets,socket,subprocess,base64,tempfile,datetime,shutil
from run_meko import local_check,start,stop,job,who
from cold_rejoin import load_trace,read,digest
from pipeline import evaluate,fixture

ROOT=Path(__file__).resolve().parent
class PG:
    def __init__(self,temporary):
        self.path=Path(temporary).resolve()
        self.data=str(self.path/'db')
        assert self.path.parent==Path('/tmp') and self.path.name.startswith('ryv5-')
        self.active=False
        subprocess.run(['initdb','--auth-local=peer','--auth-host=reject','--no-instructions','--encoding=UTF8','--locale=C.UTF-8','-D',self.data],stdout=subprocess.DEVNULL,check=True,timeout=40)
    def control(self,mode):
        common=['pg_ctl','-w','-D',self.data,'-l',str(self.path/'run.log')]
        if mode=='start':
            common+=['-o',"-c listen_addresses='' -c unix_socket_directories="+str(self.path)+" -c jit=off -c max_connections=12 -c shared_buffers=16MB"]
        subprocess.run(common+[mode],stdout=subprocess.DEVNULL,check=True,timeout=40)
        self.active=mode=='start'
    def launch(self,sql):
        env={k:v for k,v in os.environ.items() if k in ('PATH','USER','HOME','LANG','LD_LIBRARY_PATH')}
        env.update(PGCONNECT_TIMEOUT='5',PGOPTIONS='-c statement_timeout=9000')
        p=subprocess.Popen(['psql','-XqAtw','-h',str(self.path),'-v','ON_ERROR_STOP=1','-d','postgres'],
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,text=True)
        p.stdin.write(sql+'\n');p.stdin.flush()
        return p
    def result(self,p,rejection=None):
        stdout,stderr=p.communicate(timeout=18)
        if rejection is not None:
            assert p.returncode!=0 and rejection in stderr,stderr[:200]
            return p.returncode
        if p.returncode: raise RuntimeError('Postgres operation failed '+stderr[:400])
        return stdout.strip()
    def sql(self,sql,rejection=None):return self.result(self.launch(sql),rejection)
    def get(self,query):return json.loads(self.sql(query))
    def about(self):
        state=self.get("SELECT json_build_object('version',current_setting('server_version'),'socketOnly',inet_server_addr() IS NULL AND current_setting('listen_addresses')='','started',pg_postmaster_start_time(),'durability',current_setting('fsync'));")
        assert state['socketOnly'] and state['durability']=='on' and state['version'].startswith('16.')
        return state
    def close(self):
        if self.active:self.control('stop')

def literal(value):
    x=base64.b64encode(json.dumps(value,sort_keys=True).encode('utf-8')).decode('ascii')
    return "convert_from(decode('"+x+"','base64'),'UTF8')::jsonb"

def experiment(c,pg,app):
    os.environ['RY_BATCH']='sql-'+secrets.token_hex(5)
    s=job('intake',c)
    o=job('assess-stop',c,s['artifact'])
    h=job('review-stop',c,o['artifact'])
    before=app[0].pid
    stop(app[0]);app[0]=start()
    assert before!=app[0].pid
    # Recover from Meko messages after the server restart.
    agent,log,prefix=load_trace()
    assert len(prefix['mock'])==1 and digest(prefix)==h['artifact']
    records=log['trace'][:-1]
    key=log['assessmentKey']
    original=log['sources']
    assert key==digest(dict(sources=log['sourceKey'],records=[x['value'] for x in records]))
    assert original==fixture(c) and digest(original)==log['sourceKey']
    def stage(batch,trace):
        return "BEGIN; INSERT INTO evidence VALUES ('"+batch+"','"+log['sourceKey']+"',"+literal(original)+","+literal(trace)+"); SELECT open_checks('"+batch+"'); COMMIT;"
    wrong=json.loads(json.dumps(records))
    wrong[0]['value']['status']='Hold'
    rejected=pg.sql(stage(digest(wrong),wrong),'source decision mismatch')
    assert pg.sql("SELECT count(*) FROM evidence WHERE batch='"+digest(wrong)+"';")=='0'
    pg.sql(stage(key,records))
    at=" WHERE batch='"+key+"' "
    def notices():return pg.get("SELECT coalesce(json_agg(decision ORDER BY decision),'[]') FROM mock_notice"+at+';')
    current=pg.get("SELECT json_agg(c ORDER BY cutoff,po) FROM (SELECT cutoff,po,computed,recorded,decision,message,matches FROM comparison"+at+") c;")
    assert len(current)==51
    for d in [2,3,4]:
        refs={x['order']:x['status'] for x in evaluate(original,d)}
        assert refs=={x['po']:x['computed'] for x in current if x['cutoff']==d and x['matches']}
    expected=sorted(x['decision'] for x in current if x['cutoff']==4 and x['computed']=='Keep')
    insert="INSERT INTO mock_notice SELECT batch,decision FROM allowed"+at+"ORDER BY decision ON CONFLICT DO NOTHING RETURNING decision"
    # An actual client disconnect between write and commit must leave no audit entries.
    pg.sql("BEGIN; "+insert+";")
    assert notices()==[]
    seq="WITH done AS ("+insert+") SELECT json_build_object('pid',pg_backend_pid(),'fresh',count(*)) FROM done;"
    first=prefix['mock'][0]
    assert first.isalnum() or first=='D2-PO01'
    pg.sql("INSERT INTO mock_notice VALUES ('"+key+"','"+first+"');")
    assert notices()==[first]
    pre=pg.about()
    pg.close();pg.control('start')
    post=pg.about();assert pre['started']!=post['started'] and notices()==[first]
    # A shared advisory fence makes both worker sessions wait until both have arrived.
    barrier=pg.launch("BEGIN; SELECT pg_advisory_xact_lock(17309); SELECT 'LOCKED';")
    assert barrier.stdout.readline().strip()=='' and barrier.stdout.readline().strip()=='LOCKED'
    tasks=[pg.launch("BEGIN; SELECT pg_advisory_xact_lock_shared(17309); "+seq+" COMMIT;") for _ in range(2)]
    assert len(set(p.pid for p in tasks))==2
    import time
    for _ in range(70):
        n=pg.sql("SELECT count(*) FROM pg_locks WHERE locktype='advisory' AND NOT granted AND objid=17309;")
        if n=='2':break
        time.sleep(.025)
    else:raise TimeoutError('parallel workers did not both reach the fence')
    barrier.stdin.write("COMMIT;\n");pg.result(barrier)
    race=[json.loads(pg.result(p)) for p in tasks]
    assert sorted(x['fresh'] for x in race)==[0,len(expected)-1]
    assert len({x['pid'] for x in race})==2
    assert notices()==expected and pg.get(seq)['fresh']==0
    bad=pg.sql("INSERT INTO mock_notice VALUES ('"+key+"','D2-PO07');",'violates foreign key constraint')
    edit=pg.sql("UPDATE evidence SET trace='[]'::jsonb"+at+";",'append-only')
    assert notices()==expected
    decision=dict(batch=key,day=4,mock=expected,rows=current,sourceKey=log['sourceKey'])
    artifact=agent.store('postgres-release-review',decision)
    msg=agent.trace('Database projection / verified',dict(artifact=artifact,readRows=len(current),mock=len(expected)))
    assert read(who('quality'),artifact)==decision
    return dict(case=c,meko=[before,app[0].pid],engine=post,pgStartA=pre['started'],prefix=first,
                actor='review',readBy='quality',source=original,messages=records,checkpoint=decision,
                pgTrace=msg,receipt=artifact,workers=race,uncommittedRows=0,replayedRows=0,failedChecks=dict(
                alteredDecision=rejected,blockedOrder=bad,changedEvidence=edit),dispatched=0)

if __name__=='__main__':
    local_check()
    assert sys.argv[1] in ('one','all')
    with tempfile.TemporaryDirectory(prefix='ryv5-',dir='/tmp') as tmp:
        pg=PG(tmp)
        servers=[]
        try:
            pg.control('start');pg.sql((ROOT/'audit_pg.sql').read_text())
            servers.append(start())
            meta=dict(meko=subprocess.check_output(['meko','--version'],text=True).splitlines()[0],
                engine=pg.about(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                uid=os.geteuid(),interfaces=[n for _,n in socket.if_nameindex()],cloud=False,
                scope='PostgreSQL 16 companion database + Meko Local. Separate processes, no hosted AMP.')
            print(json.dumps(meta),flush=True)
            for case in range(9 if sys.argv[1]=='all' else 1):
                print(json.dumps(experiment(case,pg,servers)),flush=True)
        finally:
            if servers:stop(servers[0])
            pg.close()
