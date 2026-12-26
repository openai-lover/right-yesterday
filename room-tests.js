'use strict'
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path')
const {inspect}=require('./room-model.js')
const data=JSON.parse(fs.readFileSync(path.join(__dirname,'room-data.js'),'utf8').trim().slice('const ROOM_DATA='.length,-1))
const all=[],seen=new Set()
let hits=0,excluded=0,prevented=0
for(const h of data.runs)for(const row of h.rows){
 const t=inspect(data,h.case,row.po,row.cutoff);all.push(t)
 assert.equal(t.current.row.message,row.message)
 assert.equal(t.series.length,row.cutoff-1)
 assert(t.series.every(s=>s.inbox.every(x=>x.doc.received<=s.day&&x.doc.order===row.po)))
 for(const {doc,role} of t.current.inbox){
  if(role==='Cited'){assert(doc.effective<=2);hits++}else excluded++
 }
 assert.equal(!!t.current.previousRun,h.case<9)
 seen.add(t.current.message.id)
}
const {trail}=require('./room-model.js')
for(const t of all){
 const a=trail(data,t)
 assert.equal(a.path.length,8);assert.equal(a.path[2].id,t.current.message.id)
 assert.equal(a.path[6].id,data.runs[t.history].ack.id)
 assert.deepEqual([...new Set(a.path.map(x=>x.role))],['buyer','reviewer','quality'])
}
console.log('PASS 918 trace paths. Each identifies eight stages, three roles, the right decision and its quality acknowledgment.')
const exported=all.map(t=>require('./room-model.js').audit(data,t))
for(const r of exported){
 assert.equal(r.sql.message,r.decision.id);assert.equal(r.sourceLine,r.selection.history+2)
 assert.equal(r.path.path[2].id,r.decision.id)
 assert(r.received.every(x=>x.doc.received<=r.selection.day))
}
console.log('PASS 918 audit exports have the correct source line, current message, evidence cutoff and SQL row.')
assert.equal(seen.size,322)
assert.equal(all.length,918)
assert.equal(all.filter(t=>t.history<9&&t.changed).length,14)
assert.deepEqual(inspect(data,7,'09',4).series.map(x=>x.v.status),['Keep','Verify','Hold'])
for(const invalid of [[18,'09',2],[7,'9',4],[7,'09',5],[7,'09','4'],['7','09',4]]){
 assert.throws(()=>inspect(data,...invalid));prevented++
}
for(const edit of [
 x=>x.sourceKey='changed',x=>x.ack.value.report='changed',x=>x.rows[8].computed='Verify',x=>x.rows[8].recorded='Hold',
 x=>x.rows[8].message=data.runs[8].rows[8].message,x=>x.messages[8].value.evidence.push('I2-09-D4-0900'),
 x=>x.rows.push(x.rows[8]),x=>x.messages.push(x.messages[8]),x=>x.messages.at(-1).value.prior='D2-PO08'
]){
 const runs=data.runs.slice();runs[7]=structuredClone(runs[7]);edit(runs[7])
 assert.throws(()=>inspect({runs},7,'09',4));prevented++
}
console.log('PASS',all.length,'views across',seen.size,'message IDs,',hits,'dated citations and',excluded,'other received approvals. Rejected',prevented,'invalid selections or mixed references.')
