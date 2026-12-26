'use strict'
const $=id=>document.getElementById(id),html=(x,h)=>$(x).innerHTML=h,txt=(x,t)=>$(x).textContent=t
const nonce=document.querySelector('meta[name=session]').content,local=location.hostname==='127.0.0.1'&&nonce!=='PRIVATE-LAB-NONCE'
async function stream(data,cb){
 const res=await fetch('/compute',{method:'POST',headers:{'Content-Type':'application/json','X-Session':nonce},body:JSON.stringify(data)})
 if(!res.ok)throw Error('Run unavailable. Close other running experiments before retrying.')
 let chunk='',reader=res.body.pipeThrough(new TextDecoderStream()).getReader()
 while(true){let {value,done}=await reader.read();if(done)break
 chunk+=value;let lines=chunk.split('\n');chunk=lines.pop()
 for(let line of lines){const e=JSON.parse(line);if(e.type==='error')throw Error(e.message);cb(e)}
 }
}
function save(name,data){let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));a.download=name+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),850)}
function on(id,f){$(id).onclick=f}

const all=ARCHIVE.cases, views=['compare','history','chat','resume','audit'], labels=['Intake','Assessment','First notice','Recovery','Repeat']
let c,day=3,mode='compare',order='09',step=3,timer,ref,study
html('case',all.map((x,i)=>'<option value='+i+'>'+x.sources.case+'</option>').join('')+'<option hidden value=sim>What-if · local only</option>')
const visible=(d=day)=>c.decisions.filter(x=>x.known<=d), latest=(d=day)=>Object.values(Object.fromEntries(visible(d).map(x=>[x.order,x]))),pick=d=>latest(d).find(x=>x.order===order)
const tag=x=>'<b class="badge '+x.status+'">'+x.status+'</b>'
const chip=id=>{
 let [label,time,contents]=doc(id)
 let name=id.startsWith('D1-')?'Display':id.startsWith('I2-')?(time.includes('No attachment')?'Missing copy':contents.includes('installation')?'Installation':'Display'):id==='R2'?'Drawing':id.startsWith('PO-')?'Order':'Approval'
 return '<button title="'+label+' · '+time+' · '+contents+'" data-ref="'+id+'">↗ '+name+' · '+id+'</button>'
}, links=x=>'<div class=evidence>'+x.evidence.map(chip).join('')+'</div>'
function doc(id){
 let d=c.sources.docs.find(x=>x.source===id&&x.received<=day),o=c.sources.orders.find(x=>'PO-'+x.id===id)
 if(d)return ['Approval '+d.doc+' · Order '+d.order,'Applies D'+d.effective+'   /   Received D'+d.received+' · '+d.time+'   /   '+(d.attached?'Signed copy':'No attachment'),d.content]
 if(o)return ['Purchase order '+o.id,'Day 2 · '+o.block+' '+o.wing,o.quantity+' × '+o.finish+' '+o.item]
 return ['Drawing R2','Day 2 · Specification','Installed handles on B East require bronze. Display samples are exempt.']
}
function source(id){
 ref=id
 let [title,time,body]=doc(id)
 html('context','<div class="bar event"><small id=ref>ORIGINAL   /   '+id+'</small><span class=time>'+time+'</span></div><h2>'+title+'</h2><p>'+body+'</p>')
}
function card(x,isNew){
 return '<article class="paper panel '+(isNew?'current':'')+'"><div class=bar><small>'+(isNew?'Known through day '+day:'As known on day 2')+'   /   '+x.id+'</small>'+tag(x)+'</div><h2>Order '+x.order+'</h2><p>'+x.reason+'</p><div class=bodytext>'+x.next+'</div>'+links(x)+'<details><summary>Why reject the alternative?</summary><p>'+x.rejected+'</p></details>'+'</article>'
}
function showStep(i){
 step=i;remember()
 let e=c.events[i],prev=c.events[2],r=c.events[3]
 html('stages',c.events.map((x,j)=>'<button class="'+(i===j?'selected ':'')+(x.exit?'halted':'')+'" id=stage'+(j+1)+'><small>0'+(j+1)+' · '+(x.exit?'Exit '+x.exit:'Saved')+'</small><strong>'+labels[j]+'</strong><em>PID '+x.pid+' · '+x.ms+' ms</em></button>').join(''))
 c.events.forEach((_,j)=>on('stage'+(j+1),()=>{clearInterval(timer);showStep(j)}))
 let notes=['A new process stored 17 orders, the rule and approval records as one Meko artifact.', 'The assessor wrote '+c.decisions.length+' versions, then exited. A new process read its artifact from Meko.', 'Review stopped after one mock notice. The Meko server was then stopped and restarted.', 'After the server restart, a fresh reviewer fetched checkpoint '+prev.artifact.slice(0,10)+'… and completed '+e.reviewed+' reviews. PID '+prev.pid+' → '+e.pid+' · '+prev.mock+' → '+e.mock+' mock notices · repeat +0.', 'A fifth process repeated the review. Same artifact, same two conversation turns, zero extra notices.']
 html('stageInfo','<div class=bar><h2 class=event>'+labels[i]+' · '+(e.mock==null?e.turns+' conversation turn'+(e.turns===1?'':'s'):e.mock+' mock notice'+(e.mock===1?'':'s'))+'</h2><span class=time>SHA-256   '+e.artifact.slice(0,15)+'…</span></div><p>'+notes[i]+'</p><details class=wrap><summary>Conversation and artifact IDs</summary><code>'+e.conversation+' · '+e.turns+' turn(s)<br>'+e.artifact+'</code></details><button id=inspect>Verify &amp; inspect artifact</button><div id=digest></div>')
 on('inspect',inspectArtifact)
}
function render(){
 remember();$('proof').disabled=!c.events
 clearInterval(timer)
 let list=latest(),k=list.filter(x=>x.status==='Keep').length,v=list.filter(x=>x.status==='Verify').length
 txt('asof','Through day '+day)
 html('counts','<b>'+k+' of 17 eligible for mock notices</b> <span>'+(17-k-v)+' Hold · '+v+' Verify</span><b>0 real notices sent</b>')
 txt('msg',mode==='resume'?'Complete run for this scenario · Includes all received evidence. Times are measured worker durations.':mode==='audit'?'Only the latest decision controls the queue. Choose an order to inspect the rejected alternative.':mode==='compare'?'Select a source below to read the original. Only the evidence cutoff moves.':'Only records available through day '+day+' are shown.')
 txt('source',c.events?'Meko Local · verified replay':'Local simulation · no Meko writes')
 txt('scope',c.events?'Case '+(c.case+1)+' of 9  /  '+visible().length+' decision versions visible':'New simulation · isolated Python worker')
 for(let i of [2,3,4])$('day'+i).classList.toggle('selected',i===day)
 for(let m of views)$(m).classList.toggle('selected',m===mode)
 $('resume').disabled=!c.events
 $('pair').hidden=mode!=='compare';$('feed').hidden=!['chat','history','audit'].includes(mode);$('record').hidden=mode!=='resume'
 if(mode!=='compare')html('pair','');if($('feed').hidden)html('feed','')
 $('context').hidden=mode==='resume'
 if(mode==='resume'){showStep(step);return}
 if(mode==='compare'){
  html('pair',card(pick(2),false)+card(pick(day),true))
  source(pick(day).evidence.at(-1))
 }else{
 $('context').hidden=true
 if(mode==='chat'){
  let seq=c.sources.docs.filter(d=>d.received<=day).map(d=>[d.received,d.time,d.source])
  seq.push([2,'07:00','R2'],...c.sources.orders.map(o=>[2,'08:00','PO-'+o.id]))
  html('feed','<h2>Intake transcript</h2><p>Chronological reconstruction from the same source records.</p><div class=tablebox>'+seq.sort().map(([d,t,id])=>'<div class=entry><small>Day '+d+' · '+t+' · '+doc(id)[0]+'</small><p>'+doc(id)[2]+'</p>'+chip(id)+'</div>').join('')+'</div>')
 }else{
  html('feed','<h2>'+(mode==='history'?'Decision history':'Mock notice queue')+'</h2><div class=tablebox><table><thead><tr><th>Order</th><th>Known</th><th>Decision</th><th>Queue</th><th>Evidence</th></tr></thead><tbody>'+((mode==='audit')?list.slice().sort((a,b)=>Number(a.status==='Keep')-Number(b.status==='Keep')):visible()).map(x=>'<tr><td><button data-order="'+x.order+'">'+x.order+'</button></td><td>Day '+x.known+'</td><td>'+tag(x)+'</td><td>'+(!list.includes(x)?'Superseded':x.status==='Keep'?'Eligible':'Blocked')+'</td><td>'+links(x)+'</td></tr>').join('')+'</tbody></table></div>')
 }
 }
 document.querySelectorAll('[data-ref]').forEach(b=>b.onclick=()=>{$('context').hidden=false;source(b.dataset.ref);$('context').scrollIntoView({block:'nearest'});if(study)study.opened.push([mode,day,b.dataset.ref])})
 document.querySelectorAll('[data-order]').forEach(b=>b.onclick=()=>{order=b.dataset.order;mode='compare';render()})
}

function change(x){
 $('restored').hidden=true
 c=x;day=Math.max(3,...x.sources.docs.map(v=>v.received));order='09';step=3;mode='compare';$('case').value=x.case??'sim';render()
}
for(let v of views)on(v,()=>{mode=v;if(v==='resume')day=Math.max(3,...c.sources.docs.map(x=>x.received));render()})
for(let i of [2,3,4])on('day'+i,()=>{day=i;if(mode==='resume')mode='compare';render()})
on('play',()=>{clearInterval(timer);showStep(0);timer=setInterval(()=>{showStep(step+1);if(step===4)clearInterval(timer)},1700)})
on('missing',()=>change(all[1]))
on('restore',()=>change(all[7]))
on('save',()=>save('order-review',c))
$('case').onchange=()=>change(all[+$('case').value])
$('whatif').hidden=!local
on('whatif',()=>{$('edit').hidden=!$('edit').hidden;$('edit').scrollIntoView({block:'nearest'})})
on('run',async()=>{
 const parameters={when:+$('when').value,applies:+$('applies').value,kind:$('kind').value}
 $('run').disabled=true
 try{await stream(parameters,x=>{change(x);window.scrollTo(0,0)})}catch(e){txt('msg',e.message)}finally{$('run').disabled=false}
})
const tasks=['Was 09 eligible on day 2?','Which rule applies to installed handles?','Which approval established display use?','When did I2 arrive?','What should happen now?','What if I2’s attachment is missing?']
on('study',()=>{
 $('quiz').hidden=!$('quiz').hidden
 if($('quiz').hidden){clearInterval(study?.clock);study=null;return}
 change(all[0])
 const answers=['Yes','R2','D1','Day 3','Hold','Verify'],options=[['No','Yes'],['R2','R1'],['I2','D1'],['Day 2','Day 3'],['Hold','Keep','Verify'],['Keep','Verify','Hold']]
 html('quiz','<div class=bar><h2>Two-minute review · Standard case · Order 09</h2><b id=remaining></b></div>'+tasks.map((q,i)=>'<div class="task bar">'+q+'<select id=q'+i+' aria-label="'+q+'"><option value="">Choose</option>'+options[i].map(x=>'<option>'+x+'</option>').join('')+'</select></div>').join('')+'<button id=score class=primary>Check answers</button> <b id=report></b>')
 study={start:performance.now(),opened:[]}
 function finish(){clearInterval(study.clock);$('score').disabled=true;let n=answers.filter((x,i)=>$('q'+i).value===x).length;txt('report',n+' / 6 correct · '+((performance.now()-study.start)/1000).toFixed(1)+' s · '+study.opened.length+' source opens')}
 study.clock=setInterval(()=>{let left=Math.ceil(120-(performance.now()-study.start)/1000);txt('remaining',left+' s');if(left<1)finish()},250)
 on('score',finish);$('quiz').scrollIntoView({block:'nearest'})
})

function canonical(value){
 if(Array.isArray(value))return '['+value.map(canonical).join(', ')+']'
 if(value&&typeof value==='object')return '{'+Object.keys(value).sort().map(k=>JSON.stringify(k)+': '+canonical(value[k])).join(', ')+'}'
 return JSON.stringify(value).replace(/[^\x20-\x7e]/g,s=>'\\u'+s.charCodeAt(0).toString(16).padStart(4,'0'))
}
async function inspectArtifact(){
 clearInterval(timer)
 const [i,x]=[step,c],e=x.events[i],box=$('digest')
 let payload=i===0?x.sources:i===1?{sources:x.events[0].artifact,records:x.decisions}:i===2?{assessments:x.checkpoint.assessments,mock:x.checkpoint.mock.slice(0,1),reviews:x.checkpoint.reviews.slice(0,1)}:x.checkpoint
 let str=canonical(payload)
 try{
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(str))),n=>n.toString(16).padStart(2,'0')).join('')
 if(hash!==e.artifact)throw Error('Digest mismatch. Recheck the source archive.')
 box.innerHTML='<div class=bar><span class=time>Digest verified · archived payload</span><button id=exportPayload>Export bytes</button></div><p id=example></p><pre class=wrap id=artifact style="white-space:pre-wrap;max-height:210px;overflow:auto;padding:10px;background:#10223c"></pre>'
 const record=i===0?x.sources.docs.filter(d=>d.order==='09'):i===1?x.decisions.filter(d=>d.order==='09'):i===2?payload:x.checkpoint.reviews.filter(r=>r.id.endsWith('PO09'))
 box.querySelector('#example').textContent=i===2?'First checkpoint reproduced from the verified prefix of the review ledger.':'Extract for order 09. The digest covers the complete payload.'
 box.querySelector('#artifact').textContent=JSON.stringify(record,null,2)
 box.querySelector('#exportPayload').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([str],{type:'application/json'}));a.download=e.artifact+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),900)}
 }catch(error){box.textContent=error.message||'Use the Python verifier to check this artifact.'}
}

const viewKey='right-yesterday-v3-archive'
function remember(){
 if(!c?.events)return
 const state={scenario:c.case,day,order,mode,step}
 try{localStorage.setItem(viewKey,JSON.stringify(state))}catch{}
}
function reopen(){
 let view
 try{view=JSON.parse(localStorage.getItem(viewKey))}catch{}
 if(view&&Number.isInteger(view.scenario)&&all[view.scenario]&&[2,3,4].includes(view.day)&&views.includes(view.mode)&&Number.isInteger(view.step)&&view.step>=0&&view.step<=4&&all[view.scenario].sources.orders.some(o=>o.id===view.order)){
  c=all[view.scenario];day=view.day;order=view.order;mode=view.mode;step=view.step
  $('case').value=c.case;render()
  $('restored').hidden=false
 }else change(all[0])
}
on('reset',()=>{change(all[0]);$('restored').hidden=true})
on('proof',()=>{
 mode='resume';step=3;day=Math.max(3,...c.sources.docs.map(x=>x.received));render();inspectArtifact()
})
reopen()
