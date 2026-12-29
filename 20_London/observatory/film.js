"use strict";
(() => {
 const by=id=>document.getElementById(id);
 const db=window.WeatherReel, size=db.time.length, fps=db.record.fps;
 const video=by("weather"),slider=by("scrub"),chap=["sun","wind","heat"],dropdown=["one","two"].map(by);
 const pad=(n,len=2)=>String(n).padStart(len,"0");
 const utc=n=>{let [t]=db.time[n];return [t/3600|0,(t/60|0)%60,t%60].map(i=>pad(i)).join(":")};
 const limit=n=>Math.max(0,Math.min(size-1,n|0));
 const station=()=>dropdown.map(s=>db.sites[s.value]);
 const labels=["A","B"],colors=["#ffc37a","#73ded1"];
 const metrics=[
  ["入射短波","W/m²",1,"直射与间接辐照之和。"],
  ["三维风速","m/s",2,"邻近空气的速度大小。风场时钟在全片只推进了约 32 秒。"],
  ["表面温度","°C",2,"取自表层材料的温度。热容量和向内导热会让温度峰值延后。"],
  ["背面热流","W/m²",2,"正值表示材料向背侧空间或土体放热。"],
  ["正面热流","W/m²",2,"正值表示外界向材料供热，负值表示表面向外界散热。"]
 ];
 let frame=0,metric=0,prior=-1,manual=false,channels=[],cache,pending=0;
 const peaks=labels.map(key=>{
  const b=document.createElement("button");
  b.addEventListener("click",()=>go(+b.dataset.i,false));
  by("stat").append(b);return b
 });
 const rows=metrics.map(([title,unit],i)=>{
  const b=document.createElement("button");
  b.className="value";b.innerHTML="<span>"+title+"<small>"+unit+"</small></span><span></span><span></span>";
  b.addEventListener("click",()=>{manual=true;metric=i;replot();sync(frame)});
  by("rows").append(b);return b;
 });
 dropdown.forEach((s,j)=>{
  for(const k of Object.keys(db.sites)) s.add(new Option(db.sites[k].label,k));
  s.value=j?"wilkins":"portico";
  s.addEventListener("change",()=>{
   const other=dropdown[1-j];if (other.value===s.value)other.value=s.dataset.last;
   compare()
  });
 });
 const canvas=by("graph"),c=canvas.getContext("2d"),buffer=document.createElement("canvas"),base=buffer.getContext("2d");
 function replot(){
  const [title,unit,digits,help]=metrics[metric];
  const names=station();
  rows.forEach((e,i)=>{e.classList.toggle("active",metric===i);e.setAttribute("aria-pressed",String(i===metric))});
  by("chartTitle").textContent=title+"　"+unit;
  by("note").textContent=metric===0?"全片累计短波　"+names.map((p,j)=>labels[j]+" "+p.energy.toFixed(2)).join("　")+" kWh/m²":help;
  channels=names.map((p,j)=>{
   by("l"+labels[j].toLowerCase()).textContent=labels[j]+"　"+p.label;
   const a=p.values.map(v=>v[metric]),hi=Math.max(...a),i=a.indexOf(hi),b=peaks[j];
   b.textContent=labels[j]+" 最高 "+hi.toFixed(digits)+" "+unit+"　"+utc(i);
   b.dataset.i=i;b.title="转到 "+p.label+" 的"+title+"峰值";
   return a;
  });
  graph()
 }
 function graph(){
  if(!channels.length)return;
  const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
  const dpr=Math.min(devicePixelRatio||1,2),l=w<480?39:51,r=19,t=17,z=h-28;
  by("chart").style.setProperty("--ll",l+"px");
  for(const el of [canvas,buffer]){el.width=Math.round(w*dpr);el.height=Math.round(h*dpr)}
  base.setTransform(dpr,0,0,dpr,0,0);c.setTransform(dpr,0,0,dpr,0,0);
  const high=Math.max(...channels[0],...channels[1]),low=Math.min(...channels[0],...channels[1]);
  const delta=Math.max(high-low,.001)/3.85,power=10**Math.floor(Math.log10(delta)),dy=([1,1.5,2,2.5,3,4,5,7.5,10].find(s=>s>=delta/power)||10)*power;
  const bottom=Math.floor(low/dy)*dy,top=Math.ceil(high/dy)*dy+(high===low?dy:0);
  const y=a=>t+(top-a)/(top-bottom)*(z-t),x=i=>l+(w-l-r)*i/(size-1);
  cache={x,y,w,h,t,z};
  const line=(x0,y0,x1,y1,color)=>{base.strokeStyle=color;base.beginPath();base.moveTo(x0,y0);base.lineTo(x1,y1);base.stroke()};
  base.font='10.5px Menlo,Consolas,monospace';base.lineWidth=.8;base.fillStyle="#9cafb8";
  base.textBaseline="middle";base.textAlign="right";
  for(let i=0;i<=Math.round((top-bottom)/dy);i++){
   let v=bottom+i*dy;line(l,y(v),w-r,y(v),Math.abs(v)<1e-8?"#51626b":"#29373e");
   base.fillText(String(+v.toFixed(4)),l-9,y(v))
  }
  base.textBaseline="top";
  [0,192,384,576,768,960,1151].forEach(i=>{
   const border=i%384===0||i===size-1;
   if(!border&&w<610)return;
   base.textAlign=i===0?"left":i===size-1?"right":"center";
   base.fillStyle=border?"#c6d6dc":"#89a0a9";
   if([384,768].includes(i))line(x(i),t,x(i),z,"#435762");
   base.fillText(utc(i).slice(0,5),x(i),z+10)
  });
  channels.forEach((data,j)=>{
   base.lineJoin="round";base.strokeStyle=colors[j];base.lineWidth=1.45;base.beginPath();
   data.forEach((v,i)=>i?base.lineTo(x(i),y(v)):base.moveTo(x(i),y(v)));base.stroke()
  });cursor();
 }
 function cursor(){
  if(!cache)return;const {x,y,w,h,t,z}=cache,px=x(frame);
  c.clearRect(0,0,w,h);c.drawImage(buffer,0,0,w,h);
  c.strokeStyle="#d7e6eeae";c.lineWidth=1;c.beginPath();c.moveTo(px,t-3);c.lineTo(px,z+5);c.stroke();
  channels.forEach((data,j)=>{
   c.fillStyle=colors[j];c.strokeStyle="#0c171c";c.lineWidth=1.5;c.beginPath();c.arc(px,y(data[frame]),4,0,Math.PI*2);c.fill();c.stroke()
  })
 }
 function sync(n){
  frame=limit(n);
  const seg=Math.floor(frame/384);
  if(seg!==prior){
   chap.forEach((id,i)=>by(id).classList.toggle("current",i===seg));prior=seg;
   if(!manual){metric=seg;replot()}
  }
  slider.value=frame+1;slider.setAttribute("aria-valuetext","第 "+(frame+1)+" 帧，世界时 "+utc(frame));
  by("sky").textContent=utc(frame);by("picture").textContent=pad(frame+1,4)+" / "+size;
  by("prev").disabled=frame===0;by("next").disabled=frame===size-1;
  by("flow").textContent="风场 "+db.time[frame][1].toFixed(3)+" s　·　传热 "+(db.time[frame][2]/3600).toFixed(2)+" h";
  const missing=[];
  station().forEach((p,j)=>{
   const v=p.values[frame],uv=v[12],mark=by(labels[j]);
   rows.forEach((b,i)=>{b.children[j+1].textContent=v[i].toFixed(metrics[i][2])});
   mark.hidden=!uv||!by("marks").checked;
   if(uv){mark.style.left=uv[0]*100+"%";mark.style.top=uv[1]*100+"%"}
   else missing.push(labels[j])
  });
  by("sights").textContent=!by("marks").checked?"测点投影已隐藏。":missing.length?missing.join("、")+" 在画面外，仍在记录数据。":"A、B 为测点投影，可能被建筑遮挡。";
  cursor()
 }
 function compare(){
  station().forEach((p,j)=>{
   const s=dropdown[j];s.dataset.last=s.value;
   by("spot"+labels[j]).textContent=(p.wall?"外墙":p.at[2]>3?"屋面":"地面")+"　Z "+p.at[2].toFixed(2)+" m"
  });
  const at=dropdown[0].value==="north_wing"&&dropdown[1].value==="south_wing";
  by("wings").textContent=at?"返回门廊与西墙":"比较南北翼";
  replot();sync(frame)
 }
 function go(n,auto=false){
  if(auto){manual=false;prior=-1}
  video.pause();sync(n);
  pending=(frame+.35)/fps;if(video.readyState>0){video.currentTime=pending;pending=0}
 }
 by("wings").onclick=()=>{
  const at=dropdown[0].value==="north_wing"&&dropdown[1].value==="south_wing";
  dropdown[0].value=at?"portico":"north_wing";
  dropdown[1].value=at?"wilkins":"south_wing";
  compare()
 };
 by("method").onclick=()=>by("guide").showModal();by("close").onclick=()=>by("guide").close();
 by("prev").onclick=()=>go(frame-1);by("next").onclick=()=>go(frame+1);
 by("marks").onchange=()=>sync(frame);
 slider.oninput=()=>go(+slider.value-1);
 chap.forEach((id,i)=>by(id).onclick=()=>go(i*384,true));
 document.addEventListener("keydown",e=>{
  if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches("select,video,input")||by("guide").open)return;
  if(e.key==="ArrowLeft"||e.key==="ArrowRight"){
   e.preventDefault();go(frame+(e.key==="ArrowLeft"?-1:1)*(e.shiftKey?fps:1))
  }
 });
 video.addEventListener("loadedmetadata",()=>{if(pending){video.currentTime=pending;pending=0}});
 const update=i=>{if(i!==frame)sync(i)};
 const current=()=>limit(Math.floor(video.currentTime*fps+.0001));
 video.onseeked=()=>update(current());video.onended=()=>sync(size-1);
 video.onpause=()=>{if(!video.seeking)update(current())};
 video.onerror=()=>{by("sights").textContent="影片未载入。可以先拖动下方曲线查阅数据。"};
 if(video.requestVideoFrameCallback){
  const step=(_,t)=>{
   if(!video.paused&&!video.seeking)update(limit(Math.round(t.mediaTime*fps)));
   video.requestVideoFrameCallback(step)
  };
  video.requestVideoFrameCallback(step)
 }else{
  const tick=()=>{if(!video.paused){update(current());requestAnimationFrame(tick)}};
  video.addEventListener("play",tick)
 }
 compare();new ResizeObserver(graph).observe(by("chart"));
 if(document.fonts)document.fonts.ready.then(graph);
})();

