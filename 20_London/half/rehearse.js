"use strict";
(()=>{
 const $=s=>document.getElementById(s),m=window.SECTION,{curve,clamp}=BT;
 const play=$("transport"),sound=$("sound"),audio=$("music"),time=$("time"),canvas=$("gl");
 if(!m){$("status").innerText="请保留 half 文件夹内的所有文件。";return}
 let film=null,pose=0,t=0,rolling=false,muted=false,context=null,mix=null,startWall=0,audioStamp=0,seen=-1,quiet=false,pausedAt=0,scrub=false;
 const q=new Float32Array(300),N=Object.keys(m.keys).map(Number);
 const piano=$("keyboard"),buttons={},hints={},voices=new Map(),pointers=new Map(),physical=new Map();
 const active=new Set(),lastActive=new Set(),gains=new Map(),bank=new Map();
 let epoch=0,framePending=false,frameWait=0,seq=0,message;
 function announce(s,delay=2100){
   clearTimeout(message);$("status").hidden=!s;$("status").textContent=s;
   if(delay&&s)message=setTimeout(()=>{$("status").hidden=true},delay)
 }
 function request(){
   if(!framePending){framePending=true;requestAnimationFrame(paint)}
 }
 function setupSound(){
   try{
    if(!context){
      const Ac=window.AudioContext||window.webkitAudioContext;
      if(!Ac||!window.SAMPLES)throw Error("Web Audio unavailable");
      context=new Ac({latencyHint:"interactive"});mix=context.createGain();mix.gain.value=muted?0:.75;
      let limiter=context.createDynamicsCompressor();
      limiter.threshold.value=-10;limiter.knee.value=6;limiter.ratio.value=8;
      limiter.attack.value=.004;limiter.release.value=.19;
      mix.connect(limiter).connect(context.destination);
      for(let item of window.SAMPLES)bank.set(item.k,item)
    }
    if(context.state!=="running")context.resume().catch(()=>{});
    return true;
   }catch(err){announce("此浏览器没有可用的试弹音频输出。");return false}
 }
 function sample(midi) {
   let which=Array.from(bank.values()).sort((a,b)=>Math.abs(a.m-midi)-Math.abs(b.m-midi))[0];
   if(!which.buf){
    let data=Uint8Array.from(atob(which.s),a=>a.charCodeAt(0));
    let samples=new Int16Array(data.buffer),b=context.createBuffer(1,samples.length,24000);
    let out=b.getChannelData(0);
    for(let i=0;i<samples.length;i++)out[i]=samples[i]/32768;
    which.buf=b;
   }
   return which
 }
 function down(id,key,vel=.81){
   if(!m.keys[key])return;
   if(physical.get(id)===key)return;
   up(id);physical.set(id,key);let a=performance.now();
   gains.set(key,{a:a-5,v:q[2*key],mode:1});
   request();
   if(!setupSound())return;
   let now=context.currentTime,item=sample(key),osc=context.createBufferSource(),env=context.createGain();
   osc.buffer=item.buf;osc.playbackRate.value=2**((key-item.m+.00082*(key-62))/12);
   env.gain.value=(.462*vel)*(key<42?.86:key>73?.88:1);
   osc.connect(env).connect(mix);osc.start(now);
   voices.set(id,{osc,env,now});
   osc.onended=()=>{osc.disconnect();env.disconnect();if(voices.get(id)?.osc===osc)voices.delete(id)};
 }
 function up(id){
   if(!physical.has(id))return;
   let key=physical.get(id);physical.delete(id);
   if(![...physical.values()].includes(key)){
    let state=gains.get(key);
    if(state)gains.set(key,{a:Math.max(performance.now(),state.a+54),v:m.keys[key][2],mode:0});
   }
   let v=voices.get(id);
   if(v){
    let s=Math.max(v.now+.062,context.currentTime),d=key<53?.105:.071;
    v.env.gain.setTargetAtTime(0,s,d);
    v.osc.stop(s+7*d);
    voices.delete(id)
   }
   request()
 }
 function lift(){for(let id of Array.from(physical.keys()))up(id);pointers.clear()}
 const map=["KeyA","KeyW","KeyS","KeyE","KeyD","KeyF","KeyT","KeyG","KeyY","KeyH","KeyU","KeyJ","KeyK","KeyO","KeyL","KeyP","Semicolon","Quote"];
 let first=60;
 for(let midi of N){
   const [x,k,angle,name]=m.keys[midi],btn=document.createElement("button");
   let left=(x-m.caseX-.032+.60866)/1.21732;
   btn.className=k?"eb":"iv";btn.dataset.n=String(midi);
   btn.setAttribute("aria-label",name);btn.setAttribute("title",name);
   btn.style.left="calc("+left*100+"% - "+(k?100/172:100/104)+"%)";
   buttons[midi]=btn;piano.append(btn);
   btn.addEventListener("keydown",e=>{
     if(e.key==="Enter"||e.code==="Space"){e.preventDefault();e.stopPropagation();if(!e.repeat)down("focus",midi)}
   });
   btn.addEventListener("keyup",e=>{if(e.key==="Enter"||e.code==="Space")up("focus")});
   btn.addEventListener("blur",()=>up("focus"));
 }
 function labels(){
   for(let n of N){
    const i=n-first,b=buttons[n];
    b.textContent="";
    if(map[i])b.textContent=map[i].replace("Key","").replace("Semicolon",";").replace("Quote","'");
    else if(n%12===0){let sm=document.createElement("small");sm.textContent=m.keys[n][3];b.append(sm)}
   }
   $("hint").textContent="按 A S D F G H J K 演奏　·　Z / X 切换八度　"+m.keys[first][3]
 }
 labels();
 function keyboardDrag(e){
   let el=document.elementFromPoint(e.clientX,e.clientY)?.closest("[data-n]");
   let id="tap"+e.pointerId;
   if(el)down(id,+el.dataset.n,.57+.39*clamp((e.clientY-piano.getBoundingClientRect().y)/piano.clientHeight,0,1));
   else up(id)
 }
 piano.onpointerdown=e=>{if(e.button!==0)return;e.preventDefault();piano.setPointerCapture(e.pointerId);keyboardDrag(e)};
 piano.onpointermove=e=>{if(piano.hasPointerCapture(e.pointerId))keyboardDrag(e)};
 piano.onpointercancel=piano.onpointerup=piano.onlostpointercapture=e=>up("tap"+e.pointerId);
 piano.oncontextmenu=e=>e.preventDefault();
 let chart=null;
 function ribbon(){
   const c=$("score"),dpr=Math.min(2,window.devicePixelRatio||1);
   c.width=Math.max(1,Math.round(c.clientWidth*dpr));c.height=Math.max(1,Math.round(c.clientHeight*dpr));
   const w=c.width,h=c.height,cc=c.getContext("2d");
   const strips=["#777681","#efbb76"].map((t,intensity)=>{
    let p=document.createElement("canvas");p.width=w;p.height=h;
    let ctx=p.getContext("2d");ctx.fillStyle="#ffffff18";
    for(let i=1;i<20;i++)ctx.fillRect(Math.round(w*i/20),0,1,h);
    ctx.fillStyle=t;
    let low=Math.min(...Object.keys(m.tracks).map(Number)),high=Math.max(...Object.keys(m.tracks).map(Number));
    for(let n of N){
     for(let [start,dur,v,part]of m.events[n]){
      ctx.globalAlpha=clamp(v/64,.68,1);
      let y=2+(high-n)/(high-low)*(h-6);
      ctx.fillRect(Math.round(w*start/60),Math.round(y),Math.max(3,Math.round(w*dur/86)),Math.max(2,Math.round(1.49*dpr)));
     }
    }
    return p;
   });
   chart=time=>{
    let x=clamp(Math.round(w*time/60),0,w-1);
    cc.clearRect(0,0,w,h);cc.drawImage(strips[0],0,0);
    if(x>0)cc.drawImage(strips[1],0,0,x,h,0,0,x,h);
    cc.fillStyle="#fff1d5";cc.fillRect(x,0,Math.ceil(1*dpr),h)
   };
   request()
 }
 new ResizeObserver(ribbon).observe($("score"));
 function zero(x){return String(x).padStart(2,"0")}
 function switchIcon(on){
  play.querySelector("use").setAttribute("href",on?"#pause":"#play");
  play.setAttribute("aria-label",on?"暂停":"播放原声")
 }
 function quietClock(){
   if(quiet||!rolling)return;
   let at=Math.max(t,Math.min(60,(performance.now()-startWall)/1e3));
   quiet=true;t=at;audio.pause();
   announce("未检测到音频时钟，按本机时间继续无声排练。",3600);request()
 }
 function pause(){
  rolling=false;epoch++;audio.pause();switchIcon(false);request()
 }
 function seek(v){
  t=clamp(+v,0,60);
  try{audio.currentTime=t}catch{}
  startWall=performance.now()-1e3*t;audioStamp=performance.now();seen=t;request()
 }
 function begin(){
  if(t>=59.99)t=0;
  if(rolling)return;
  let id=++epoch;rolling=true;quiet=false;
  audio.muted=muted;seek(t);
  let p=audio.play();
  if(p)p.catch(()=>{if(id===epoch)quietClock()});
  switchIcon(true);request()
 }
 function toggle(){rolling?pause():begin()}
 play.onclick=toggle;play.disabled=false;
 if(!audio.canPlayType("audio/mp4"))audio.src="../score/Borrowed%20Light.wav";
 audio.onended=()=>{if(!quiet){t=60;pause()}};
 time.onpointerdown=()=>{scrub=rolling;if(scrub)pause()};
 time.oninput=()=>seek(parseFloat(time.value));
 time.onchange=time.onpointerup=time.onpointercancel=()=>{if(scrub){scrub=false;begin()}};
 sound.onclick=()=>{
    muted=!muted;audio.muted=muted;
    if(mix)mix.gain.setTargetAtTime(muted?0:.75,context.currentTime,.012);
    sound.setAttribute("aria-pressed",muted);
    sound.setAttribute("aria-label",muted?"开启声音":"静音");
    sound.querySelector("use").setAttribute("href",muted?"#mute":"#volume");
    if(!muted&&quiet&&rolling){pause();begin()}
 };
 function paint(stamp){
  framePending=false;
  if(rolling){
    if(!quiet){
     let ts=audio.currentTime;
     if(Math.abs(ts-seen)>.0004){seen=ts;audioStamp=stamp}
     if(stamp-audioStamp>1050&&!document.hidden)quietClock();
     if(!quiet)t=clamp(ts,0,60)
    }
    if(quiet)t=clamp((stamp-startWall)/1e3,0,60);
    if(t>=60){t=60;pause()}
  }
  const beat=clamp(Math.floor(t*4/3+1e-7),0,79),measure=Math.floor(beat/4);
  $("clock").textContent=(t>=60?"1:00":"0:"+zero(Math.floor(t)));
  time.value=t;
  time.setAttribute("aria-valuetext",Math.floor(t)+" 秒，第 "+(measure+1)+" 小节第 "+(1+beat%4)+" 拍");
  $("bar").textContent=zero(measure+1)+" . "+(beat%4+1);
  $("chord").textContent=m.chords[measure].split(" ")[0].replace("("," ");
  if(chart)chart(t);
  active.clear();
  for(let midi of N){
    let angle=curve(m.tracks[midi],t*24+1),k=gains.get(midi),hi=m.keys[midi][2];
    let hand=false;
    if(k){
     let dt=stamp-k.a;
     if(k.mode===1){let u=clamp(dt/49,0,1);angle=Math.max(angle,k.v+(hi-k.v)*u*u*(3-2*u));hand=true}
     else if(dt<115){
      let u=clamp(dt/115,0,1);angle=Math.max(angle,hi*(1-u*u*(3-2*u)));hand=true
     }else gains.delete(midi)
    }
    q[midi*2]=angle;q[midi*2+1]=hand?1.8:clamp(1.64*angle/hi,0,1);
    if(angle>hi*.07||hand)active.add(midi);
    let b=buttons[midi];b.classList.toggle("on",active.has(midi));b.classList.toggle("hand",hand);
  }
  $("note").textContent=[...active].map(i=>m.keys[i][3].replace("b","♭")).join("  ·  ")||"A0　–　C8";
  m.repeaters[beat].forEach((v,k)=>q[2*(121+k)]=v);
  if(film){
    film.update(q,stamp);
    if(pose===2){
      let i=0;
      for(let v of $("hud").children){
        let [_,x,y]=m.stations[i++],at=film.position([x,y,.71]);
        if(at){v.style.left=at[0]+"px";v.style.top=at[1]+"px";v.hidden=at[3]<0}
      }
    }
  }
  if(rolling||film?.moving||[...gains.values()].some(o=>o.mode===0||stamp-o.a<55))request();
 }
 function select(i){
  if(!film)return;
  pose=i;film.select(i);$("hud").hidden=i!==2;
  document.querySelectorAll("[data-i]").forEach(b=>b.setAttribute("aria-pressed",Number(b.dataset.i)===i));
  $("guide").firstChild.nodeValue=["点击琴键试弹","台板与前挡幕已剖开","01 指挥兼键盘　02–15 乐手","小提琴与大提琴","圆号与木管双架","小节 · 拍点 · 速度"][i]
 }
 for(let i=0;i<15;i++){let s=document.createElement("span");s.textContent=zero(i+1);$("hud").append(s)}
 $("hud").hidden=true;
 document.querySelectorAll("[data-i]").forEach(b=>b.onclick=()=>select(+b.dataset.i));
 $("near").onclick=()=>film?.zoom(-.218);$("far").onclick=()=>film?.zoom(.218);$("reset").onclick=()=>select(pose);
 $("keysBtn").onclick=()=>{
    $("manual").hidden=!$("manual").hidden;
    $("keysBtn").setAttribute("aria-pressed",!$("manual").hidden)
 };
 $("clean").onclick=()=>{
    let yes=document.body.classList.toggle("clean");
    $("clean").setAttribute("aria-pressed",yes);$("clean").title=yes?"显示控制台":"仅看模型";request()
 };
 $("info").onclick=()=>{lift();$("about").showModal()};
 $("dismiss").onclick=()=>$("about").close();
 canvas.oncontextmenu=e=>e.preventDefault();
 canvas.onwheel=e=>{e.preventDefault();film?.zoom(clamp(e.deltaY*.00176,-.33,.33))};
 canvas.onpointerdown=e=>{
   if(!film)return;
   e.preventDefault();let a=e.clientX,b=e.clientY,which=e.button===0&&!e.shiftKey&&pose===0?film.pick(q,a,b):0;
   canvas.setPointerCapture(e.pointerId);
   if(which){down("gl"+e.pointerId,which);canvas.classList.add("touch-key")}
   pointers.set(e.pointerId,{key:!!which,x:a,y:b,p:e.button>0||e.shiftKey})
 };
 canvas.onpointermove=e=>{
   let v=pointers.get(e.pointerId);if(!v)return;
   const a=e.clientX,b=e.clientY;
   if(v.key){
     if(Math.abs(a-v.x)>2||Math.abs(b-v.y)>2){
       let k=film.pick(q,a,b);
       if(k)down("gl"+e.pointerId,k);else up("gl"+e.pointerId)
     }
   }else{
    let next=[...pointers.values()].find(k=>k!==v&&!k.key);
    if(next){
     let d=Math.hypot(next.x-v.x,next.y-v.y),c=Math.hypot(next.x-a,next.y-b);
     film.zoom(clamp(Math.log((d+1)/(c+1)),-.38,.38));
     film.drag((a-v.x)/2,(b-v.y)/2,true)
    }else film.drag(a-v.x,b-v.y,v.p||e.shiftKey)
   }
   v.x=a;v.y=b
 };
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{
  pointers.delete(e.pointerId);up("gl"+e.pointerId);if(!pointers.size)canvas.classList.remove("touch-key")
 };
 window.addEventListener("keydown",e=>{
   if(e.ctrlKey||e.metaKey||e.altKey||$("about").open||e.repeat)return;
   if(e.code==="Space"&&(document.activeElement===time||document.activeElement.tagName==="BUTTON")&&document.activeElement.matches(":focus-visible"))return;
   let loc=map.indexOf(e.code);
   if(loc>=0){e.preventDefault();down(e.code,first+loc)}
   else if(e.code==="KeyZ"||e.code==="KeyX"){
     first=clamp(first+(e.code==="KeyZ"?-12:12),24,96);lift();labels()
   }else if(e.code==="Space"){e.preventDefault();toggle()}
   else if(e.code==="KeyR")select(pose);
   else if(/^Digit[1-6]$/.test(e.code))select(Number(e.code[5])-1);
   else if(e.code==="Escape"&&document.body.classList.contains("clean"))$("clean").click()
 });
 window.addEventListener("keyup",e=>up(e.code));
 window.addEventListener("blur",lift);
 canvas.addEventListener("webglcontextlost",e=>{e.preventDefault();film=null;announce("图形上下文已暂停。重新加载可恢复模型。",0)});
 request();
 HalfStage.create(canvas,m,request).then(v=>{film=v;announce("");request()}).catch(err=>{console.error(err);announce(err.message||"无法载入剖面，仍可演奏。",0)})
})();
