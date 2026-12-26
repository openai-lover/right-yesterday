'use strict'
const $=id=>document.getElementById(id)
const show=(id,h)=>$(id).innerHTML=h
const say=(id,t)=>$(id).textContent=t
const on=(id,f)=>$(id).onclick=f
const pressed=(id,value)=>$(id).setAttribute('aria-pressed',String(Boolean(value)))
const safe=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const pill=(s,label=s)=>'<b class="'+safe(s)+'">'+safe(label)+'</b>'
const box=(s,t,d,bad=false)=>'<div class="sky '+(bad?'alert':'')+'"><small>'+safe(s)+'</small><b class=stat>'+safe(t)+'</b><p>'+safe(d)+'</p></div>'
const callout=(s,t)=>'<div class="line cell"><small>'+safe(s)+'</small><b>'+safe(t)+'</b></div>'
const sweep=()=>{let el=$('view');el.style.animation='none';void el.offsetHeight;el.style.animation=''}
const redraw=()=>{render();sweep()}

let day=3,order='09',view='desk',doc=null
DBROWS.forEach((r,j)=>$('sample').add(new Option(String(j+1).padStart(2,'0')+'   '+r.name,j)))
function select(i,d,mode='desk'){day=d;order='09';view=mode;doc=null;$('sample').value=String(i);redraw()}
$('sample').onchange=()=>select(+$('sample').value,day,view)
for(let i of [2,3,4])on('day'+i,()=>{day=i;doc=null;view='desk';redraw()})
on('standard',()=>select(0,3));on('miss',()=>select(7,3));on('recover',()=>select(7,4))
on('restart',()=>{day=4;view='restart';redraw()});on('desk',()=>{view='desk';redraw()})
function sourceItem(id,src){
 const o=src.orders.find(x=>'PO-'+x.id===id)
 if(o)return ['Order '+o.id+' · '+o.quantity+' units','Purchased on day 2',o.finish+' '+o.item.toLowerCase()+' · Building '+o.block+' · '+o.wing+' wing']
 if(id==='R2')return ['Drawing R2','In effect from day 2',src.rule]
 const d=src.docs.find(x=>x.source===id&&x.received<=day)
 if(!d)throw Error('No source available for this date')
 return ['Approval '+d.doc+' · '+(d.attached?'signed':'attachment missing'),'Effective day '+d.effective+' · Received day '+d.received+' at '+d.time+' UTC',d.content]
}
function render(){
 for(let i of [2,3,4])pressed('day'+i,day===i)
 pressed('desk',view==='desk');pressed('restart',view==='restart')
 const n=+$('sample').value,r=DBROWS[n],d=r.days[day-2],s=ARCHIVE.cases[n]
 if(view==='restart'){reboot(r);return}
 const actual=d.records.find(x=>x.po===order),x=s.decisions.find(x=>x.id===actual.decision)
 const prior=r.days[0].records.find(x=>x.po===order)
 const po=s.sources.orders.find(x=>x.id===order)
 say('line','Order '+order+'   /   '+po.finish+' '+po.item+' · Building '+po.block+' '+po.wing+'   /   Evidence through day '+day)
 say('title',x.status==='Verify'?'Block release until the evidence is clear.':x.status==='Hold'?'Hold the order. Ask for bronze.':'Keep the original specification.')
 show('counts',Object.entries(d.counts).map(([t,v])=>pill(t,v+' '+t)).join(''))
 show('path',[
 box('Known on day 2',prior.recorded,order==='09'?'D1 marks these handles for display.':'First decision · '+prior.decision),
 box('Known on day '+day,actual.recorded,x.reason,x.status!=='Keep'),
 box('PostgreSQL cross-check',actual.computed,(actual.matches?'Agrees':'Mismatch')+' · '+x.next)
 ].join(''))
 show('orders',d.records.map(row=>'<button class="'+row.computed+'" id="order'+row.po+'" aria-pressed="'+(row.po===order)+'">'+row.po+'<span>'+row.computed+'</span></button>').join(''))
 for(let row of d.records)on('order'+row.po,()=>{order=row.po;doc=null;redraw()})
 say('narration',d.records.filter(x=>x.matches).length+' of 17 agree. Select an order to inspect its evidence. Only the last valid review determines the mock queue.')
 if(!x.evidence.includes(doc))doc=x.evidence.at(-1)
 const [title,time,body]=sourceItem(doc,s.sources)
 show('source','<small>Original sources · '+x.id+'</small><div id=sources class=buttonbar>'+x.evidence.map((id,k)=>'<button id=ref'+k+' aria-pressed="'+(id===doc)+'">'+safe(id)+'</button>').join('')+'</div><div id=evidence><h3>'+safe(title)+'</h3><p>'+safe(body)+'</p><small>'+safe(time)+'</small></div>')
 x.evidence.forEach((id,k)=>on('ref'+k,()=>{doc=id;render()}))
 show('trace','<small>Why the other choice fails</small><h3>'+safe(x.rejected)+'</h3>'+callout('Meko Local → SQL',actual.recorded+' → '+actual.computed)+'<div class=line><span class=mono>Message '+safe(actual.message)+'</span></div><details><summary>How the two records agree</summary><p>SQL checks dates, location, item, finish, signatures and conflicting uses directly from the original documents. Meko returns the latest recorded decision on the same day.</p></details>')
}
function reboot(r){
 const result=r.days[2],writers=r.workers.slice().sort((a,b)=>b.fresh-a.fresh),total=result.counts.Keep
 say('line',r.name+'   /   Final checkpoint · Day 4   /   Local PostgreSQL 16.16')
 say('title','A saved review must survive two restarts.')
 show('counts',pill('Keep',total+' mock notices')+pill('good','0 real sends'))
 show('path',[box('01 · Meko Local','PID '+r.meko.join(' → '),'Read conversation turns after the server restart. Retrieve the original approvals.'),
 box('02 · PostgreSQL','1 → '+total+' rows','A disconnected transaction left zero rows. One committed receipt survived a database restart.'),
 box('03 · Back to Meko','0 duplicates','Two writers raced. A separate reader verified the resulting checkpoint artifact.')].join(''))
 show('orders','')
 say('narration','A held order, a changed trace and an update to a saved source were all rejected. The queue is a local simulation.')
 show('source','<small>Two concurrent database sessions</small><h3>Which writer recorded the rest?</h3>'+writers.map(x=>callout('Backend '+x.pid,x.fresh+' new entries')).join('')+callout('One more retry','0 new entries'))
 show('trace','<small>Verified handoff · '+r.author+' → '+r.reader+'</small><h3>The database result returned to Meko.</h3><p class=mono>Artifact '+r.hash+'</p><p class=mono>Message '+r.message+'</p><details><summary>PostgreSQL start times</summary><p>'+r.pg.join('<br>')+'</p></details><p>Private Unix socket only. No hosted database or live supplier connection.</p>')
}
render()
