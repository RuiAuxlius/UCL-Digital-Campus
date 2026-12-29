/* Shared clock. The camera is sampled from the movie's actual time while it
   plays. A paused scrub requests a point inside the selected 24 fps frame. */
const film=q('print');
let showing=false,enabled=false,ready=false,awaiting=false,rollID=0;
const seconds=(step=0)=>(course.first+Math.floor(step)+.17)/S.fps;
function timecode(t){
 return pad(Math.floor(t/1440))+'′'+pad(Math.floor(t/24)%60)+'″ '+pad(t%24);
}
function pairView(value){
 enabled=value;
 if(!value&&showing&&course?.first!=null&&ready)f=movieFrame();
 assignPrint();
 redraw();
}
function assignPrint(){
 ++rollID;awaiting=false;
 if(!film.paused)film.pause();
 showing=enabled&&course.first!=null;
 q('pair').hidden=course.first==null;
 q('picture').hidden=!showing;
 q('twins').classList.toggle('double',showing);
 q('pair').textContent=showing?'收起影片':'对照片段';
 press('pair',showing);
 if(!showing)return;
 if(!film.hasAttribute('src')){
  film.src='../video/Campus/UCL%20Between%20Lectures.mp4';
  film.preload='auto';
 }
 const end=(course.first+course.frames)/S.fps;
 q('uhd').href='../video/Between%20Lectures%204K.mp4#t='+(course.first/S.fps).toFixed(6)+','+end.toFixed(6);
 observe('take','《课间》　/　'+course.id);
 observe('reel',ready?timecode(course.first+Math.floor(f)):'正在载入影片');
 if(ready){
  film.currentTime=seconds(f);
  film.playbackRate=Number(q('rate').value);
 }
}
function startPicture(){
 if(!showing||!ready||!playing||awaiting||!film.paused)return;
 const token=rollID;awaiting=true;
 film.playbackRate=Number(q('rate').value);
 if(Math.abs(film.currentTime-seconds(f))>.6/S.fps)film.currentTime=seconds(f);
 const go=film.play();
 if(!go){awaiting=false;return;}
 go.catch(err=>{
  if(token!==rollID||!showing||!playing)return;
  playing=false;button();
  observe('reel',err.name==='NotAllowedError'?'请按播放键继续':'无法播放这个片段');
 }).finally(()=>{if(token===rollID)awaiting=false;});
}
function movieFrame(){
 return clamp(Math.floor(film.currentTime*S.fps+.0001)-course.first,0,steps.length-1);
}
function advancePrint(now){
 if(!showing){
  if(lastTime)f+=Math.min(.5,(now-lastTime)/1000)*S.fps*Number(q('rate').value);
  return;
 }
 if(!ready||film.seeking)return;
 if(film.paused)startPicture();
 else f=movieFrame();
}
function alignPrint(){
 if(!showing||!ready)return;
 if(!playing){
  if(!film.paused)film.pause();
  if(Math.floor(film.currentTime*S.fps+.0001)!==course.first+Math.floor(f))
   film.currentTime=seconds(f);
 }else startPicture();
 observe('reel',timecode(course.first+Math.floor(f)));
}
function endAtCut(){
 if(!showing||!playing||film.seeking||!ready||film.paused)return;
 if(film.currentTime>=(course.first+steps.length-1)/S.fps){
  f=steps.length-1;playing=false;button();alignPrint();redraw();
 }
}
function connect(){
 q('pair').onclick=()=>pairView(!showing);
 q('unpair').onclick=()=>pairView(false);
 q('rate').onchange=()=>{if(showing&&ready)film.playbackRate=Number(q('rate').value);};
 q('sound').onclick=()=>{
  film.muted=!film.muted;press('sound',!film.muted);
  observe('sound',film.muted?'开启声音':'静音');
 };
 film.addEventListener('loadedmetadata',()=>{
  if(Math.abs(film.duration-288)>.12||film.videoWidth!==1920||film.videoHeight!==1080){
   observe('reel','影片版本不匹配');return;
  }
  ready=true;
  if(showing){film.currentTime=seconds(f);alignPrint();redraw();}
 });
 film.addEventListener('timeupdate',endAtCut);
 film.addEventListener('error',()=>{
  ready=false;playing=false;button();
  observe('reel','请检查影片路径');
 });
 film.addEventListener('click',play);
 if(film.requestVideoFrameCallback){
  const step=()=>{endAtCut();film.requestVideoFrameCallback(step);};
  film.requestVideoFrameCallback(step);
 }
}
