/* Keep the six architectural cuts exact as the theatre, atrium or Wilkins
   model turns. Assemble only the visible instance rows. Retain vertex and
   index streams, source order, material seams and the original clipping
   shader. bounds are calculated from the packed vertex range, enclosing the
   actual corner coordinates even after quantisation. */
function surveyRows(packets){
 const count=packets.reduce((n,p)=>n+p[3],0);
 return {data:new Float32Array(count*12),front:new Float32Array(count*12),boxes:new Float64Array(count*6),offset:0}
}
function addRows(set,raw,off,count){
 const first=set.offset,matrix=new Float32Array(raw.buffer,raw.byteOffset+off,12*count);
 set.data.set(matrix,first*12);
 for(let k=0;k<count;k++)for(let j=0;j<3;j++){
  const n=k*12+j*4,mid=matrix[n+3],rad=32764*(Math.abs(matrix[n])+Math.abs(matrix[n+1])+Math.abs(matrix[n+2]))+.002;
  const p=(first+k)*6+j;
  set.boxes[p]=mid-rad;set.boxes[p+3]=mid+rad;
 }
 set.offset+=count;
 return first
}
function cameraPlanes(v){
 const rays=[];
 function constraint(a,b){
  // Inside if dot(a,P)+b>=0. Use the support corner of each world box.
  const [x,y,z]=a;
  rays.push([x,y,z,b-dot(a,v.origin)+.0005*(1+Math.hypot(x,y,z)),x<0?0:3,y<0?1:4,z<0?2:5])
 }
 const [sx,sy,depth,near]=v.cam,perspective=near>0;
 for(const sign of [-1,1]){
  const direction=perspective?v.d:[0,0,0];
  constraint(add(direction,mul(v.r,sign*sx)),perspective?0:1);
  constraint(add(direction,mul(v.u,sign*sy)),perspective?0:1);
 }
 if(perspective){
  constraint(v.d,-near/(depth+1));constraint(mul(v.d,-1),near/(depth-1))
 }else{
  constraint(v.d,1/depth);constraint(mul(v.d,-1),1/depth)
 }
 return rays
}
function gatherInstances(v,b,uncut){
 const a=b.rows,box=a.boxes,src=a.data,dst=a.front,N=v.box,rays=cameraPlanes(v);
 if(uncut)dst.set(src);
 for(const m of b.items){
  m.count=0;
  if((m.glass&&!v.glass)||!crossing(m.bounds,N))continue;
  if(uncut){m.count=m.k;continue}
  let ptr=m.first*12;
  instance:for(let j=m.first,stop=m.first+m.k;j<stop;++j){
   const h=j*6;
   if(box[h]>N[3]||box[h+1]>N[4]||box[h+2]>N[5]||box[h+3]<N[0]||box[h+4]<N[1]||box[h+5]<N[2])continue;
   for(let p=0;p<rays.length;++p){
    const v=rays[p];
    if(box[h+v[4]]*v[0]+box[h+v[5]]*v[1]+box[h+v[6]]*v[2]+v[3]<0)continue instance;
   }
   for(let p=12*j,k=p+12;p<k;++p)dst[ptr++]=src[p];
   ++m.count;
  }
 }
}
