'use strict';
(()=>{
 const by=id=>document.getElementById(id), image=by('screen'),audio=by('audio'),NS='http://www.w3.org/2000/svg';
 const {poses,chapters,fps,sha,distance}=FOOTSTEPS,last=poses.length-1,buttons=[];
 const pad=x=>String(x).padStart(2,'0'),stamp=f=>pad(Math.floor(f/fps/60))+'′'+pad(Math.floor(f/fps)%60)+'″';
 function show(msg=''){by('alert').hidden=!msg;by('alert').textContent=msg}
 if(sha!==BLOOMSBURY.sha){show('影片与地图的模型版本不同。');return}
 by('total').textContent=distance.toFixed(1);
 function draw(parent,tag,params){
  const el=document.createElementNS(NS,tag);Object.entries(params).forEach(([k,v])=>el.setAttribute(k,v));by(parent).append(el);
 }
 BLOOMSBURY.buildings.forEach(points=>draw('walls','polygon',{points}));
 const line=poses.map(([x,y],i)=>(i?'L':'M')+(x/1000)+' '+(y/1000)).join('');
 for(const id of ['way','done'])by(id).setAttribute('d',line);
 let active=-1,old=-1,dry=false,external=false,internalMute=false,scheduled=false;
 chapters.forEach(([f,eng,name],i)=>{
  const [x,y]=poses[f];draw('marks','circle',{cx:x/1000,cy:y/1000,r:1.58});
  const el=document.createElement('button'),shot=document.createElement('img'),label=document.createElement('span'),time=document.createElement('small');
  el.type='button';el.onclick=()=>go(f);el.title=eng;shot.src='Steps/'+i+'.jpg';shot.alt='';
  label.textContent=name;time.textContent=stamp(f);label.append(time);el.append(shot,label);by('chapters').append(el);buttons.push(el);
 });
 function drawFrame(f){
  f=Math.min(last,Math.max(0,f));if(f===old)return;old=f;
  let newIndex=0;while(newIndex+1<chapters.length&&chapters[newIndex+1][0]<=f)newIndex++;
  if(newIndex!==active){
   active=newIndex;const [,en,zh,key]=chapters[active];
   by('place').textContent=en;by('angle').textContent=zh+' · 对照 ↗';by('angle').href='../fronts/South.html#cam-'+key;
   by('index').textContent=pad(active+1)+' / '+chapters.length;
   by('prev').disabled=!active;by('next').disabled=active===chapters.length-1;
   buttons.forEach((e,i)=>e.setAttribute('aria-current',i===active?'true':'false'));
  }
  const [x,y,ang,d]=poses[f];
  by('eye').setAttribute('transform','translate('+x/1000+' '+y/1000+') rotate('+ang/10+')');
  by('distance').textContent=(d/1000).toFixed(1);by('clock').textContent=stamp(f);
  by('done').setAttribute('stroke-dasharray',(d/poses[last][3])+' 1');
 }
 function refresh(t=image.currentTime){drawFrame(Math.floor(t*fps+0.0005))}
 function silent(){
  audio.pause();if(external){image.muted=internalMute;external=false}
 }
 function fail(){
  select(false);show('这个浏览器没能切换音轨。下载 4K 影片，在播放器里选择第二条音轨即可。');
 }
 function onDry(){
  if(!external||image.paused||image.ended||image.seeking)return;
  audio.playbackRate=image.playbackRate;audio.volume=image.volume;audio.currentTime=image.currentTime;
  audio.play().catch(e=>{if(external&&e.name!=='AbortError')fail()});
 }
 function select(target){
  show();silent();dry=target;
  const tracks=image.audioTracks;
  if(tracks&&tracks.length>=2){
   for(let i=0;i<tracks.length;i++)tracks[i].enabled=i===(target?1:0);
  }else if(target){
   external=true;internalMute=image.muted;image.muted=true;
   // On a single-track browser, the music file stays muted. The native
   // player volume follows the dry channel, which can be restored at once.
   audio.currentTime=image.currentTime;audio.volume=image.volume;
   if(!image.paused)onDry();
  }
  by('room').setAttribute('aria-pressed',String(target));by('score').setAttribute('aria-pressed',String(!target));
 }
 by('score').onclick=()=>select(false);by('room').onclick=()=>select(true);
 function go(f){
  f=Math.min(last,Math.max(0,f));const t=(f+.1)/fps;
  if(image.readyState===0){image.addEventListener('loadedmetadata',()=>go(f),{once:true});return}
  image.currentTime=t;drawFrame(f);
 }
 by('prev').onclick=()=>go(chapters[Math.max(0,active-1)][0]);
 by('next').onclick=()=>go(chapters[Math.min(chapters.length-1,active+1)][0]);
 by('plan').onclick=e=>{
  const p=by('plan').createSVGPoint();p.x=e.clientX;p.y=e.clientY;
  const {x,y}=p.matrixTransform(by('plan').getScreenCTM().inverse());
  let best=Infinity,f=0;
  for(let k=0;k<poses.length;k++){
   const d=(poses[k][0]/1000-x)**2+(poses[k][1]/1000-y)**2;
   if(d<best){best=d;f=k}
  }
  go(f);
 };
 document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.shiftKey||e.altKey||e.metaKey||['BUTTON','A','VIDEO','INPUT'].includes(e.target.tagName))return;
  if(e.code==='Space'){e.preventDefault();image.paused?image.play().catch(()=>{}):image.pause()}
  else if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();go(old+(e.key==='ArrowLeft'?-1:1)*fps*5)}
  else if(e.code==='KeyM')select(!dry);
 });
 image.addEventListener('volumechange',()=>{
  if(external){audio.volume=image.volume;if(!image.muted){internalMute=false;select(false)}}
 });
 image.addEventListener('ratechange',()=>{audio.playbackRate=image.playbackRate});
 for(const evt of ['waiting','pause','seeking','ended'])image.addEventListener(evt,()=>{audio.pause();refresh()});
 for(const evt of ['playing','seeked'])image.addEventListener(evt,()=>{
  if(external&&audio.paused)onDry();refresh();schedule();
 });
 function schedule(){
  if(scheduled||image.paused||image.ended)return;
  scheduled=true;
  function paint(t){
   scheduled=false;if(!image.seeking)refresh(t);
   if(external&&!audio.paused&&!image.seeking&&Math.abs(audio.currentTime-image.currentTime)>.108)audio.currentTime=image.currentTime;
   schedule();
  }
  if(image.requestVideoFrameCallback)image.requestVideoFrameCallback((_,v)=>paint(v.mediaTime));
  else requestAnimationFrame(()=>paint(image.currentTime));
 }
 image.addEventListener('timeupdate',()=>{if(image.paused||!scheduled||document.hidden)refresh()});
 image.addEventListener('error',()=>show('无法在此播放。可以将影片下载后用 QuickTime 打开。'));
 drawFrame(0);
})();
