'use strict'
// Restrict every view to the selected recorded history and review date.
const ReviewModel=(()=>{
 function insist(ok,msg){if(!ok)throw new Error(msg)}
 function one(array,match){const xs=array.filter(match);insist(xs.length===1,'The selected record is missing or repeated.');return xs[0]}
 function inspect(data,history,po,day){
  insist(Number.isInteger(history)&&history>=0&&history<18&&typeof po==='string'&&/^(0[1-9]|1[0-7])$/.test(po)&&[2,3,4].includes(day),'Unknown selection.')
  const run=data.runs[history], src=run.source
  insist(run.case===history&&run.ack.value.source===run.sourceKey&&run.ack.value.report===run.checkpoint,'Source or receipt is inconsistent.')
  const order=one(src.orders,x=>x.id===po)
  const at=d=>{
    const row=one(run.rows,x=>x.cutoff===d&&x.po===po)
    const message=one(run.messages,x=>x.id===row.message)
    const v=message.value
    insist(v.on===2&&v.order===po&&v.known<=d&&v.id===row.decision&&row.matches===true&&row.computed===v.status&&row.recorded===v.status,'The application and SQL records disagree.')
    insist(v.evidence[0]==='PO-'+po&&v.evidence[1]==='R2','Wrong order or drawing.')
    const relevant=src.docs.filter(x=>x.order===po&&x.received<=d)
    for(const id of v.evidence.slice(2)){
      const document=one(relevant,x=>x.source===id)
      insist(document.received<=v.known&&document.effective<=v.on,'Evidence was not available at the decision.')
    }
    const inbox=relevant.map(doc=>({doc,role:v.evidence.includes(doc.source)?'Cited':doc.effective>v.on?'Starts after purchase':v.evidence.length>2?'Earlier effective date':'Order and R2 sufficient'}))
    const prior=v.prior?one(run.messages,x=>x.value.id===v.prior):null
    insist(!prior||(prior.value.order===po&&prior.value.known<v.known),'Prior decision does not belong to this history.')
    return {day:d,row,message,v,inbox,prior:prior?.id||null,previousRun:run.original?.[run.rows.indexOf(row)]||null}
  }
  const series=Array.from({length:day-1},(_,i)=>at(i+2))
  const current=series[series.length-1],baseline=series[0]
  return {history,po,day,order,series,current,baseline,rule:src.rule,name:src.case,changed:current.v.status!==baseline.v.status}
 }
 function trail(data,t){
  const r=data.runs[t.history],c=t.current
  insist(r.case===t.history&&r.sourceKey===r.ack.value.source,'Unmatched source receipt.')
  const actions=r.calls.map(([role,tool,us,stage,id],idx)=>({number:idx+1,role,tool,us,stage,id}))
  const direct=one(actions,x=>x.id===c.message.id)
  insist(direct.role==='reviewer'&&direct.stage===c.row.decision&&direct.tool==='conversation_add_message','Missing recorded decision call.')
  const review=one(actions,x=>x.id===r.ack.id)
  insist(review.role==='quality'&&review.number>direct.number,'Wrong quality acknowledgment.')
  const link=stage=>one(actions,x=>x.stage===stage)
  const path=[link('Save order documents'),link('Retrieve order documents'),direct,link('Save SQL comparison'),link('Retrieve comparison'),link('Reopen source'),review,link('Read back acknowledgment')]
  insist(path.every((x,i)=>x.us>=0&&(!i||x.number>path[i-1].number)),'Invalid application call order.')
  return {line:t.history+2,sourceKey:r.sourceKey,checkpoint:r.checkpoint,ack:r.ack.id,path,totalCalls:actions.length}
 }
 function audit(data,t){
    const r=trail(data,t)
    return {version:1,origin:'Meko Local replay and companion PostgreSQL',selection:{history:t.history,po:t.po,day:t.day},
      generatedFrom:'policy-runs.ndjson',sourceLine:r.line,archiveSHA256:data.hashes['policy-runs.ndjson'],
      purchase:t.order,rule:t.rule,decision:t.current.message,sql:t.current.row,received:t.current.inbox,
      previousMessage:t.current.prior,dayTwoStatus:t.baseline.v.status,changedFromDayTwo:t.changed,
      path:r,limits:'Client timestamps are measured. The association of a stage with a call follows the client sequence. No live request or dispatch.'}
 }
 return {inspect,insist,one,trail,audit}
})()
if(typeof module!=='undefined')module.exports=ReviewModel
