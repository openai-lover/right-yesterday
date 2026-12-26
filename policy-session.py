"""Fresh synthetic Meko Local and PostgreSQL review, no cloud or delivery integration."""
from pathlib import Path
from bridge import PG,literal
from cold_rejoin import read,digest,turns
from run_meko import local_check,start,stop,who
from pipeline import decisions
from policy_source import panel
import os,json,secrets,tempfile,datetime,time,socket,subprocess
import meko_local
def run():
    local_check()
    root=Path(__file__).resolve().parent
    os.environ['RY_BATCH']='finish-'+secrets.token_hex(7)
    with tempfile.TemporaryDirectory(prefix='ryv5-',dir='/tmp') as path:
        db=PG(path)
        app=None
        try:
            db.control('start')
            db.sql((root/'audit_pg.sql').read_text())
            app=start()
            info=dict(scope='Fresh synthetic material. Loopback Meko Local and independent PostgreSQL over a Unix socket. No customer or provider data.',time=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               version=subprocess.check_output(['meko','--version'],text=True).splitlines()[0],database=db.about(),
               uid=os.geteuid(),devices=[s for k,s in socket.if_nameindex()],modelCalls=0)
            original=meko_local.Meko.call
            spans=[]
            def measured(client,tool,**kw):
                ts=time.perf_counter_ns()
                result=original(client,tool,**kw)
                end=time.perf_counter_ns()
                spans.append(dict(role=client.agent,operation=tool,micros=(end-ts)//1000))
                return result
            meko_local.Meko.call=measured
            print(json.dumps(info),flush=True)
            for n in range(18):
                os.environ['RY_BATCH']='finish-'+secrets.token_hex(7)
                spans.clear()
                buyer=who('buyer')
                src=panel(n)
                sid=buyer.store('incoming',src)
                buyer.trace('Preserve order documents',dict(source=sid))
                reviewer=who('reviewer')
                bundle=read(reviewer,sid)
                assert bundle==src
                for decision in decisions(bundle):
                    reviewer.trace(decision['id']+' under R2',decision)
                observed=turns(reviewer)
                assert [m['value'] for m in observed]==list(decisions(bundle))
                batch=digest(observed)
                db.sql("BEGIN; INSERT INTO evidence VALUES ('"+batch+"','"+sid+"',"+literal(bundle)+","+literal(observed)+"); SELECT open_checks('"+batch+"'); COMMIT;")
                rows=db.get("SELECT json_agg(c ORDER BY cutoff,po) FROM (SELECT cutoff,po,computed,recorded,decision,message,matches FROM comparison WHERE batch='"+batch+"') c;")
                assert len(rows)==51 and all(row['matches'] for row in rows)
                checked=dict(source=sid,batch=batch,rows=rows)
                report=reviewer.store('reviewed',checked)
                reviewer.trace('Save comparison',dict(checkpoint=report))
                quality=who('quality')
                back=read(quality,report)
                assert back==checked and read(quality,sid)==src
                quality.trace('Acknowledge checked evidence',dict(report=report,source=sid))
                ack=turns(quality)
                assert len(ack)==1 and ack[0]['value']==dict(report=report,source=sid)
                print(json.dumps(dict(case=n,source=bundle,sourceKey=sid,messages=observed,batch=batch,
                    checkpoint=report,rows=rows,ack=ack[0],spans=spans),separators=(',',':')),flush=True)
            print(json.dumps(dict(cloud='unlinked',queue=int(db.sql('SELECT count(*) FROM mock_notice;')),counts=int(db.sql('SELECT count(*) FROM comparison;')))),flush=True)
        finally:
            if app is not None:stop(app)
            db.close()
if __name__=='__main__':run()
