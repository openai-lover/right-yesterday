"""Transient private experiment desk. No external listening, accounts or customer data."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
import sys,json,time,threading,secrets,webbrowser,subprocess,os
ROOT=Path(__file__).resolve().parent
nonce=secrets.token_urlsafe(24)
lock=threading.Lock()
TICKET=(ROOT/'sdk.mjs').exists()

def produce(data):
    if TICKET:
        from workload import parse
        a,b,_,flow=parse([data.get('a'),data.get('b'),'atomic',data.get('flow')])
        fault=data.get('fault','none')
        if fault not in ('create','cleanup','none'):raise ValueError('Invalid interruption')
        if data.get('backend')=='sdk':
            command=['node',str(ROOT/'sdk.mjs'),json.dumps(dict(a=a,b=b,flow=flow,fault=fault))]
        else:
            command=[sys.executable,'-B',str(ROOT/'local.py'),str(a),str(b),flow]
    else:
        from analysis_case import validate
        command=[sys.executable,'-B',str(ROOT/'analysis_case.py'),json.dumps(validate(data))]
    # Environment never supplies a cluster endpoint or credentials.
    env={k:v for k,v in os.environ.items() if k.upper() in ['PATH','SYSTEMROOT','TEMP','TMP','WINDIR','PATHEXT','LANG','TICKET_SDK_ROOT','TICKET_PYTHON','USERPROFILE','HOME','PYTHONUTF8','LOCALAPPDATA','APPDATA']}
    env.update(TICKET_PYTHON=sys.executable,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    with subprocess.Popen(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,encoding='utf8',env=env) as proc:
        for line in proc.stdout:
            yield json.loads(line)
        if proc.wait(timeout=45):raise ValueError('The selected runtime is unavailable. Review the local prerequisites in README.md.')

class Desk(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def allowed(self):
        return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
    def ok(self,kind):
        self.send_response(200)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'")
        self.end_headers()
    def do_GET(self):
        name=urlsplit(self.path).path[1:] or 'index.html'
        if not self.allowed() or name not in ['index.html','desk.css','desk.js','evidence.js','verification.json','sdk-evidence.json','README.md','audit.md','cutoff.json','proof.html','proof.js','proof-data.js','crosscheck.txt','rejoin.ndjson','fork.ndjson','trace-audit.md','field.css','field.js','field.html','matrix-data.js','matrix.txt','lifecycle.json','lifecycle-data.js','lifecycle.txt','postgres-data.js','postgres.ndjson','postgres-check.txt','judge.html','judge.js','judge.css','trail.html','trail.js','trail-data.js','tool-record.json','trace-check.txt','operations.md','recall.html','recall-data.js','recall.js','recall.json','recall-check.txt']:
            self.send_error(404);return
        p=ROOT/name
        if not p.is_file():self.send_error(404);return
        data=p.read_text(encoding='utf8')
        if name=='index.html':data=data.replace('PRIVATE-LAB-NONCE',nonce)
        self.ok({'.js':'application/javascript','.css':'text/css','.html':'text/html','.json':'application/json'}.get(p.suffix,'text/plain'))
        self.wfile.write(data.encode())
    def do_POST(self):
        if (not self.allowed() or self.path!='/compute' or self.headers.get('Origin')!='http://'+self.headers['Host']
            or self.headers.get('X-Session')!=nonce or self.headers.get('Content-Type')!='application/json'):
            self.send_error(403);return
        if not lock.acquire(blocking=False):
            self.send_error(409);return
        def write(item):
            self.wfile.write((json.dumps(item)+'\n').encode());self.wfile.flush()
        try:
            size=int(self.headers.get('Content-Length','0'))
            if size<1 or size>2048:self.send_error(400);return
            self.ok('application/x-ndjson')
            try:
                for item in produce(json.loads(self.rfile.read(size))):write(item)
            except (ValueError,KeyError,TypeError,subprocess.SubprocessError,FileNotFoundError) as e:
                write({'type':'error','message':str(e) if isinstance(e,ValueError) else 'Input or runtime unavailable. See README.md.'})
        except (ConnectionResetError,BrokenPipeError):pass
        finally:lock.release()

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),Desk)
    address=f'http://127.0.0.1:{server.server_port}/'
    print(address,flush=True)
    if '--open' in sys.argv:webbrowser.open_new_tab(address)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
