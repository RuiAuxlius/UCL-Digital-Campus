'use strict';
// Only numbers cross the two renderers. Both operate in the local campus
// space in metres, Z up. A landing never places an eye using XY alone.
function here17(str){
 if(typeof str!=='string'||str.length>167||!/^here,[0-9.,+eE-]+$/.test(str))return null;
 const data=str.slice(5).split(',');
 if(data.length!==6||!data.every(s=>s.length&&Number.isFinite(Number(s))))return null;
 const p=data.map(Number),eye=p.slice(0,3),dir=p.slice(3);
 const norm=Math.hypot(...dir);if(norm<.997||norm>1.003||eye.some(a=>Math.abs(a)>4096))return null;
 const areas=[
   ['Mezzanine',25,56,.5,47,86.5,12.4,3001],
   ['Windows',-29,29,1.54,9,54.9,4.93,3101],
   ['Windows',-29.3,24.25,1.54,-21.4,43.3,4.45,3109],
   ['Circle',-12.4,57,1.8,8.5,81,11.5,3202]
 ];
 const distance=v=>v.slice(1,4).reduce((s,t,j)=>s+Math.max(0,t-eye[j],eye[j]-v[j+4])**2,0);
 const row=areas.sort((a,b)=>distance(a)-distance(b))[0];
 const key=row[0],r=Math.sqrt(distance(row));
 let fallback=row[7];
 if(key==='Circle'&&r<5){
  if(eye[1]>69.9&&eye[1]<74.5&&eye[2]<3.55)fallback=3208;
  else if(eye[1]>74.15)fallback=3206;
  else if(eye[2]<6.9)fallback=3203;
 }
 if(key==='Windows'&&eye[0]<-12.8&&r<4.5)fallback=3109;
 if(key==='Mezzanine'&&r<7)fallback=eye[1]>81?3006:eye[2]>7.2?3002:eye[2]>3.35?3005:3001;
 return {key,transfer:{eye,dir:dir.map(v=>v/norm),fallback,range:r}};
}
function land17(path,at){
 const {eye,dir,range,fallback}=at;
 const av=range>.37?null:path.closest(eye,.78);
 if(!av||Math.abs(eye[2]-av.pos[2]-1.575)>.52||Math.hypot(eye[0]-av.pos[0],eye[1]-av.pos[1])>.62){
  path.gate(fallback);
  return {kind:'camera',id:fallback,range,reason:range>.37?'outside':'step'};
 }
 const z=av.pos[2],same=path.floorAt(...eye.slice(0,2),z,av.level);
 const foot=same==null?av.pos:[eye[0],eye[1],same];
 let merit=Infinity,route=0,step=0;
 path.routes.forEach((row,k)=>{
  if(row.floor!==av.level)return;
  row.pos.forEach((v,i)=>{
   const d=(v[0]-foot[0])**2+(v[1]-foot[1])**2+1.5*(v[2]-foot[2])**2;
   if(d>=merit)return;
   merit=d;route=k;step=i;
  });
 });
 if(!Number.isFinite(merit)){
  path.gate(fallback);
  return {kind:'camera',id:fallback,range,reason:'level'};
 }
 path.landing(route,path.routes[route].dist[step]);
 path.foot=foot;
 path.pos=plus(foot,[0,0,1.575]);path.level=av.level;path.kind='walk';
 [path.yaw,path.pitch]=toAngles(dir);
 path.pitch=clamp(path.pitch,-1.48,1.48);
 const dx=Math.hypot(eye[0]-foot[0],eye[1]-foot[1]),dz=path.pos[2]-eye[2];
 return {kind:'walk',route,dx,dz,level:path.level,nearest_distance:Math.sqrt(merit)};
}

function enter17(transfer){
 closeControls();halt();comparison(false);guided=false;zoom=1;flat=null;expanded=false;
 el('plane').setAttribute('aria-expanded','false');
 const m=land17(path,transfer);
 document.body.dataset.entry=m.kind;
 if(m.kind==='camera'){
  show('这里没有相邻的可走地面，已打开 '+m.id+' 号机位。');
 }else if(m.dx>.02||Math.abs(m.dz)>.105){
  show('已对齐附近的可走地面，水平调整 '+m.dx.toFixed(2)+' m，视点高度调整 '+(m.dz>0?'+':'')+m.dz.toFixed(2)+' m。');
 }else show('沿用校园里的位置与朝向。');
 markURL();readyState();flag(false);recover();
 return m;
}
