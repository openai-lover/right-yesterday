'use strict'
const FirstRead=(()=>{
 const limit=120000
 const bounded=n=>Math.min(limit,Math.max(0,Math.floor(n)))
 const agree=(a,b)=>a.length===2&&b.length===2&&a[0]===b[0]&&a[1]===b[1]&&a[0]!==a[1]
 const chooseMode=(claimed,seen,storage)=>claimed&&!seen&&storage?'first self-report':'practice'
 const done=s=>s.elapsed>=limit||s.ended
 function begin(archive,letter,mode,start,steady){
   const record=archive.files.find(x=>x.letter===letter)
   if(!record||!['first self-report','practice'].includes(mode))throw Error('Choose a file and reading mode.')
   return {record,archive:archive.sha256,mode,start,steady,elapsed:0,opened:{},notes:{},context:{'PO-09':0,'R2':0},selection:[null,null],explanation:'',views:0,ended:null}
 }
 function tick(s,now,steady){
   if(s.ended)return false
   s.elapsed=Math.max(s.elapsed,Math.floor(now-s.start),Math.floor(steady-s.steady))
   if(s.elapsed>=limit)s.ended='expired'
   return !done(s)
 }
 function mark(s,key,id){
   if(done(s))return false
   const known=key==='opened'?s.record.pages.map(d=>d.source):key==='notes'?['2','3','4']:key==='context'?['PO-09','R2']:[]
   if(!known.includes(id))return false
   if(!Object.hasOwn(s[key],id))s[key][id]=s.elapsed
   return true
 }
 function pick(s,index,id){
   if(done(s)||![0,1].includes(index)||!Object.hasOwn(s.opened,id))return false
   if(s.selection[1-index]===id)return false
   s.selection[index]=s.selection[index]===id?null:id
   return true
 }
 function write(s,value){
   if(done(s)||typeof value!=='string'||value.length>520||/[\uD800-\uDFFF]/u.test(value))return false
   s.explanation=value
   return true
 }
 const ready=s=>s.selection.every(x=>x!==null)&&!!s.explanation.trim()
 function finish(s){
   if(done(s)||!ready(s))return false
   s.ended='finished'
   return true
 }
 function report(s){
   if(!s.ended)throw Error('Reading still in progress.')
   const r=s.record
   return {version:2,file:r.letter,archive:s.archive,receipt:r.receipt,sourceKey:r.sourceKey,message:r.days[2].message,
     mode:s.mode,origin:'offline reader',ended:s.ended,elapsedMs:s.elapsed,usedMs:bounded(s.elapsed),opened:{...s.opened},notes:{...s.notes},
     selection:[...s.selection],context:{...s.context},explanation:s.explanation,views:s.views,status:r.days[2].state,humanRating:null}
 }
 function lookup(u,full){
   const f=full?.files?.find(r=>r.letter===u.file)
   if(!f||full.version!==u.version||full.sha256!==u.archive||f.receipt!==u.receipt||
       f.sourceKey!==u.sourceKey||f.days[2].turn.id!==u.message||f.days[2].row.computed!==u.status)throw Error('Review copy belongs to another record.')
   return f
 }
 function explain(r,answers){
   const rows=r.replay
   if(Object.keys(answers).length!==rows.length||!rows.every(x=>['Keep','Hold','Verify'].includes(answers[x.removed])))throw Error('Choose one response for each document.')
   return rows.map(x=>({...x,pick:answers[x.removed],matches:x.status===answers[x.removed]}))
 }
 return {begin,chooseMode,tick,mark,pick,write,ready,finish,report,limit,agree,bounded,lookup,explain}
})()
if(typeof module!=='undefined')module.exports=FirstRead
