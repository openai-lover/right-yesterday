"""Portable static evidence page. Uses saved synthetic captures only. No service call."""
from pathlib import Path
import sys,json,html,re,hashlib,csv,io
from html.parser import HTMLParser
root=Path(__file__).resolve().parent
if not __debug__:raise SystemExit('Run without -O.')
def esc(value):return html.escape(str(value))
def as_json(o):return '<pre>'+esc(json.dumps(o,ensure_ascii=False,indent=2))+'</pre>'
raw=(root/'policy-runs.ndjson').read_text(encoding='utf-8-sig').splitlines()
runs=[json.loads(l) for l in raw[1:-1]]
assert len(runs)==18
def lookup(r,day,po='09'):
    row,=[q for q in r['rows'] if q['po']==po and q['cutoff']==day]
    m,=[m for m in r['messages'] if m['id']==row['message']]
    assert m['value']['status']==row['recorded']==row['computed'] and row['matches'] is True
    return row,m
def tag(v):return '<strong class="'+v+'">'+v+'</strong>'
def chronology():
    data=io.StringIO(newline=''); w=csv.writer(data,lineterminator='\n')
    w.writerow('ndjson_line panel call_in_run role measured_mcp_operation measured_microseconds stage_by_replay linked_message_id'.split())
    for n,run in enumerate(runs):
        labels=['Open intake conversation','Save order documents','Read back saved source','Record source reference','Open review conversation','Retrieve order documents']
        labels+=[m['value']['id'] for m in run['messages']]
        labels+=['Read all decision messages','Save SQL comparison','Read back comparison','Record comparison reference','Open quality conversation','Retrieve comparison','Reopen source','Acknowledge both references','Read back acknowledgment']
        assert len(labels)==len(run['spans'])
        for i,(stage,s) in enumerate(zip(labels,run['spans'])):
            message=run['messages'][i-6]['id'] if 6<=i<6+len(run['messages']) else run['ack']['id'] if i==len(labels)-2 else ''
            if message:assert s['operation']=='conversation_add_message'
            w.writerow([n+2,'contrast' if n>=9 else 'original',i+1,s['role'],s['operation'],s['micros'],stage,message])
    return data.getvalue().encode()
events=chronology()
timeline=root/'policy-sequence.csv'
if '--build' in sys.argv:timeline.write_bytes(events)
assert timeline.read_bytes()==events
def anchor(n):
    r=runs[n]
    body=[]
    for day in (2,3,4):
        row,m=lookup(r,day);v=m['value']
        docs=[d for d in r['source']['docs'] if d['source'] in v['evidence']]
        proof=''.join('<p class="doc"><b>'+esc(d['source'])+' · '+('copy present' if d['attached'] else 'cover only')+'</b><br>'+esc(d['content'])+'</p>' for d in docs)
        pos=6+r['messages'].index(m)
        span=r['spans'][pos]
        assert span['operation']=='conversation_add_message'
        body.append('<section><div class="step"><small>DAY '+str(day)+'</small>'+tag(v['status'])+'</div><h3>'+esc(v['reason'])+'</h3><p>'+esc(v['next'])+'</p><details><summary>Why this decision?</summary>'+proof+'<p><b>Why the alternative failed</b><br>'+esc(v['rejected'])+'</p><p class="id">Call '+str(pos+1)+' · '+esc(span['operation'])+'<br>'+format(span['micros']/1000,'.3f')+' ms measured at client<br>Message · '+esc(m['id'])+'</p><p class="id">PostgreSQL · '+esc(row['decision'])+' / '+esc(row['computed'])+'</p></details></section>')
    return ''.join(body)
def histories():
    body=[]
    for n,r in enumerate(runs[:9]):
        name=esc(r['source']['case'])
        cells=[]
        for day in (2,3,4):
            v=lookup(r,day)[0]['recorded']
            assert v==lookup(runs[n+9],day)[0]['recorded']
            cells.append('<td>'+tag(v)+'</td>')
        body.append('<tr><th scope="row"><a href="#record-'+str(n)+'">'+name+'</a></th>'+''.join(cells)+'</tr>')
    return ''.join(body)
def appendix():
    body=[]
    for n,r in enumerate(runs[:9]):
        child=[]
        for k in (n,n+9):
            x=runs[k];title='Silver' if k<9 else 'Gold'
            inspect={'purchase':x['source']['orders'][8],'approvals':[d for d in x['source']['docs'] if d['order'] in ('09','10')],'Meko':[m for m in x['messages'] if m['value']['order']=='09'],'PostgreSQL':[q for q in x['rows'] if q['po']=='09'],'quality':x['ack']}
            child.append('<details><summary>'+title+' · raw line '+str(k+2)+'</summary>'+as_json(inspect)+'</details>')
        body.append('<section class="file" id="record-'+str(n)+'"><div class="label">'+str(n+1).zfill(2)+' &nbsp; '+esc(r['source']['case'])+'</div>'+''.join(child)+'</section>')
    return ''.join(body)
r=runs[16]; assert r['source']['case']=='Finish contrast / Recovered on day 4'
one=r['source']['orders'][8]
assert one['finish']=='Gold' and one['quantity']==28
page="""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Right Yesterday · The finish test</title>
<style>
:root{--night:#0d1e2e;--ink:#182831;--linen:#fcf6e9;--line:#395264;--muted:#b9cfde;--gold:#f4ce82}
*{box-sizing:border-box}body{margin:0;background:var(--night);color:var(--linen);font:17px/1.54 system-ui,-apple-system,'Segoe UI',sans-serif}main{max-width:1216px;margin:auto;padding:24px clamp(16px,4vw,48px) 72px}h1,h2,h3,p{margin:0 0 14px}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.07}h1{font-size:clamp(40px,5.4vw,77px);letter-spacing:-.04em}h2{font-size:clamp(31px,4vw,50px);letter-spacing:-.025em}h3{font-size:19px;line-height:1.32;margin-top:12px}a{color:var(--gold);text-underline-offset:4px}a:hover,summary:hover{color:white}a:focus-visible,summary:focus-visible{outline:3px solid #4aafff;outline-offset:4px}header,.step,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}header,footer{font-size:14px;color:var(--muted);padding:8px 0 19px;border-bottom:1px solid var(--line)}header b,small,.label{font-size:13px;font-weight:750;letter-spacing:.09em}header b{color:var(--gold)}.hero{display:grid;grid-template-columns:1.65fr 1fr;gap:28px;align-items:center;margin:36px 0 26px}.lead{font-size:clamp(17px,1.55vw,21px);max-width:760px;color:var(--muted)}.item{background:#152b40;border:1px solid #40566b;padding:16px 22px;border-radius:10px}.item .label{color:var(--gold)}.item p{font-size:14px;color:#d1e1ed;margin:0}.handle{height:44px;position:relative;margin:18px auto;width:84%;filter:drop-shadow(3px 8px 5px #050c17)}.handle:before,.handle:after{content:"";width:9%;height:28px;background:linear-gradient(90deg,#895A31,#edc15f 35%,#fdefbb 50%,#905b29);position:absolute;top:15px;left:4%;border-radius:4px}.handle:after{left:auto;right:4%}.rail{position:absolute;width:100%;height:28px;background:linear-gradient(#87591d,#fff0b5 11%,#d19946 31%,#714116 50%,#a77133 66%,#ffd484 91%,#553316);border-radius:9px;z-index:1}.rule{border-left:3px solid var(--gold);padding-left:15px;max-width:930px;margin-bottom:22px}.cards,.explain{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;align-items:start}.cards section{background:var(--linen);border-radius:9px;color:var(--ink);padding:22px;min-width:0}.step{border-bottom:1px solid #d9cfb7;padding-bottom:12px}strong{display:inline-block;font-size:15px;line-height:1.45;padding:3px 10px;border-radius:4px}.Keep{color:#075544;background:#c7eddf}.Verify{color:#694300;background:#ffe4a2}.Hold{color:#862e22;background:#ffdbd4}.cards p{font-size:16px}.cards summary{color:#154c73;font-weight:700;padding:9px 0}.cards summary:hover{color:#0e618e}.cards details{border-top:1px solid #d9cfb7}.doc{background:#eee6d5;padding:12px;border-radius:4px}.cards .id{font:14px/1.5 Consolas,monospace;overflow-wrap:anywhere}.meta{color:var(--muted);font-size:15px;margin:16px 0 0}.block{border-top:1px solid var(--line);margin-top:32px;padding-top:32px}.explain{margin-top:24px}.explain section{background:#182e41;border-radius:9px;padding:20px}.explain p{margin:4px 0 0;font-size:16px}.explain b{color:var(--gold)}.grid{display:grid;grid-template-columns:1.3fr 1fr;gap:40px;align-items:start;margin-top:24px}table{width:100%;border-collapse:collapse;font-size:15px}th,td{border-bottom:1px solid var(--line);padding:10px 5px;text-align:left}th{font-weight:550}td{text-align:center}thead th:not(:first-child){text-align:center}summary{color:var(--gold);cursor:pointer;padding:10px 0;font-size:16px}pre,.checksum{white-space:pre-wrap;overflow-wrap:anywhere;word-break:break-word;color:#d2e4f0;font:14px/1.6 Consolas,monospace}pre{background:#071726;padding:14px;border-radius:6px}.file{padding:16px 0;border-bottom:1px solid var(--line)}.file:target{border-left:4px solid var(--gold);padding-left:12px}.file .label{letter-spacing:.03em;margin-bottom:6px;font-size:16px}footer{margin-top:20px;border:0}p,b,div,details{overflow-wrap:anywhere}
@media(max-width:900px){.grid,.cards,.explain{grid-template-columns:1fr;gap:14px}.hero{grid-template-columns:1fr;gap:6px;margin-top:22px}.item{padding:14px}.handle{max-width:235px}.cards section{padding:18px}.explain section{padding:14px}th,td{padding:9px 2px}strong{font-size:14px;padding:2px 6px}}
@media(max-width:470px){table{font-size:14px}th[scope=row]{width:38%}main{padding-top:12px}td strong{padding:3px 5px;font-size:13px}.lead{line-height:1.45}header{gap:4px}h3{font-size:18px}}
@media print{*{color:black!important;background:white!important}.handle{display:none}.cards,.grid{display:block}.cards section{break-inside:avoid;border:1px solid #777;margin:8px 0}}
</style></head>
<body><main id="top"><header><b>RIGHT YESTERDAY / 02</b><span>Recorded Meko Local + PostgreSQL · Synthetic orders</span><a href="read.html">First reading</a></header>
<div class="hero"><div><h1>The missing page<br>changed the order.</h1><p class="lead">The purchase date stays fixed. The evidence changes. Follow the same 28 handles as a missing page arrives.</p></div>
<div class="item"><div class="label">PO 09 &nbsp; / &nbsp; GOLD &nbsp; / &nbsp; 28 UNITS</div><div aria-hidden="true" class="handle"><div class="rail"></div></div><p>B East · Purchased day 2 · Finish test</p></div></div>
<p class="rule">"""+esc(r['source']['rule'])+"""</p>
<div class="cards">"""+anchor(16)+"""</div>
<p class="meta">Open each decision to inspect its documents and message ID. A separate Meko client read back the saved result. <a href="#record-7">See the records</a>.</p>
<section class="block"><h2>What the silver test missed</h2>
<p class="lead">Our earlier rule checked silver alone. A black or gold handle could therefore pass, even when the drawing required bronze. We replayed the old code and ran the revised program on the same changed inputs.</p>
<div class="explain"><section><b>07 · Black</b><h3>27 holds</h3><p>Installation was already documented. All 27 dated checks now block release and request bronze.</p></section>
<section><b>09 · Gold</b><h3>14 blocks, 13 keeps</h3><p>Seven holds and seven requests for proof replace automatic clearance. Display samples with applicable approval still pass.</p></section>
<section><b>12 · Missing finish</b><h3>27 checks required</h3><p>We request the specification before release. This precaution is a design choice. Drawing R2 leaves incomplete records unspecified.</p></section></div>
<p class="meta">The controlled change affects only three finishes. Of 81 edited positions, 68 differ from the earlier code applied to these same inputs. Only order 12 changes status if we compare the two sets of inputs under the revised rule. <a href="policy-grid.csv">Inspect all rows</a>.</p></section>
<section class="block"><h2>Could we just copy day 2?</h2><div class="grid"><div><table><thead><tr><th>Order 09</th><th>Day 2</th><th>Day 3</th><th>Day 4</th></tr></thead><tbody>"""+histories()+"""</tbody></table><p class="meta">The silver and gold histories agree on order 09. Select a history to see both sets of records.</p></div>
<div><h3>445 of 459 would still agree.</h3><p>Nine histories reuse a list of 17 orders on three dates. The first 153 decisions required only eight revisions. Copying day 2 would miss 14 later checks across seven histories. All concern order 09.</p>
<p>By day 4 the original panel permits 128 simulated notices. Keeping day 2 fixed would permit 135. That difference covers seven alternative histories of one order.</p>
<p class="meta">The earlier queue experiment recorded 128 simulated notices. This later comparison saved none. No real orders were released. We have no measurements of time saved or errors prevented in the field.</p></div></div></section>
<section class="block"><h2>Follow the evidence</h2><p class="lead">A buyer saved each source through Meko. A reviewer retrieved it and wrote decisions to a conversation. PostgreSQL recomputed each result. A quality reviewer retrieved the stored comparison and source before acknowledging both.</p>
<p>We checked 459 dated positions in each of two panels. The 918 matches cover 322 decision versions. The two implementations share the same authored policy and synthetic documents. The record below shows order 09 and its relevant approvals, including the wrong-order control.</p>
<p class="meta">The client recorded the operation, role and elapsed microseconds for 592 application calls. We linked these to stages by their position in each run. Setup, SQL and network handshakes are excluded. No language model was called.</p>
<p class="meta"><a href="policy-sequence.csv">Call sequence</a> · <a href="policy-runs.ndjson">Full captured runs</a> · <a href="policy-grid.csv">Comparison grid</a> · <a href="policy-checks.txt">Tests</a> · <a href="README.md">Reproduce</a></p>
"""+appendix()+"""</section><footer><a href="#top">Back to the order ↑</a><span>Local replay · No live service</span><a href="walk.html">Original silver walkthrough</a></footer></main></body></html>"""
class Check(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.disclosures=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if 'id' in attrs:self.ids.append(attrs['id'])
        if tag=='details':self.disclosures+=1
        if tag=='a':self.links.append(attrs['href'])
        assert tag not in ('iframe','script','img','link','form','object','video')
check=Check();check.feed(page);check.close()
for link in check.links:
    if link.startswith('#'):assert check.ids.count(link[1:])==1
    else:assert '/' not in link and ':' not in link and (root/link).is_file()
assert check.disclosures==21 and len(set(check.ids))==10
path=root/'policy-review.html'
if '--build' in sys.argv:path.write_bytes(page.encode())
assert path.read_bytes()==page.encode()
print('PASS ordered 592-call timeline and static page rebuilt from 18 recorded runs. All 21 disclosures, nine record anchors and',len(check.links),'local links verified.')
print('SHA-256',hashlib.sha256(page.encode()).hexdigest())
