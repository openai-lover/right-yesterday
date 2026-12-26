'use strict';
const video = document.querySelector('video');
const cues = [...document.querySelectorAll('.cue')];
const chapters = [...document.querySelectorAll('.chapter')];
if (window.VTTCue) {
  const track = video.addTextTrack('captions','English','en');
  track.mode = 'hidden';
  for(const c of cues) track.addCue(new VTTCue(+c.dataset.at,+c.dataset.end,c.querySelector('span').textContent));
  track.mode = 'disabled';
}
function mark() {
  for(const rows of [chapters,cues]) {
    const active = rows.filter(b=>Number(b.dataset.at)<=video.currentTime).at(-1);
    for (const b of rows) {
      if (b===active) b.setAttribute('aria-current','time');
      else b.removeAttribute('aria-current');
    }
  }
}
for (const b of [...chapters,...cues]) b.addEventListener('click',()=>{
  video.currentTime=+b.dataset.at;
  video.play().catch(()=>video.focus());
  const y=video.getBoundingClientRect();
  if(y.top < -4 || y.bottom>window.innerHeight)video.scrollIntoView({block:'center'});
  mark();
});
video.addEventListener('timeupdate',mark);mark();
