'use strict'
/* Exhaustive machine controls. No reader, no saved reports and no browser. */
const fs=require('fs'),assert=require('node:assert/strict'),path=require('path')
const read=(name,prefix)=>{const raw=fs.readFileSync(path.join(__dirname,name),'utf8').trim()
  assert(raw.startsWith(prefix)&&raw.endsWith(';'));return JSON.parse(raw.slice(prefix.length,-1))}
const h=read('reader-records.js','const READER_ARCHIVE='),a=read('reader-after.js','window.READER_AFTER=')
const t=require('./reader-core.js')
for(const claim of [false,true])for(const seen of [false,true])for(const usable of [false,true])assert.equal(t.chooseMode(claim,seen,usable),claim&&!seen&&usable?'first self-report':'practice')
let pairs=0,bundles=0,replays=0,solutions=0,matches=0,crossfile=0
const fixed={A:['I2-09-D3-0900','I2-09-D3-1000'],B:['D1-09-D1-0900','I2-09-D3-0900'],C:['I2-09-D3-0900','I2-09-D4-0900']}
const outcomes={A:{'D1-09-D1-0900':'Verify','I2-09-D3-0900':'Keep','I2-09-D3-1000':'Hold'},B:{'D1-09-D1-0900':'Verify','I2-09-D3-0900':'Keep'},C:{'D1-09-D1-0900':'Hold','I2-09-D3-0900':'Hold','I2-09-D4-0900':'Verify'}}
const vals=['Keep','Verify','Hold']
for(const f of h.files){
 const name=f.letter, ids=f.pages.map(p=>p.source)
 assert(!('expected' in f)&&!('replay' in f)&&!('guide' in f))
 const start=()=>t.begin(h,name,'practice',10000,100)
 let s=start()
 assert.equal(t.mark(s,'notes','8'),false)
 assert(!t.pick(s,0,ids[0]))
 assert(!t.mark(s,'opened','foreign'))
 assert(!t.write(s,'x'.repeat(521))&&!t.write(s,'🧪'.repeat(261))&&t.write(s,'🧪'.repeat(260)))
 assert(!t.write(s,'\ud900'))
 assert(!t.finish(s));assert.throws(()=>t.report(s))
 assert(t.tick(s,12000,2000)&&t.tick(s,8000,100)&&s.elapsed===2000)
 assert(!t.tick(s,130000,1500));assert.equal(t.report(s).ended,'expired')
 s=start()
 assert(!t.tick(s,0,121100));assert.equal(t.report(s).usedMs,120000)
 const helper=t.lookup(t.report(s),a)
 assert.deepEqual(helper.expected,fixed[name])
 assert(!t.agree(ids.slice(-2),helper.expected))
 for(const g of h.files.filter(x=>x.letter!==name)){
   for(const field of ['letter','sourceKey','receipt','message']){
    const u=t.report(s);u[field==='letter'?'file':field]=field==='message'?g.days[2].message:g[field]
    assert.throws(()=>t.lookup(u,a));crossfile++
   }
 }
 for(const x of ids)for(const y of ids)if(x!==y){
    const q=start()
    assert(t.mark(q,'opened',x)&&t.pick(q,0,x)&&!t.pick(q,1,x))
    assert(t.pick(q,0,x)&&q.selection[0]===null&&t.pick(q,0,x))
    assert(t.mark(q,'opened',y)&&t.pick(q,1,y)&&!t.pick(q,2,y))
    assert(t.write(q,' \n\ufeff')&&!t.ready(q))
    assert(t.write(q,'[automated control]')&&t.ready(q))
    assert(t.tick(q,129999,120099)&&t.finish(q))
    const u=t.report(q)
    assert.deepEqual(u.context,{'PO-09':0,R2:0})
    assert.equal(u.usedMs,119999)
    assert.equal(u.humanRating,null)
    assert.equal(u.mode,'practice')
    const yes=t.agree(u.selection,helper.expected)
    assert.equal(yes,x===fixed[name][0]&&y===fixed[name][1])
    if(yes)matches++
    assert(!t.write(q,'late')&&!t.pick(q,0,y)&&!t.mark(q,'notes','4')&&!t.tick(q,150000,130000))
    assert.deepEqual(t.report(q),u)
    pairs++
 }
 assert.throws(()=>t.explain(helper,{}))
 for(let k=0;k<3**helper.replay.length;k++){
   const picks=Object.fromEntries(helper.replay.map((r,j)=>[r.removed,vals[Math.floor(k/3**j)%3]]))
   const rows=t.explain(helper,picks)
   for(const row of rows)assert.equal(row.matches,picks[row.removed]===outcomes[name][row.removed])
   if(rows.every(x=>x.matches))solutions++
   replays++
 }
 bundles++
}
assert.equal(matches,3);assert.equal(solutions,3);assert.equal(pairs,52);assert.equal(replays,63);assert.equal(crossfile,24)
console.log('PASS 8 mode checks and boundary clocks at 119999 ms, 120000 ms, a delayed wakeup and a backward wall clock.')
console.log('PASS 52 ordered source combinations across three files. Three file-specific keys. No file accepts the last two positions. Rejected 24 mixed-file bindings.')
console.log('PASS 63 untimed answer patterns. Three keys. Timed selections and note remain locked. No participants, scores or model calls.')
