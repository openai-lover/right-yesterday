'use strict'
;(()=>{
const $=id=>document.getElementById(id)
const esc=x=>String(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const data=ROOM_DATA,M=ReviewModel
for(const h of data.runs.slice(0,9))$('history').add(new Option(h.source.case,h.case))
for(const q of data.runs[0].source.orders)$('order').add(new Option('PO-'+q.id,q.id))
try{sessionStorage.setItem('right-yesterday.first-review.start.v1','1')}catch{}
const params=new URLSearchParams(location.hash.slice(1))
let day=['2','3','4'].includes(params.get('day'))?Number(params.get('day')):4
$('history').value=/^[0-8]$/.test(params.get('history'))?params.get('history'):'7'
$('panel').value=params.get('panel')==='1'?'1':'0'
$('order').value=/^(0[1-9]|1[0-7])$/.test(params.get('order'))?params.get('order'):'09'
function render(){
 const h=Number($('history').value)+9*Number($('panel').value)
 for(const opt of $('history').options)opt.textContent=day===4?data.runs[+opt.value].source.case:'History '+(Number(opt.value)+1)
 const t=M.inspect(data,h,$('order').value,day),r=data.runs[h]
 const {current:c,order:o}=t,v=c.v
 for(const b of document.querySelectorAll('[data-day]'))b.setAttribute('aria-pressed',String(+b.dataset.day===day))
 const headline={'Hold':'Hold for bronze','Keep':'Keep the order','Verify':'Verify before release'}[v.status]
 $('summary').textContent='Order '+t.po+', day '+day+'. '+headline+'. '+v.reason
 const timeline=[2,3,4].map(d=>{
  const x=t.series[d-2]
  return '<div class="'+(d===day?'latest':!x?'future':'')+'"><small>Day '+d+'</small><strong>'+(x?esc(x.v.status):'Later')+'</strong></div>'
 }).join('')
 const papers=c.inbox.map(({doc:q,role})=>'<div class="paper"><div class="row"><strong>'+esc(q.doc)+' · '+(q.attached?'Signed copy':'Cover only')+'</strong><span class="caps '+(role==='Cited'?'':'alt')+'">'+esc(role)+'</span></div>'+esc(q.content)+'<small>Received day '+q.received+' · '+esc(q.time)+' UTC &nbsp; / &nbsp; Effective day '+q.effective+'</small><code>'+esc(q.source)+'</code></div>').join('')
 $('case').innerHTML='<section class="hero"><div class="tag">PO-'+o.id+'　/　Day '+day+' review　/　'+(day===4?esc(t.name):'History '+(h%9+1)+' · '+(h<9?'Original':'Contrast'))+'</div><div class="row"><h2>'+esc(o.quantity+' × '+(o.finish||'Unspecified finish')+' '+o.item+' · '+o.block+' '+o.wing)+'</h2><span class="state '+v.status+'">'+headline+'</span></div><p>'+esc(v.reason)+'</p><div class="states">'+timeline+'</div></section>'+
 '<div class="split"><section class="box"><h3>What the reviewer saw</h3><p>'+esc(t.rule)+'</p><p><strong>Why another action failed</strong><br>'+esc(v.rejected)+'</p><p><strong>Next step</strong><br>'+esc(v.next)+'</p><p class="muted">'+(v.known===day?'A decision was recorded on this day.':'The day '+v.known+' message still applies. No new decision was written.')+'</p></section>'+
 '<section class="box"><h3>Approvals received by day '+day+'</h3>'+(papers||'<p>No approval for this order in the inbox by this date.</p>')+'</section></div>'
 const trail=M.trail(data,t)
 if(c.previousRun){
   const previous=document.createElement('details')
   previous.id='bridge'
   previous.innerHTML='<summary>Match the same input in the earlier restart trial</summary><p>The two trials used identical orders, drawing and documents. This viewer presents the new experiment. The earlier message and restart evidence remain in the original archive.</p><p>postgres.ndjson · line '+trail.line+' · <code>'+esc(c.previousRun)+'</code><br>policy-runs.ndjson · line '+trail.line+' · <code>'+esc(c.message.id)+'</code></p><p><a href="postgres.ndjson">Earlier restart archive</a> · <a href="proof.html">Recovery evidence</a></p>'
   $('case').querySelector('.box').appendChild(previous)
 }
 const path=trail.path.map(a=>'<li><span class="op">'+esc(a.role)+' · '+a.number+'</span><span>'+esc(a.stage)+'<br><code>'+esc(a.tool)+'</code></span><span>'+a.us.toLocaleString('en-US')+' µs</span></li>').join('')
 $('logs').innerHTML='<section class="box"><div class="row"><h3>Follow this decision</h3><span class="caps">PostgreSQL agrees · '+esc(c.row.computed)+'</span></div>'+
 '<p>The buyer saved the papers. A rules reviewer read them and recorded this decision. A quality client reopened both the source and the SQL comparison.</p>'+
 '<div class="trail"><div><small>History · source line '+trail.line+'</small><code>'+esc(trail.sourceKey)+'</code></div><div><small>Decision · '+esc(c.row.decision)+'</small><code>'+esc(c.message.id)+'</code></div><div><small>Quality receipt</small><code>'+esc(trail.ack)+'</code></div></div>'+
 '<details id="calls"><summary>Inspect 8 steps from '+trail.totalCalls+' recorded calls</summary><p>Application timings in microseconds. Call labels follow the client sequence. The SQL computation, setup and protocol handshakes are outside these timings.</p><ol>'+path+'</ol><p>Source line '+trail.line+' of policy-runs.ndjson. The acknowledgment covers all 51 dated rows in this history. Review dates filter the documents shown. The experiment used the complete stored history.</p></details>'+
 '<details><summary>Open the saved message and SQL row</summary><pre>'+esc(JSON.stringify({source:trail.sourceKey,message:c.message,comparison:c.row,priorMessage:c.prior,checkpoint:trail.checkpoint,acknowledgment:r.ack},null,2))+'</pre></details></section>'
 const report=M.audit(data,t)
 $('actions').innerHTML='<button id="export" type="button">Download this audit · JSON</button><button id="print" type="button">Print the decision</button><a id="fixed" href="#history='+h%9+'&amp;panel='+Math.floor(h/9)+'&amp;order='+o.id+'&amp;day='+day+'">Link to this view</a>'
 $('fixed').onclick=()=>{document.querySelector('h1').scrollIntoView({block:'start'})}
 $('print').onclick=()=>window.print()
 $('export').onclick=()=>{
   const dest=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}))
   const anchor=document.createElement('a');anchor.href=dest;anchor.download='PO-'+o.id+'-line-'+trail.line+'-day-'+day+'.json'
   document.body.appendChild(anchor);anchor.click();anchor.remove();setTimeout(()=>URL.revokeObjectURL(dest),2000)
 }
 // Evidence extensions
}
function refresh(){try{render()}catch(e){
 $('case').textContent='Unable to verify this selection. Restore the complete release and run the offline checks.'
 $('logs').replaceChildren();$('actions').replaceChildren();$('summary').textContent=$('case').textContent
}}
for(const id of ['history','order','panel'])$(id).onchange=refresh
for(const b of document.querySelectorAll('[data-day]'))b.onclick=()=>{day=Number(b.dataset.day);refresh()}
window.addEventListener('hashchange',()=>location.reload())
refresh()
})()
