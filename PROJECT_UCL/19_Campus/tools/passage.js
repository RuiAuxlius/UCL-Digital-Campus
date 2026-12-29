;(()=>{
const points=db.journey,routeStops=[[0,'Gower Street','面向入口，右侧为街道。'],[10,'Main Quad','穿过门楼，朝 Wilkins Building 前进。'],[45,'Portico Steps','从侧翼登阶转向门廊，楼板升高。'],[60,'Portico','穿过柱廊，接近 Flaxman Gallery。'],[69,'Flaxman Gallery','绕过展厅核心，转向上层阅览室。'],[84,'Donaldson','通过最后一段台阶后，沿阅读桌之间的通道前行。']];
const distances=db.metres;
let section='M'+points.map((p,j)=>(j*10)+','+(58-6.55*p.eye[2]).toFixed(3)).join(' ');$('sectionLine').setAttribute('d',section);$('sectionFill').setAttribute('d',section+'L1000 58L0 58Z');
const frame=$('walkFrame'),toggle=$('walkToggle'),slider=$('distance'),last=points.length-1;
const fps=24,finish=points[last].frame/fps,stamp=t=>pad(Math.floor(t/60))+':'+pad(Math.floor(t%60));
const seconds=i=>(points[i].frame-1)/fps;
let film=null,showing=false,loop=0,epoch=0,stop=-1;
function position(i,f,t){
 const j=Math.min(i+1,last),mix=(a,b)=>a+(b-a)*f;
 const at=i+f,nearest=Math.round(at);
 slider.value=nearest;
 $('station').setAttribute('transform','translate('+Number((at*10).toFixed(3))+' 0)');
 $('height').textContent=mix(points[i].eye[2],points[j].eye[2]).toFixed(2)+' m';
 $('stepText').textContent=mix(distances[i],distances[j]).toFixed(1)+' m　/　'+Math.round(distances[last])+' m';
 $('walkTime').textContent=stamp(t)+' / '+stamp(finish);
 let k=0;while(k+1<routeStops.length&&routeStops[k+1][0]<=at)k++;
 if(k!==stop){
  stop=k;$('segment').textContent=routeStops[k][1];$('legend').textContent=routeStops[k][2];
  [...$('waypoints').children].forEach((b,n)=>b.classList.toggle('on',k===n));
 }
}
function stepTo(value){
 const i=Math.max(0,Math.min(last,Number(value)));
 epoch++;showing=false;cancelAnimationFrame(loop);
 if(film){film.pause();film.hidden=true}
 frame.classList.remove('watching');toggle.textContent=i===last?'↺　从头播放':'▶　从这里播放';
 $('walkError').textContent='';$('journey').src=points[i].src;
 position(i,0,seconds(i));
 for(const j of [i-1,i+1])if(points[j]){const img=new Image();img.src=points[j].src}
}
function sync(){
 if(!showing)return;
 const t=Math.max(0,Math.min(finish,film.currentTime));let i=0;
 while(i<last&&seconds(i+1)<=t)i++;
 const f=i<last?(t-seconds(i))/(seconds(i+1)-seconds(i)):0;
 position(i,f,t);
}
function tick(){
 if(!showing)return;
 sync();if(!film.paused&&!film.ended)loop=requestAnimationFrame(tick);
}
function unavailable(){
 if(!showing)return;
 stepTo(+slider.value);$('walkError').textContent='无法播放长镜头。可继续逐站浏览，或尝试打开原片。';
}
function watch(){
 if(showing){sync();stepTo(+slider.value);return}
 const from=+slider.value===last?0:+slider.value;
 if(+slider.value===last)stepTo(0);
 video.pause();$('walkError').textContent='';
 const turn=++epoch;
 if(!film){
  film=document.createElement('video');film.id='walkFilm';film.controls=true;film.playsInline=true;
  film.preload='none';film.setAttribute('aria-label','从高尔街到主图书馆，CAM 116');
  film.addEventListener('play',()=>{if(showing)video.pause();else film.pause()});
  film.addEventListener('playing',()=>{cancelAnimationFrame(loop);tick()});
  for(const ev of ['timeupdate','seeked','pause','ended'])film.addEventListener(ev,sync);
  film.addEventListener('error',unavailable);
  frame.append(film);
 }
 showing=true;frame.classList.add('watching');toggle.textContent='▦　逐站浏览';
 film.poster=points[from].src;film.hidden=false;
 if(!film.getAttribute('src')||film.error)film.src=$('walkSource').getAttribute('href');
 film.currentTime=seconds(from);
 film.play().catch(()=>{if(turn===epoch)unavailable()});
}
video.addEventListener('play',()=>{if(showing&&film&&!film.paused)film.pause()});
toggle.addEventListener('click',watch);
routeStops.forEach(([i,t],k)=>button(pad(k+1)+'　'+t,()=>stepTo(i),'waypoints'));
slider.oninput=e=>stepTo(e.target.value);
$('forward').onclick=()=>stepTo(+slider.value+1);
$('backward').onclick=()=>stepTo(+slider.value-1);
stepTo(10);
})();
