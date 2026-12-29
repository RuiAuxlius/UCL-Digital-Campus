'use strict';
/* Rigid alignment with equal weights. Only matched controls enter the solution.
   D = sum((p - meanP) (q - meanQ)^T). Horn's symmetric matrix for q = R p.
   Jacobi plane rotations handle the small real symmetric eigenproblems.
   The Python check uses a separate SVD formulation. */
const Controls=(()=>{
const sum=a=>a.reduce((s,v)=>s+v,0),ids=n=>Array.from({length:n},(_,i)=>i);
const dot=(a,b)=>sum(a.map((x,i)=>x*b[i])),minus=(a,b)=>a.map((x,i)=>x-b[i]);
const transpose=a=>a[0].map((_,j)=>a.map(row=>row[j]));
const mul=(a,b)=>{const rows=transpose(b);return a.map(v=>rows.map(w=>dot(v,w)));};
const mean=a=>transpose(a).map(row=>sum(row)/row.length);
const identity=n=>ids(n).map(i=>ids(n).map(j=>Number(i===j)));
const center=a=>{const c=mean(a);return [c,a.map(p=>minus(p,c))];};
function spectral(a){
 const n=a.length,order=ids(n);
 let v=identity(n);
 for(let turn=0;turn<100;turn++){
  let high=-1,p=0,q=0;
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(Math.abs(a[i][j])>high){
   p=i;q=j;high=Math.abs(a[i][j]);
  }
  if(high<Math.max(1e-27,...order.map(i=>Math.abs(a[i][i])))*1e-14)break;
  const theta=.5*Math.atan2(2*a[p][q],a[q][q]-a[p][p]);
  const cs=Math.cos(theta),sn=Math.sin(theta);
  const g=identity(n);
  g[p][p]=cs;g[q][q]=cs;g[p][q]=sn;g[q][p]=-sn;
  a=mul(transpose(g),mul(a,g));v=mul(v,g);
 }
 return transpose(v).map((x,i)=>({value:a[i][i],axis:x})).sort((a,b)=>b.value-a.value);
}
function quat(p,q){
 const [[a,b,c],[d,e,f],[g,h,i]]=mul(transpose(p),q);
 const N=[[a+e+i,f-h,g-c,b-d],[f-h,a-e-i,b+d,g+c],[g-c,b+d,e-a-i,f+h],[b-d,g+c,f+h,i-a-e]];
 const [w,x,y,z]=spectral(N)[0].axis;
 return [[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
         [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
         [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]];
}
function frame(r,c){return [...r.map((a,i)=>[...a,c[i]]),[0,0,0,1]];}
function quality(rows){
 if(!rows.length)return null;
 const largest=rows.reduce((a,b)=>a.errorM>=b.errorM?a:b);
 return {count:rows.length,rmsM:Math.sqrt(sum(rows.map(r=>r.errorM**2))/rows.length),maxM:largest.errorM,largest:largest.point};
}
function solve(rows,similarity=false){
 if(new Set(rows.map(q=>q.point)).size!==rows.length)throw Error('同名点重复，请分别命名。');
 for(const q of rows){
  if(!q.point.trim())throw Error('请填写每个点的名称。');
  if(!['fit','check'].includes(q.role))throw Error('点的作用必须为 fit 或 check。');
  if(q.scan.length!==3||q.model.length!==3||![...q.scan,...q.model].every(Number.isFinite))throw Error('每行填入两组三维坐标。');
 }
 const active=rows.filter(q=>q.role==='fit'),notes=[];
 if(active.length<3)throw Error('至少填写三组不共线的拟合点。');
 const [u,P]=center(active.map(q=>q.scan)),[v,Q]=center(active.map(q=>q.model));
 for(const a of [P,Q]){
  const [s,t,h]=spectral(mul(transpose(a),a)).map(x=>Math.sqrt(Math.max(0,x.value)));
  if(s<1e-7||t<s*.005)throw Error('拟合点过于接近一条直线，请加入上下错开或不同立面的点。');
  if(a===Q&&h<s*.0001)notes.push('拟合点近似共面，可增加另一侧面上的检查点。');
 }
 const R=quat(P,Q),B=mul(P,transpose(R));
 const scale=sum(B.map((p,i)=>dot(p,Q[i])))/sum(P.map(p=>dot(p,p)));
 if(!Number.isFinite(scale)||scale<1e-10)throw Error('对应点不足以确定旋转，请检查点名与坐标。');
 const k=similarity?scale:1,rs=R.map(r=>r.map(c=>c*k)),t=minus(v,rs.map(row=>dot(row,u)));
 const ri=transpose(R).map(row=>row.map(x=>x/k)),inv=ri.map(row=>-dot(row,t));
 const M=frame(rs,t),A=[[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]];
 const controls=rows.map(r=>{
   const d=minus(rs.map((row,i)=>dot(row,r.scan)+t[i]),r.model);
   return {point:r.point,role:r.role,errorM:Math.hypot(...d),deltaXYZM:d};
 });
 const fit=quality(controls.filter(r=>r.role==='fit')),check=quality(controls.filter(r=>r.role==='check'));
 if(!check)notes.push('没有独立检查点，无法核验模型其余位置。');
 if(fit.count===3)notes.push('现在只用三个点，请加入不同高度和纵深的拟合点。');
 if(!similarity&&Math.abs(scale-1)>.02)notes.push('两组坐标的最佳比例相差超过 2%。请确认单位和点名。');
 if(similarity)notes.push('输出包含统一缩放。保留原件用于独立实长测量。');
 return {inputFrame:'Local Blender world space. XYZ metres, +Z up. Apply to the scan root once.',
  appliedScale:k,bestUniformScale:scale,blenderMatrixRows:M,inverseBlenderMatrixRows:frame(ri,inv),
  glTFMatrixColumnMajor:transpose(mul(A,mul(M,transpose(A)))).flat(),
  fit,check,notes,controls};
}
return {solve};
})();
if(typeof module!=='undefined')module.exports=Controls;
