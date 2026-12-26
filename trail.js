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


const t=TRAIL,v=t.tools
const stage=[
 ['Intake',5,'The buyer remembers the original exception.','The buyer stores a day 2 reminder. It was true when the order was placed. Reusing it without a date would miss the new approval.'],
 ['Assessment',27,'The assessor checks all three dates.','The assessor finds the earlier reminder. Original documents show that the installation claim lacks a signature on day 3.'],
 ['Correction',33,'The editor refuses to share a stale conclusion.','PostgreSQL confirms the three decision messages. The signed copy is now available. The buyer updates the same memory and the editor checks it before promotion.'],
 ['Restart',39,'A new reader finds the correction.','After Meko restarts, working memory returns zero results. The shared knowledge base returns one corrected reminder. The reader checks the original approval again.'],
 ['Handoff',44,'Quality control reads the saved outcome.','A fifth role retrieves the checkpoint and verifies the guidance together with its SQL results and source. The final message confirms receipt.']
]
const records=t.trace.filter(x=>x.value.order==='09')
for(let [j,s] of stage.entries()){
 let b=document.createElement('button')
 b.id='chap'+j;b.textContent='0'+(j+1)+'   '+s[0];b.onclick=()=>showAt(s[1]);$('chapters').append(b)
}
for(let x of v)$('calls').add(new Option(String(x.number).padStart(2,'0')+'   '+x.tool,x.number))
$('calls').onchange=()=>showAt(+$('calls').value)
on('prev',()=>showAt(+$('calls').value-1));on('next',()=>showAt(+$('calls').value+1))
function showAt(n){
 let x=v[n-1],k=stage.findIndex(s=>s[0]===x.phase),s=stage[k]
 $('calls').value=n;$('prev').disabled=n<=1;$('next').disabled=n>=v.length
 stage.forEach((_,i)=>pressed('chap'+i,i===k))
 say('tag','Chapter '+(k+1)+' / 5   ·   '+s[0]+'   ·   '+v.filter(y=>y.phase===s[0]).length+' application calls')
 say('lead',s[2])
 show('path',t.corrected.sql.map((r,i)=>box('Day '+r.cutoff+'   /   '+records[i].value.id,r.computed,records[i].value.reason,r.computed!=='Keep')).join(''))
 say('narration',s[3])
 say('what',n<5?'Reminder being prepared':n<33?'Original reminder':n<35?'Correction under review':'Shared correction')
 say('wording',n<33?t.stale:t.corrected.answer);say('memory',t.corrected.memory)
 show('orders',records.map(r=>'<p>'+safe(r.value.id+' · '+r.value.evidence.join(' / '))+'</p><span class=mono>'+safe(r.id)+'</span>').join(''))
 say('stamp','Call '+n+' of 46   /   '+x.role+'   /   '+(x.us/1000).toFixed(3)+' ms')
 say('action',x.tool)
 show('details','<small>Conversation</small><p class=mono>'+safe(x.conversation)+'</p><div class="line cell"><small>'+(x.hits!==undefined?'Search hits':'Record')+'</small><span class=mono>'+safe(x.record??x.hits??'Conversation')+'</span></div>')
}
showAt(5)

