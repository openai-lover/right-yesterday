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

const labels=['Decision trace','Timeline','Transcript'],projects=['Juniper','Harbor','Terrace'],offsets=[3,8,14],key='ry-v5-study-2'
const mins=120000
let route=0,slot=0,results=[],state=null,clock=null
function toggles(mode){for(let id of ['begin','run','outcome'])$(id).hidden=id!==mode}
function scenario(p,m){
 const day=n=>'Day '+(offsets[p]+n),d1=day(1),d2=day(2),d3=day(3),d4=day(4)
 const src=ARCHIVE.cases[7].sources,records=DBROWS[7].days
 const no=['42','16','81'][p],r=['R5','R8','R3'][p],display=['G3','K4','N6'][p],install=['S8','M1','A7'][p]
 let docs=[]
 function put(key,id,at,role,text,group){docs.push({key,id,at,role,text,group})}
 put('scope',r,d2,'Design office','From '+d2+', installed handles for building B East require bronze. Display samples are exempt.','Drawing')
 put('order','PO-'+no,d2,'Buyer','The buyer selected silver handles on '+d2+' for building B East.','Purchase')
 put('first',display,d1,'Approver','Signed on '+d1+'. These handles are display samples. This approval applies from '+d1+'.','Purpose')
 put('missing',install+' cover',d3,'Intake','Received on '+d3+'. A cover sheet claims installation from '+d2+'. The signed attachment is missing.','Purpose')
 put('last',install+' signed',d4,'Approver','Signed installation approval. The recovered copy arrived on '+d4+' and applies from '+d2+'.','Purpose')
 for(let j=0;j<4;j++){
  let item=src.orders[j+1]
  put('other'+j,'PO-'+['31','68','22','93'][j],day(1+(j%3)),'Buyer','Different order. '+item.quantity+' units · '+item.finish+' '+item.item.toLowerCase()+' · building '+item.block+' '+item.wing+'.','Other order')
 }
 const byDate=[0,1,2,3,4,5,6,7,8].sort((a,b)=>Number(docs[a].at.slice(4))-Number(docs[b].at.slice(4)))
 const order=m===0?[1,0,2,3,4,5,6,7,8]:byDate
 const states=records.map(x=>x.order09.value.status)
 const options=['Keep','Hold','Verify']
 const questions=[
 ['What was justified on '+d2+'?',options,states[0]],
 ['Which approval allowed display use?',[display,install,r],display],
 ['Which record sets the bronze requirement?',[r,display,install],r],
 ['What should happen on '+d3+' with no signed attachment?',options,states[1]],
 ['When did the installation requirement apply to this order?',[d1,d2,d3,d4],d2],
 ['Once the signed copy arrives on '+d4+', what is justified?',options,states[2]]]
 return {no,docs,order,questions,project:projects[p],day:d2,method:labels[m],trace:records.map(x=>x.order09.id)}
}
const pick=()=>scenario((slot+2*route)%3,(slot+route)%3)
function store(){try{sessionStorage.setItem(key,JSON.stringify({route,slot,results,state}))}catch(e){}}
function elapsed(){return Math.max(0,Date.now()-state.start)}
function status(){
 const unique=new Set(state.opens.map(x=>x.key))
 say('count',unique.size+' / 9 records opened')
 say('filled',state.answers.filter(Boolean).length+' / 6 answered')
}
function openRecord(x,index){
 if(!state||elapsed()>=mins){finish(true);return}
 state.opens.push({key:x.key,ms:Math.min(mins,elapsed()),position:index+1})
 for(let b of $('records').querySelectorAll('button'))pressed(b.id,b.id==='source'+index)
 show('original','<small>'+safe(x.at)+' · '+safe(x.role)+'</small><h3>'+safe(x.id)+'</h3><p>'+safe(x.text)+'</p>')
 status();store()
}
function start(resume=false){
 if(!resume)state={start:Date.now(),answers:Array(6).fill(''),changes:0,opens:[],hidden:0}
 const t=pick(),method=(slot+route)%3
 toggles('run');say('routeLabel','Route '+String.fromCharCode(65+route)+'  /  round '+(slot+1)+' of 3')
 say('trialTitle',t.project+' · Order '+t.no)
 say('caseMeta','The buyer decided on '+t.day+'. Review the same purchase at three evidence cutoffs. Keep approves the original choice. Hold requires a replacement. Verify blocks release pending a signed record.')
 say('method',t.method);$('records').className=['trace','timeline','chat'][method]
 show('original','<p>Select a record to inspect its contents. The five relevant sources establish the order, rule, earlier approval and two later records.</p>')
 show('records',t.order.map((j,k)=>{
 const x=t.docs[j]
 return '<button id=source'+k+'><strong>'+safe(method===0?x.group:method===1?x.at:x.role)+'</strong><span>'+safe(x.id)+'</span><em>'+safe(method===1?x.role:x.at)+'</em></button>'
 }).join(''))
 t.order.forEach((j,k)=>on('source'+k,()=>openRecord(t.docs[j],k)))
 show('tasks',t.questions.map(([title,opts],i)=>{
 const shift=(slot+i+route)%opts.length
 return '<label>'+safe(title)+'<select id=q'+i+'><option value="">Choose…</option>'+opts.slice(shift).concat(opts.slice(0,shift)).map(x=>'<option>'+safe(x)+'</option>').join('')+'</select></label>'
 }).join(''))
 state.answers.forEach((x,i)=>{
 const sel=$('q'+i);sel.value=x
 sel.onchange=()=>{if(elapsed()>=mins){finish(true);return}state.answers[i]=sel.value;state.changes++;status();store()}
 })
 status();store();window.scrollTo(0,0)
 clearInterval(clock);clock=setInterval(tick,250);tick()
}
function tick(){
 if(!state)return
 const n=Math.ceil((mins-elapsed())/1000)
 if(n<=0){finish(true);return}
 say('watch',String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0'))
 $('watch').classList.toggle('low',n<=20)
}
function finish(timeout=false){
 if(!state)return
 clearInterval(clock)
 const t=pick(),used=elapsed(),late=timeout||used>=mins
 const result=state.answers.map((a,i)=>a===t.questions[i][2])
 const evidence=['scope','order','first','missing','last'].map(k=>({key:k,openedMs:state.opens.find(x=>x.key===k)?.ms??null}))
 results.push({round:slot+1,method:t.method,project:t.project,no:t.no,trace:t.trace,durationMs:late?mins:used,selected:state.answers.slice(),timedOut:late,
   correct:result.filter(Boolean).length,answered:state.answers.filter(Boolean).length,perQuestion:result,allSources:evidence.every(x=>x.openedMs!==null),firstOpens:evidence,
   interactions:state.changes+state.opens.length,opens:state.opens,backgroundEvents:state.hidden,passed:!late&&result.every(Boolean)&&evidence.every(x=>x.openedMs!==null)})
 state=null;slot++;store();summary()
}
function summary(){
 toggles('outcome');let done=slot===3
 say('stopTitle','Route '+String.fromCharCode(65+route)+' · '+slot+' / 3 rounds')
 say('roundTitle',done?'Review complete':results.at(-1).timedOut?'Time is up.':'Round saved.')
 say('detail',done?'Each row includes unanswered items and timeouts. A pass requires all six correct answers, all five supporting sources and a finish before 120 seconds.':'Answers remain hidden until all three rounds are complete. The next order uses different dates and approval codes.')
 if(done){
 show('summary','<h2>Review record</h2><table><thead><tr><th>Mode</th><th>Correct</th><th>Sources</th><th>Time</th><th>Actions</th><th>Result</th></tr></thead><tbody>'+results.map(x=>'<tr><td>'+safe(x.method)+'</td><td>'+x.correct+' / 6</td><td>'+x.firstOpens.filter(z=>z.openedMs!==null).length+' / 5</td><td>'+(x.durationMs/1000).toFixed(1)+' s</td><td>'+x.interactions+'</td><td>'+(x.timedOut?'Timeout':x.passed?'Pass':'Incomplete')+'</td></tr>').join('')+'</tbody></table><small>Actions count record opens and answer changes. Background tab changes do not stop the timer.</small>'+results.map(x=>'<details><summary>'+safe(x.project)+' · first source opens</summary><p>'+x.firstOpens.map(z=>z.key+' '+(z.openedMs===null?'unopened':(z.openedMs/1000).toFixed(1)+' s')).join(' / ')+'</p></details>').join(''))
 }else show('summary','<p>Rest between rounds if needed. The timer is stopped.</p>')
 $('next').hidden=done;$('fresh').hidden=!done;$('save').hidden=!done;window.scrollTo(0,0)
}
on('start',()=>{route=+$('route').value;slot=0;results=[];start()})
on('done',()=>finish(false));on('next',()=>start())
on('fresh',()=>{results=[];slot=0;state=null;store();$('restore').hidden=true;toggles('begin')})
on('save',()=>{
 const payload={type:'private-reader-v5',route:'ABC'[route],source:'unverified local exercise',results}
 const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}))
 const a=document.createElement('a');a.href=url;a.download='reading-route-'+payload.route+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
})
document.addEventListener('visibilitychange',()=>{if(state&&document.hidden){state.hidden++;store()}})
$('tasks').onsubmit=e=>{e.preventDefault()}
try{
 const v=JSON.parse(sessionStorage.getItem(key))
 if(v&&Number.isInteger(v.route)&&v.route>=0&&v.route<3&&Number.isInteger(v.slot)&&v.slot===v.results.length&&v.slot<=3&&(v.slot>0||v.state)){
 $('restore').hidden=false
 on('restore',()=>{route=v.route;slot=v.slot;state=v.state;results=v.results;if(state)start(true);else summary()})
 }
}catch(e){}

