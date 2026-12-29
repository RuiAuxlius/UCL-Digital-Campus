// Field methods. Searches run only at selection and elevation changes. A
// stored index samples one fixed face throughout the simulation and export.
int nearestFacade(float2 wanted,float z,float radius)const{
 const float4* pts=(const float4*)e.wallRows.contents;
 float best=INFINITY;
 int index=-1;
 for(unsigned i=0;i<e.wallCount;i++){
  float4 v=pts[2*i];
  float2 d=wanted-v.xy;
  float r2=simd_length_squared(d);
  if(r2>radius*radius||fabsf(z-v.z)>e.head.dx*1.51f)continue;
  // Prefer front-facing surfaces when clicking just outside a wall.
  float side=d.x*cosf(v.w)+d.y*sinf(v.w);
  float score=r2+1.57f*(v.z-z)*(v.z-z)+8.2f*min(side,0.f)*min(side,0.f);
  if(score<best){best=score;index=i;}
 }
 return index;
}
Probe facade(int i)const{
 Probe g{};
 if(i<0||unsigned(i)>=e.wallCount)return g;
 const float4* verts=(const float4*)e.wallRows.contents;
 float4 v=verts[i*2],meta=verts[i*2+1];
 float2 n={cosf(v.w),sinf(v.w)};
 g.xy=v.xy;g.mat=(unsigned)meta.y;g.height=g.slice=v.z;g.facade=i;
 g.outward=(float)bearingOf(n);
 g.cell=e.pixel(v.x,v.y);
 g.velocity={0.f,0.f,0.f,0.f};
 // Mirror compute.metal wallConduction exactly. Keep the flow-column index
 // so wind profiles in the inspector use the same air as the heat balance.
 for(int k=0;k<4;k++){
  float2 xy=v.xy+n*(meta.x+(.56f+.56f*k)*e.head.dx);
  if(!plan.inside(xy,e.head))continue;
  g.cell=e.pixel(xy.x,xy.y);
  g.node=e.index(g.cell,v.z);
  g.velocity=((float4*)e.flow.contents)[g.node];
  if(g.velocity.w>.1f)break;
 }
 g.solid=g.velocity.w<=.1f;
 g.svf=((float*)e.wallSVF.contents)[i];
 g.panel=((Panel*)e.wallCal.contents)[i];
 g.distribution=((Heat*)e.wallHeat.contents)[i];
 g.day=((float4*)wallEnergy.contents)[i];
 g.valid=true;
 return g;
}
