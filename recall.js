'use strict'
const q=id=>document.getElementById(id),records=PROOF.records
const escapeText=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const card=(label,value,tag,hot)=>'<div class="card '+(hot?'hot':'')+'"><small>'+escapeText(label)+'</small><strong>'+escapeText(value)+'</strong><code>'+escapeText(tag)+'</code></div>'
const line=(name,value,status,warn=false)=>'<div class="line"><strong><span class="mark '+(warn?'hold':'')+'">'+escapeText(status)+'</span>'+escapeText(name)+'</strong><code>'+escapeText(value)+'</code></div>'
const box=(label,title,text,tag)=>'<small>'+escapeText(label)+'</small><h3>'+escapeText(title)+'</h3><p>'+escapeText(text)+'</p><code class=key>'+escapeText(tag)+'</code>'
function set(i,title,flow,copy,legend,lines,info){
 q('kicker').textContent='0'+(i+1)+'   /   '+labels[i]
 q('subtitle').textContent=title
 q('path').innerHTML=flow.map(s=>card(...s)).join('<span class=arrow aria-hidden=true>→</span>')
 q('sense').textContent=copy
 q('legend').textContent=legend;q('rows').innerHTML=lines.join('');q('extra').innerHTML=box(...info)
 q('content').classList.remove('event');void q('content').offsetWidth;q('content').classList.add('event')
}
let page=0
function openStep(i){
 q("case").value=String(i);page=i
 for(const [n,b] of [...q('track').children].entries()){
  b.classList.toggle('selected',i===n);b.setAttribute('aria-pressed',i===n?'true':'false')
 }
 render(records[Number(q('case').value)],i)
}
function start(list){
 list.forEach((x,i)=>q('case').add(new Option(x,i)))
 labels.forEach((x,i)=>{let b=document.createElement('button');b.id='step'+i;b.innerHTML='<i>0'+(i+1)+'</i>'+x;b.onclick=()=>openStep(i);q('track').append(b)})
 q('case').onchange=()=>openStep(Number(q('case').value));openStep(0)
}

const labels=records.map(r=>r.topic)
function render(r,i){
 const d=r.decision,m=PROOF.meta
 set(i,r.question,[
 ['Intake · memory saved','Guidance '+(i+1),'ID '+r.memoryId.slice(0,12)],
 ['Assessment · memory search','Rank '+r.memoryRank,'Matched before promotion'],
 ['Review · knowledge search','Rank '+r.kbRank,'After restart  /  '+r.method+'  /  '+r.recordedMs+' ms']],
 r.answer,
 'Order 09 · day '+d.known+' evidence',[
 line('Purchase date','Day '+d.on,'Fixed'),
 line('Evidence',d.evidence.join(' / '),'Source'),
 line('Outcome',d.next,d.status,d.status!=='Keep')],
 ['Decision from the original record',d.reason,'The retrieved reminder is advisory. We check the actual approval before taking any action. A missing signature still blocks release.','Meko PID '+m.serverPids.join(' → ')+'   /   review message '+r.ack])
}
start(records.map(x=>x.topic+' · D'+x.day+' · '+x.decision.status))

