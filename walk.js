'use strict'
const $=id=>document.getElementById(id)
const rows=[]
const safe=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const put=(group,title,caption,advance,seconds,draw,evidence,pick)=>rows.push({group,title,caption,advance,seconds,draw,evidence,pick})
const h=(tx,cls='body')=>'<div class="'+cls+'">'+safe(tx)+'</div>'
const part=(info,body,cls='')=>'<section class="block '+cls+'">'+h(info,'k')+body+'</section>'
const card=(info,big,text,cls='')=>part(info,h(big,'big')+h(text),cls)
const grid=(...bits)=>'<div class="'+(bits.length===3?'three':'two')+'">'+bits.join('')+'</div>'
const tear='<div class=tear></div>'
let cursor=0,selected='',inspected=false
const marks=(s,cls='fg')=>'<strong class="'+cls+'">'+safe(s)+'</strong>'
const proof=(label,x)=>h(label+'  /  '+x,'code')
const assert=(x,reason)=>{if(!x)throw Error('Record mismatch. '+reason)}


const t=D.run,c=t.tools,order=t.original.orders.find(x=>x.id==='09'),src=t.original.docs.filter(x=>x.order==='09')
const [approval,cover,signed]=src
const [keep,verify,hold]=t.trace.filter(x=>x.value.order==='09')
const [sKeep,sHold]=D.control.messages
const m=i=>c[i-1]
const call=i=>{const q=m(i);return '#'+String(i).padStart(2,'0')+'  '+q.tool+'  ·  '+q.role}
const receipt=i=>proof('Meko Local',call(i))
const mon=(i)=>h((m(i).record||t.corrected.source).slice(0,18)+'…','code')
const item=v=>'Order '+order.id+' · '+order.finish+' handles'
const steel=(v)=>'<svg class=steel viewBox="0 0 240 103" role=img aria-label="Silver cabinet handle"><defs><linearGradient id="'+v+'" x2="0" y2="1"><stop stop-color="#606e7e"/><stop offset=".23" stop-color="white"/><stop offset=".47" stop-color="#a2b2bf"/><stop offset=".71" stop-color="#546074"/><stop offset="1" stop-color="#b7c1ce"/></linearGradient></defs><ellipse cx="121" cy="78" rx="106" ry="13" fill="#081529" opacity=".16"/><path d="M22 79V40Q22 18 45 18H195Q218 18 218 40V79" fill="none" stroke="#344357" stroke-width="26"/><path d="M22 79V40Q22 18 45 18H195Q218 18 218 40V79" fill="none" stroke="url(#'+v+')" stroke-width="23"/><path d="M25 33Q27 16 45 15H195Q209 15 214 27" fill="none" stroke="#ebf7ff" stroke-width="3"/></svg>'
assert(keep.value.status==='Keep'&&verify.value.status==='Verify'&&hold.value.status==='Hold','decision chain')
assert(approval.attached&&!cover.attached&&signed.attached&&signed.effective===2&&cover.received===3&&signed.received===4,'I2')
assert(m(5).record===m(33).record&&m(35).record===m(33).record&&m(39).hits===1&&m(38).hits===0&&m(40).record===t.corrected.source,'tool records')
assert(m(41).record===m(44).record&&m(45).record===t.ack&&t.dispatch===0,'checkpoint')
assert(sKeep.value.status==='Keep'&&sHold.value.status==='Hold'&&D.control.paper.attached,'signed comparison')
const known=(x)=>'Known on Day '+x.value.known
function paper(x){
 return part('Approval '+x.doc+'  ·  '+(x.attached?'signed copy':'cover only'),
 h(x.attached?x.use:'No signature','big')+h('Effective Day '+x.effective+'   /   Received Day '+x.received,'body')+tear+h(x.content,'quote')+h(x.source,'code'),'paper')
}
function decision(x){
 const v=x.value
 return part(known(x)+'  ·  order '+v.order,h(v.status,'big '+(v.status==='Keep'?'fg':'hot'))+h(v.reason)+tear+h('Meko message   '+x.id.slice(0,14)+'…','code'))
}
function compare(){
 return grid(part('Display   /   Approval D1',steel('fit1')+h('Keep','big fg')+h('Silver is allowed for display.')),
 part('Installation   /   signed I2',steel('fit2')+h('Hold','big hot')+h('Drawing R2 requires bronze.'),'paper'))
}
const intro='01    THE ORDER', contrast='02    TWO EVIDENCE HISTORIES', save='03    CORRECT THE MEMORY', retrieve='04    AFTER RESTART', assess='05    NEXT READER  /  YOUR DECISION'
put(intro,item(),'One buyer can be right on both days. What changed after the purchase?','Read the reminder',5,()=>compare()+receipt(5),{order,original:approval,updated:signed,stored:m(5)})
put(intro,'What did the buyer remember?','This saved reminder was true when the 28 silver handles were ordered on Day 2.','Look it up',7,()=>part(call(5),h('“'+t.stale+'”','quote')+tear+mon(5),'paper hero')+h(JSON.stringify({number:m(5).number,role:m(5).role,tool:m(5).tool,us:m(5).us}),'code')+h('Meko Local · recorded memory text · B East · '+order.quantity+' handles','lead'),{call:m(5),saved:t.stale})
put(intro,'One match is a clue.','The assessor retrieves the old reminder and opens the original evidence. The date of the evidence still matters.','Open approval D1',7,()=>grid(
 card(call(8),m(8).hits+' match','A saved display exception for this order.','hero'),
 part(call(9),h('Source bundle','big')+h('Order, approvals and the drawing.')+mon(9),'paper hero'))+h('The same source identifier is checked again after restart.','lead'),[m(8),m(9)])
put(intro,'D1 approved a display sample.','The purchase date stays fixed at Day 2. R2 exempts display samples, so the first decision stands.','Read drawing R2',7,()=>grid(paper(approval),decision(keep)),[approval,keep])
put(intro,'The drawing never changed.','The rule depends on intended use. A change from display to installation would change the result.','Change the cutoff',6,()=>part('Drawing R2    /    original text',h(t.original.rule,'quote')+tear+h('Purchased Day 2    ·    B East    ·    silver finish','body'),'paper focal'),{rule:t.original.rule,order})
put(contrast,'Day 3 with a signed approval.','In the standard history, I2 arrives on Day 3 but covers Day 2. The buyer must hold order 09.','Remove the signature',7,()=>grid(paper(D.control.paper),decision(sHold))+h('Standard run   /   signed on receipt   /   purchase date unchanged','code'),D.control)
put(contrast,'Same date. Missing attachment.','In a separate history, only the cover arrived. Day 3 cannot use a signature that appears tomorrow.','Compare Day 3',7,()=>grid(paper(cover),decision(verify))+receipt(27),[cover,verify,m(27)])
put(contrast,'The missing page changes the answer.','Both records are effective on Day 2 and received on Day 3. One contains signed evidence.','Open Day 4',6,()=>grid(
 card('Standard   /   signed I2',sHold.value.status,'Installation is confirmed. Silver is blocked.','hero'),
 card('Alternate   /   missing signature',verify.value.status,'Block release and ask for the signed copy.','paper hero'))+h('We follow the alternate history from here.','lead'),[sHold,verify])
put(contrast,'Day 4 supplies the missing copy.','The original Day 3 review remains intact. Only the new cutoff can use the recovered page.','Verify the records',7,()=>grid(paper(signed),decision(hold))+receipt(28),[signed,hold,m(28)])
put(save,'Can the team trust the new advice?','PostgreSQL recomputed these three decisions. Each matches its saved Meko message.','Update the memory',7,()=>grid(...t.corrected.sql.map((x,i)=>{
 const v=[keep,verify,hold][i];assert(x.computed===v.value.status&&x.message===v.id,'SQL join')
 return part('Day '+x.cutoff+'    /    SQL + Meko',h(x.computed,'big')+h('Saved   '+v.value.status)+tear+h('Message '+x.message.slice(0,12)+'…','code'),i===2?'paper hero':'hero')
}))+h('Separate PostgreSQL 16.16 process · synthetic documents · no outgoing notices','code'),t.corrected.sql)
put(save,'Repair the same memory.','The buyer replaces the old reminder only after the evidence check. Both texts are written examples.','Promote the correction',8,()=>grid(
 part(call(5),mon(5)+h(t.stale,'quote')),
 part(call(33),mon(33)+h(t.corrected.answer),'paper'))+h('Same memory ID. Only the guidance changes.','lead'),{before:t.stale,after:t.corrected.answer,tools:[m(5),m(33),m(34)]})
put(save,'Share the rule, keep the sources.','The corrected text moves into shared knowledge. It points readers back to signed evidence.','Inspect the restart',6,()=>part(call(35),h('Promoted','big')+h('Lesson    '+t.corrected.lesson,'code')+tear+h(t.corrected.answer),'paper hero')+receipt(36),[m(35),m(36),t.corrected])
put(retrieve,'A new reader looks for order 09.','After Meko restarts, the old memory returns no match. The shared search finds one corrected lesson.','Read the result',7,()=>grid(
 card(call(38),m(38).hits+' matches','No active working-memory hit.','hero'),
 card(call(39),m(39).hits+' lesson','The shared correction is available.','paper hero'))+h('A separate client plays the next reader. No human participant is inferred.','code'),[m(37),m(38),m(39)])
put(retrieve,'The lesson is a lead. Check the page.','The new client reopens the same artifact. The source identifier matches the assessor’s copy.','Open the source',6,()=>grid(
 part('Shared guidance',h(t.corrected.answer)+tear+h(JSON.stringify({number:m(39).number,role:m(39).role,tool:m(39).tool,hits:m(39).hits}),'code')),
 part(call(40),h('Original evidence','big')+mon(40)+tear+h('Matches call #09 after restart.'),'paper'))+h('The next step lets you check the decision on those records.','lead'),[m(9),m(40),t.corrected.answer])
function vote(){
 let ok=selected==='Hold'
 return grid(part('Source 01  /  drawing R2',h(t.original.rule,'quote')),
 part('Source 02  /  signed I2',h(signed.content,'quote')+h('Effective Day 2    /    Signed copy received Day 4','small'),'paper'))+
 '<div class=jury>'+['Keep','Verify','Hold'].map(x=>'<button type=button data-pick="'+x+'" data-choice="'+(x===selected)+'">'+x+'</button>').join('')+'</div>'+
 h(!selected?'Choose a decision to check it against the saved review.':ok?'Matches Day 4. The signed copy changes the permitted finish.':selected==='Keep'?'Check the use. This order is no longer for display.':'The signed copy is now present. Check the required finish.',ok?'body fg':'body hot')
}
put(assess,'What should happen to order 09?','Choose Keep, Verify or Hold for the 28 silver handles. This automated demo changes no saved decision.','Check the match',8,vote,[signed,t.original.rule,order],'Hold')
put(assess,'The next buyer can explain the hold.','Installation requires bronze. Ask for a substitute and keep the earlier display decision in the audit trail.','Check the handoff',7,()=>grid(
 part('Your selection  /  matched',h('Hold','big fg')+h(hold.value.next)+tear+h('Last decision   '+hold.id.slice(0,16)+'…','code')),
 part('Rechecked against SQL',h(t.corrected.sql[2].computed,'big')+h('The missing copy was recovered before the decision changed.'),'paper'))+h('No notice was sent. The interactive answer stays on this page.','code'),[hold,t.corrected.sql[2]])
put(retrieve,'Quality control finds the same record.','The next reader saves a checkpoint. A separate role reads that exact artifact and acknowledges receipt.','Check delivery',7,()=>grid(
 part(call(41),h('Saved','big')+mon(41)),
 part(call(44),h('Matched','big')+mon(44),'paper'))+part(call(45),h('1 acknowledgment    ·    '+t.ack.slice(0,14)+'…','body')), [m(41),m(44),m(45)])
put('06    SEPARATE AUDIT  /  STANDARD HISTORY','How many notices left the system?','Two writers competed for the remaining queue. Only one added notices. The queue was never dispatched.','Return to order 09',8,()=>grid(
 card('Before restart','1 queued','The first commit survived.','hero'),
 card('After restart','13 more','One writer added 13. The other added none.','hero'),
 card('Queue total','14 queued','0 sent. A retry added nothing.','paper hero'))+h('Separate audit of 17 orders. The checkpoint acknowledgment is counted independently.','code'),D.queue)
put('07    ORDER 09  /  THE SIGNED SOURCE','The display approval was valid.','The signed installation order requires bronze. Hold the silver handles and retain both decisions.','',10,()=>grid(
 part('Day 2    /    display',h('Keep','big')+h(approval.content)+tear+h('The original review is preserved.')),
 part('Day 4    /    signed installation',h('Hold','big hot')+h(inspected?signed.content:'28 silver handles need a bronze substitute.')+tear+'<button id=inspect>'+(inspected?'Close signed I2':'Read signed I2')+'</button>','paper'))+h('Separate two-minute reader exercise available. No human results.','code'),[approval,signed,keep,hold])


for(const row of rows)assert(['Hold',undefined].includes(row.pick),'invalid decision step '+row.title)
function paint(){
 const q=rows[cursor]
 $('debug').open=false
 $('rail').firstElementChild.style.width=(100*(cursor+1)/rows.length)+'%'
 $('prev').disabled=!cursor
 $('next').textContent=(q.advance||'Start again')+' →'
 $('next').disabled=!!q.pick&&selected!==q.pick
 $('section').textContent=q.group
 $('count').textContent=String(cursor+1).padStart(2,'0')+'  /  '+rows.length
 $('page').innerHTML='<h1>'+safe(q.title)+'</h1>'+q.draw()
 $('caption').textContent=q.caption
 $('raw').textContent=JSON.stringify(q.evidence,null,2)
 $('page').querySelectorAll('[data-pick]').forEach(el=>{
    el.onclick=()=>{selected=el.dataset.pick;paint();$('page').querySelector('[data-pick="'+selected+'"]').focus({preventScroll:true})}
 })
 const inspect=$('inspect')
 if(inspect)inspect.onclick=()=>{inspected=!inspected;paint()}
 const box=$('page');box.classList.remove('run');void box.offsetWidth;box.classList.add('run')
}
function step(j){cursor=j;selected='';inspected=false;paint();window.scrollTo(0,0)}
$('prev').onclick=()=>{if(cursor)step(cursor-1)}
$('next').onclick=()=>{if(!$('next').disabled)step((cursor+1)%rows.length)}
window.probe=()=>({cursor,selected,inspected,pick:rows[cursor].pick||null,group:rows[cursor].group,title:rows[cursor].title,caption:rows[cursor].caption,seconds:rows[cursor].seconds,advance:rows[cursor].advance,stages:rows.length})
step(0)

