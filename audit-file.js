'use strict'
// Offline consistency check for the JSON downloaded from room.html.
// Compare parsed fields to the index and bind that index to the archived bytes.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {createHash}=require('node:crypto')
const {inspect,audit}=require('./room-model.js')
const read=name=>fs.readFileSync(path.join(__dirname,name))
const source=read('room-data.js').toString('utf8').trim()
const data=JSON.parse(source.slice('const ROOM_DATA='.length,-1))
for(const name of ['policy-runs.ndjson','postgres.ndjson','policy-grid.csv','policy-sequence.csv']){
 assert.equal(createHash('sha256').update(read(name)).digest('hex'),data.hashes[name],name+' differs from the indexed bytes')
}
function verify(doc){
 const s=doc.selection
 const view=inspect(data,s.history,s.po,s.day)
 const ref=audit(data,view)
 assert.deepStrictEqual(doc,ref)
 return ref
}
function checkSamples(){
 let checks=0,rejected=0
 for(const h of data.runs)for(const row of h.rows){
   const sample=audit(data,inspect(data,h.case,row.po,row.cutoff))
   const stored=JSON.stringify(sample)
   verify(JSON.parse(stored)); checks++
   for(const change of [x=>x.sql.message='',x=>x.path.path.pop(),x=>x.decision.value.reason='unknown',
      x=>x.selection.day=5,x=>x.archiveSHA256='',x=>x.received.push({}),x=>x.previousMessage='changed']){
     const copy=JSON.parse(stored)
     change(copy)
     assert.throws(()=>verify(copy)); rejected++
   }
 }
 assert.equal(checks,918)
 console.log('PASS',checks,'complete JSON records matched.',rejected,'altered records rejected.')
}
if(process.argv.length===2)checkSamples()
else{
 try{
   const arg=process.argv[2]
   if(process.argv.length!==3||!arg.toLowerCase().endsWith('.json'))throw Error()
   const st=fs.statSync(arg)
   if(!st.isFile()||st.size>65536)throw Error()
   const doc=verify(JSON.parse(fs.readFileSync(arg,'utf8')))
   console.log('MATCH | PO-'+doc.selection.po+' | Day '+doc.selection.day+' | policy-runs.ndjson line '+doc.sourceLine+' | '+doc.decision.id)
   console.log('Field comparison with this archive only. It cannot establish authorship or an actual review.')
 }catch{
   console.error('No match. Supply one exported JSON record up to 64 KiB from this revision.')
   process.exitCode=1
 }
}
