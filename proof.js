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
 page=i
 for(const [n,b] of [...q('track').children].entries()){
  b.classList.toggle('selected',i===n);b.setAttribute('aria-pressed',i===n?'true':'false')
 }
 render(records[Number(q('case').value)],i)
}
function start(list){
 list.forEach((x,i)=>q('case').add(new Option(x,i)))
 labels.forEach((x,i)=>{let b=document.createElement('button');b.id='step'+i;b.innerHTML='<i>0'+(i+1)+'</i>'+x;b.onclick=()=>openStep(i);q('track').append(b)})
 q('case').onchange=()=>openStep(page);openStep(0)
}

const labels=['Find order 09','Read the proof','Race two readers','Reject a bad record']
function render(r,i){
 const log=r.log,versions=log.trace.slice(0,-1).filter(x=>x.value.order==='09')
 const list=versions.map(x=>x.value),first=list[0],last=list.at(-1),repeat=r.repeat
 const source=log.sources,docs=source.docs.filter(x=>x.order==='09'),pair=r.pair
 const held=last.status==='Hold',need=last.status==='Verify',tags=['Keep','Hold','Verify']
 const current=Object.values(Object.fromEntries(log.trace.slice(0,-1).map(x=>[x.value.order,x.value])))
 const signatures=last.evidence.filter(x=>!['PO-09','R2'].includes(x)).map(id=>docs.find(x=>x.source===id))
 const counts=tags.map(tag=>current.filter(x=>x.status===tag).length)
 if(i===0)set(i,last.status==='Keep'?'Order 09 can still go ahead.':held?'The order stayed the same. Its purpose changed.':'The next step is to verify the evidence.',[
 ['Order 09','Silver handles','Building B  /  East wing'],
 ['Known on day 2',first.status,'Display sample  /  approval D1'],
 ['Known on day 4',last.status,need?'Signed evidence required':held?'Installed fittings need bronze':'Display exception still applies',held||need]],
 'The purchase date stays on day 2. '+last.reason+' '+last.next,
 'Order 09 · decision history',list.map(x=>line('Day '+x.known,x.evidence.join('  ·  '),x.status,x.status!=='Keep')),
 ['Rule R2','Which use matters?',source.rule+' A future instruction, an unrelated order and a later receipt of an older approval each have different effects. Switch cases to compare them.',current.length+' distinct orders   /   '+counts.map((x,i)=>x+' '+tags[i]).join('   /   ')])
 if(i===1)set(i,'Read the original evidence before deciding.',[
 ['First approval','D1 · Display','Effective day 1  /  received day 1'],
 ['Applicable record',signatures.map(x=>x.doc).join(' + '),signatures.map(x=>'D'+x.effective+' → D'+x.received+' '+(x.attached?'signed':'missing')).join(' / '),need],
 ['Latest decision',last.status,'Order date fixed on day 2',held||need]],
 'The first date tells us when the instruction applies. The second tells us when the buyer received it. '+last.rejected,
 'Source documents · Order 09',docs.map(x=>line(x.doc+' · '+x.use,'Effective D'+x.effective+' / received D'+x.received+' '+x.time,x.attached?'Signed':'Missing',!x.attached)),
 ['Meko assessment message',last.id,signatures.map(x=>x.content).join(' '),'Message '+versions.at(-1).id])
 if(i===2)set(i,'Two reviewers return with only the run label.',[
 ['Server restarted','PID '+r.serverBefore+' → '+r.serverAfter,'1 stored notice   /   0 handles passed'],
 ['Parallel readers','PID '+pair[0].pid+' + '+pair[1].pid,'Both loaded the same first checkpoint'],
 ['One final record',repeat.mockAfter+' mock notices',repeat.final+' reviews  /  0 real dispatches']],
 'Both workers finished reading before either could save. The same message seed produced one final acknowledgment. A third worker repeated the review and added nothing.',
 'Returned checkpoint · first 12 characters',pair.concat(repeat).map((x,j)=>line(j===2?'Repeat read':'Reviewer '+(j+1),x.key.slice(0,12)+' · '+x.ms+' ms',x.loaded+' → '+x.final)),
 ['Meko Local','One shared final message','Each worker recovered the source, decisions and review prefix from conversations. The final ledger matches the earlier sequential experiment. A mock ledger does not guarantee external delivery.','Message '+log.reviewTrace[1].id])
 if(i===3)set(i,'A stored notice is not proof that it was allowed.',[
 ['Order 07','Hold','Installed silver handle'],
 ['Test record','Notice added','A held order replaces one eligible ID',true],
 ['New reviewer','Blocked','0 new turns  /  0 dispatches']],
 'The test record has a valid content digest. The reviewer replays each decision and rejects the inconsistent entry before writing another checkpoint.',
 'Measured rejection',[
 line('Before review','3 conversation turns','Stored'),line('Validation','Exit '+r.rejected.exit,'Blocked',true),line('After review',r.rejected.turnsAfter+' conversation turns','Stable')],
 ['Audit boundary','What the report covers','The report uses the last valid checkpoint. A separate negative test appended the invalid record to a disposable context. No live purchase or dispatch service was connected.','Rejected object '+r.rejected.hash])
}
start(records.map((r,i)=>'0'+(i+1)+'   '+r.log.sources.case))

