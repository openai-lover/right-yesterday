"""Transient private experiment desk. No external listening, accounts or customer data."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
import sys,json,threading,secrets,webbrowser
ROOT=Path(__file__).resolve().parent
nonce=secrets.token_urlsafe(24)
lock=threading.Lock()
PUBLIC = frozenset("""
read.html reader.css reader-records.js reader-after.js reader-ui.js reader-core.js
walk.html walk.css walk.js walk-source.js demo.mp4 demo.vtt policy-review.html
policy-runs.ndjson policy-grid.csv policy-sequence.csv policy-checks.txt
index.html desk.css desk.js evidence.js verification.json README.md audit.md cutoff.json
proof.html proof.js proof-data.js crosscheck.txt rejoin.ndjson trace-audit.md
field.html field.js field.css postgres-data.js postgres.ndjson postgres-check.txt
judge.html judge.js judge.css trail.html trail.js trail-data.js tool-record.json
trace-check.txt operations.md recall.html recall-data.js recall.js recall.json recall-check.txt
room.html room.js room.css room-data.js room-model.js watch.html watch.css watch.js
""".split())

def unique(pairs):
    if len(dict(pairs))!=len(pairs):raise ValueError('Duplicate field')
    return dict(pairs)

def produce(data):
    from analysis_case import simulate
    yield simulate(data)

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
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; connect-src 'self'; media-src 'self'; img-src 'self' data:; frame-ancestors 'none'")
        self.end_headers()
    def do_GET(self):
        name=urlsplit(self.path).path[1:] or 'read.html'
        if not self.allowed() or name not in PUBLIC:
            self.send_error(404);return
        p=ROOT/name
        if not p.is_file() or p.is_symlink():self.send_error(404);return
        data=p.read_bytes()
        if name=='index.html':data=data.replace(b'PRIVATE-LAB-NONCE',nonce.encode('ascii'))
        mime={'.js':'application/javascript','.css':'text/css','.html':'text/html','.json':'application/json',
              '.vtt':'text/vtt','.mp4':'video/mp4'}.get(p.suffix,'text/plain')
        if mime=='video/mp4':
            import re
            total=len(data)
            request=self.headers.get('Range')
            match=re.fullmatch(r'bytes=([0-9]{0,12})-([0-9]{0,12})',request or '')
            if match and any(match.groups()):
                start,stop=match.groups()
                low=int(start) if start else max(0,total-int(stop))
                high=min(total-1,int(stop)) if start and stop else total-1
                if low>high or low>=total:
                    self.send_response(416)
                    self.send_header('Content-Range',f'bytes */{total}')
                    self.send_header('Content-Length','0')
                    self.end_headers()
                    return
                data=data[low:high+1]
                self.send_response(206)
                self.send_header('Content-Range',f'bytes {low}-{high}/{total}')
            else:
                self.send_response(200)
            self.send_header('Content-Type',mime)
            self.send_header('Accept-Ranges','bytes')
            self.send_header('Content-Length',str(len(data)))
            self.send_header('X-Content-Type-Options','nosniff')
            self.end_headers()
        else:self.ok(mime)
        try:self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError):pass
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
            self.connection.settimeout(4)
            try:
                raw=self.rfile.read(size)
                if len(raw)!=size:raise ValueError('Truncated input')
                result=list(produce(json.loads(raw.decode('utf-8'),object_pairs_hook=unique)))
            except (ValueError,RecursionError,TimeoutError):
                self.send_error(400,'Check the worksheet fields');return
            self.ok('application/x-ndjson')
            try:
                for item in result:write(item)
            except (ValueError,KeyError,TypeError,FileNotFoundError) as e:
                write({'type':'error','message':str(e) if isinstance(e,ValueError) else 'Input or runtime unavailable. See README.md.'})
        except (ConnectionResetError,BrokenPipeError):pass
        except ValueError:self.send_error(400,'Invalid length')
        finally:lock.release()

if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',0),Desk)
    address=f'http://127.0.0.1:{server.server_port}/'
    print(address,flush=True)
    if '--open' in sys.argv:webbrowser.open_new_tab(address)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
