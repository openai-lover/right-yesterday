'use strict'
;(()=>{
 const $=id=>document.getElementById(id),archive=READER_ARCHIVE, timing=FirstRead
 const esc=t=>String(t).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;")
 const pretty=x=>esc(JSON.stringify(x,null,2))
 const key='right-yesterday.first-review.start.v1'
 let seen=false,storage=true,active=null,interval=null,u=null
 function show(page){
   for(const id of ['intro','reading','result'])$(id).hidden=id!==page
   $('notice').textContent=''
   window.scrollTo(0,0)
 }
 try{seen=sessionStorage.getItem(key)==='1';sessionStorage.setItem(key,seen?'1':'0')}
 catch{storage=false}
 function intro(){
   active=null
   $('first').checked=false
   $('firstLabel').hidden=seen||!storage
   const assigned=location.hash.slice(1).toUpperCase()
   for(const b of $('openers').querySelectorAll('button'))b.classList.toggle('assigned',!seen&&assigned===b.dataset.file)
   $('where').textContent='Reading room / 09'
   if(seen||!storage){
     $('hint').textContent='Every subsequent file in this tab is practice.'
     if(!storage)$('hint').textContent='Tab storage unavailable. This reading counts as practice.'
     $('privacy').textContent='All files use the same order. Your next reading is practice.'
   }
   show('intro')
 }
 const titles={Hold:'Hold for a substitute',Keep:'Keep the order',Verify:'Verify before release'}
 const pageLabel=d=>esc('PO '+d.order+' · '+d.doc+' · '+(d.attached?'signed copy':'cover only'))
 function dates(d){return esc('Received day '+d.received+' at '+d.time+' UTC · Applies from day '+d.effective)}
 function note(d){return '<details class="turn" data-note="'+d.cut+'"><summary><small>Day '+d.cut+'</small><strong>'+esc(d.state)+'</strong><span>Why? +</span></summary><p>'+esc(d.reason)+'</p><p>'+esc(d.rejected)+'</p></details>'}
 function paper(d){
   return '<details class="sheet" data-source="'+esc(d.source)+'"><summary><div class="cardtop"><strong>'+pageLabel(d)+'</strong><span class="chip">Read +</span></div><div class="dates">'+dates(d)+'</div></summary><div class="paper-body"><p>'+esc(d.content)+'</p><small>'+esc(d.source)+'</small><div class="assign">'+active.record.prompts.map((p,i)=>'<button type="button" data-select="'+esc(d.source)+'" data-role="'+i+'" aria-pressed="false">'+(i+1)+' · '+esc(p)+'</button>').join('')+'</div></div></details>'
 }
 function time(){
   if(!active||active.ended)return false
   if(!timing.tick(active,Date.now(),performance.now())){end();return false}
   const left=Math.ceil((timing.limit-active.elapsed)/1000)
   $('clock').textContent=Math.floor(left/60)+':'+String(left%60).padStart(2,'0')
   return true
 }
 function sync(){
   const s=active
   $('finish').disabled=!timing.ready(s)
   $('count').textContent=s.explanation.length+' / 520'
   $('feedback').textContent=timing.ready(s)?'This locks your note and stops the clock.':'Assign both roles to different pages and write a note.'
   $('picked').textContent=s.selection.filter(Boolean).length+' of 2 assigned'
   $('roles').innerHTML=s.record.prompts.map((p,i)=>'<div class="role-row">'+(i+1)+' · '+esc(p)+'<span>'+esc(s.selection[i]||'Choose a page')+'</span></div>').join('')
   for(const n of $('papers').querySelectorAll('[data-select]')){
     const i=Number(n.dataset.role),id=n.dataset.select,picked=s.selection[i]===id
     n.setAttribute('aria-pressed',String(picked))
     n.disabled=s.selection[1-i]===id
     const detail=n.closest('details'),role=s.selection.indexOf(id)
     detail.classList.toggle('picked',role!==-1)
     detail.querySelector('.chip').textContent=role===-1?(detail.open?'Close −':'Read +'):'Role '+(role+1)+' ✓'
   }
 }
 function begin(letter){
   if(active)return
   try{if(storage){seen=seen||sessionStorage.getItem(key)==='1';sessionStorage.setItem(key,'1')}}
   catch{storage=false}
   const mode=timing.chooseMode($('first').checked,seen,storage)
   seen=true
   active=timing.begin(archive,letter,mode,Date.now(),performance.now())
   const r=active.record,q=r.order
   $('where').textContent='File '+letter+' / Order '+q.id
   $('readingMode').textContent='Day 4 · File '+letter+' / '+mode
   $('verdict').textContent=titles[r.days[2].state]
   $('question').textContent=r.question
   $('timeline').innerHTML=r.days.map(note).join('')
   $('papers').innerHTML=r.pages.map(paper).join('')
   $('facts').innerHTML='<details data-context="PO-09" open><summary>PO-09 · What the buyer ordered</summary><p>'+esc(q.quantity+' '+q.finish.toLowerCase()+' handles for '+q.block+' '+q.wing+'.')+'</p></details><details data-context="R2" open><summary>R2 · Drawing rule</summary><p>'+esc(r.rule)+'</p></details>'
   $('note').value=''
   $('lab').hidden=true;$('lab').replaceChildren()
   for(const a of document.querySelectorAll('#reading details')){
     const event=a.dataset.source?['opened',a.dataset.source]:a.dataset.note?['notes',a.dataset.note]:['context',a.dataset.context]
     a.ontoggle=()=>{if(!a.isConnected||!active||active.ended||!time())return
       if(a.open)timing.mark(active,...event)
       if(event[0]==='notes')a.querySelector('span').textContent=a.open?'Close −':'Why? +'
       sync()
     }
   }
   for(const n of $('papers').querySelectorAll('[data-select]')){
     n.onclick=()=>{if(!time())return
       if(n.closest('details').open)timing.mark(active,'opened',n.dataset.select)
       timing.pick(active,Number(n.dataset.role),n.dataset.select);sync()
     }
   }
   show('reading');sync();time()
   $('verdict').focus({preventScroll:true})
   interval=setInterval(time,180)
 }
 function practice(r){
   const lab=$('lab')
   lab.hidden=false
   lab.innerHTML='<div class="label">Optional practice · No timer</div><h2 id="labTitle" tabindex="-1">What if one page never arrived?</h2><p>Remove only the page on each card. Start again from the full file for the next card. Keep the purchase on Day 2 and review it at the end of Day 4.</p><p class="muted">Keep the latest approval in force on the purchase date. Conflicts, missing proof or no applicable approval require verification. An attached copy can confirm the same cover. R2 applies to installation only.</p><button id="goLab">Try file '+r.letter+' without one page</button><div id="exercise"></div>'
   $('goLab').onclick=()=>buildQuiz(r)
 }
 function buildQuiz(r){
   $('goLab').hidden=true
   const pages=r.pages.filter(d=>d.order==='09')
   $('exercise').innerHTML='<div class="lab-grid">'+pages.map((d,i)=>'<section class="lab-card"><span class="chip">Remove only this page</span><h3>'+pageLabel(d)+'</h3><p>'+dates(d)+'</p><p>'+esc(d.content)+'</p><label>Without it, what happens?<select id="guess'+i+'" data-id="'+esc(d.source)+'"><option value="">Choose a decision</option><option value="Keep">Keep silver</option><option value="Verify">Verify first</option><option value="Hold">Hold for bronze</option></select></label><div id="why'+i+'"></div></section>').join('')+'</div><button id="testLab" disabled>Compare with local replay</button><p class="small" id="labTip" aria-live="polite">Choose one decision for every card. These choices stay off the report.</p>'
   const fields=[...$('exercise').querySelectorAll('select')]
   for(const e of fields)e.onchange=()=>{$('testLab').disabled=!fields.every(s=>s.value)}
   $('testLab').onclick=()=>{
     const answers=Object.fromEntries(fields.map(s=>[s.dataset.id,s.value]))
     const results=timing.explain(r,answers)
     for(const [i,d] of pages.entries()){
       const x=results.find(x=>x.removed===d.source),linked=x.comparison
       const proof=linked?'<details class="echo"><summary>Matching saved input · line '+linked.line+'</summary><p>Removing this page leaves exactly the saved rule, orders and documents. Only the case title differs. The stored comparison confirms '+esc(linked.row.computed)+'.</p><p>Meko · '+esc(linked.turn.id)+'</p><a href="postgres.ndjson">Open the source archive</a><pre>'+pretty(linked)+'</pre></details>':'<p class="echo">Local calculation only. No exact input counterpart in the nine stored histories.</p>'
       fields[i].disabled=true
       fields[i].closest('section').classList.add(x.matches?'checked':'retry')
       $('why'+i).innerHTML='<div class="echo"><span class="tag">'+(x.matches?'Matches':'Reconsider')+' · Local replay</span><h3>'+esc(u.status)+' → '+esc(x.status)+'</h3><p>'+esc(x.why)+'</p><p>Current sources · '+esc(x.remaining.join(' · ')||'None applicable')+'</p>'+proof+'</div>'
     }
     $('testLab').textContent='Reset practice only'
     $('testLab').onclick=()=>buildQuiz(r)
     $('labTip').textContent='Each arrow compares the recorded decision with a local calculation. No new Meko call. Your original note stays locked.'
     $('labTitle').scrollIntoView({block:'start'});$('labTitle').focus({preventScroll:true})
   }
   $('labTitle').scrollIntoView({block:'start'});fields[0].focus({preventScroll:true})
 }
 function feedback(r){
   const match=timing.agree(u.selection,r.expected)
   const link=$('matching')
   link.href='room.html#history='+r.case+'&panel=0&order=09&day=4'
   link.hidden=false
   link.textContent='Follow file '+r.letter+' in the later experiment ↗'
   const proof=r.days.map(d=>'<details class="proof"><summary>Day '+d.row.cutoff+' · '+esc(d.row.computed)+' · '+esc(d.row.decision)+'</summary><h3>'+esc(d.turn.value.reason)+'</h3><p>'+esc(d.turn.value.rejected)+'</p><p>'+esc(d.turn.value.next)+'</p><p>File '+r.letter+' · Meko message <code>'+esc(d.turn.id)+'</code> · SQL check <b>'+esc(d.row.computed)+'</b></p><pre>'+pretty(d)+'</pre></details>').join('')
   const pair=r.prompts.map((p,i)=>'<li>'+esc(p)+'<br><code>'+esc(r.expected[i])+'</code></li>').join('')
   const headline=u.ended==='expired'?'Time expired. The selections are for review only.':(match?'Both document roles match.':'Recheck the roles below.')
   $('response').innerHTML='<h3>'+headline+'</h3><ul>'+pair+'</ul><p class="small">Matching sources does not grade the note. A person must judge the explanation.</p>'
   $('references').innerHTML='<details class="guide"><summary>Review the reasoning · File '+r.letter+'</summary><h3>'+esc(r.caption)+'</h3><ul>'+r.guide.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ul><p>End-of-day checks. An unchanged decision retains its original message. Identifiers belong to this history only.</p>'+proof+'<details class="proof"><summary>Documents and checkpoint · source line '+r.line+'</summary><a href="postgres.ndjson">Original file</a><pre>'+pretty({file:r.letter,case:r.case,rule:r.rule,order:r.order,inbox:r.pages,checkpoint:r.receipt,sourceKey:r.sourceKey,returnedToMeko:r.pgTrace,reviewBy:r.reviewBy,readBy:r.readBy})+'</pre></details></details>'
   practice(r)
 }
 function end(){
   clearInterval(interval)
   u=timing.report(active);$('matching').hidden=true
   const locked=u, rec=active.record
   const picks=rec.prompts.map((p,i)=>'<li>'+esc(p)+'<br><code>'+esc(u.selection[i]||'Not selected')+'</code></li>').join('')
   const heading=u.ended==='expired'?'Time elapsed. Your note is locked.':'Your handoff is locked.'
   $('report').innerHTML='<div class="label">File '+rec.letter+' · '+esc(u.mode)+' · '+(u.usedMs/1000).toFixed(3)+' seconds</div><h1 tabindex="-1" id="after">'+heading+'</h1><div class="twins"><section class="review"><div class="label">Your note · '+esc(u.status)+'</div><blockquote>'+esc(u.explanation||'No note recorded.')+'</blockquote><ul>'+picks+'</ul></section><section class="review" id="response">Opening the local review copy…</section></div><div id="references"></div>'
   show('result');$('after').focus({preventScroll:true})
   function failed(){if(u===locked)$('response').textContent='Cannot verify this review copy. Keep the original report. Reopen the complete unzipped folder for practice.'}
   function loaded(){if(u!==locked)return;try{feedback(timing.lookup(u,window.READER_AFTER))}catch(e){failed()}}
   if(window.READER_AFTER)loaded()
   else{
     const script=document.createElement('script')
     script.src='reader-after.js';script.onload=loaded;script.onerror=failed;document.head.appendChild(script)
   }
 }
 $('note').oninput=()=>{if(!time())return; if(!timing.write(active,$('note').value))$('note').value=active.explanation;sync()}
 $('untimed').onclick=()=>{
   seen=true
   try{sessionStorage.setItem(key,'1')}catch{storage=false}
   $('first').checked=false;$('firstLabel').hidden=true
 }
 $('finish').onclick=()=>{if(time()&&timing.finish(active))end()}
 for(const b of $('openers').querySelectorAll('button'))b.onclick=()=>begin(b.dataset.file)
 $('save').onclick=()=>{
   if(!u)return
   const url=URL.createObjectURL(new Blob([JSON.stringify(u,null,2)],{type:'application/json'}))
   const a=document.createElement('a');a.href=url;a.download='reading-'+u.file+'-'+(u.mode==='practice'?'practice':'self-report')+'.json'
   document.body.appendChild(a);a.click();a.remove()
   setTimeout(()=>URL.revokeObjectURL(url),1500)
 }
 $('again').onclick=()=>{
   if(!u)return
   $('report').replaceChildren();$('lab').replaceChildren();$('note').value='';u=null;intro()
   $('openers').querySelector('button').focus({preventScroll:true})
 }
 document.addEventListener('visibilitychange',()=>{if(time()&&document.hidden)active.views++})
 window.addEventListener('pageshow',()=>{time()})
 intro()
})()

