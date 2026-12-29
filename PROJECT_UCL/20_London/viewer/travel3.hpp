// History for motion. It never shares textures with a still, a 4K export
// or the scientific field. Keep the non-jittered projection of both frames.
#pragma once
struct Travel3 {
 P compose=nil,display=nil;
 T trail[2]={nil,nil};
 Shot last{};
 int width=0,version=0,lastMode=-1;
 float lastHour=-100;
 bool available=true;
 float sampleRadius=.23f;
 void load(MTLPixelFormat format){
   if(const char* amp=getenv("UCL_TRAVEL_RADIUS"))sampleRadius=std::clamp(float(atof(amp)),0.f,1.f);
   if(const char* x=getenv("UCL_TRAVEL_AA"))available=atoi(x)!=0;
   if(available)display=pipeline(@"screenQuad",@"travelPrint3",format);
   if(available)compose=pipeline(@"screenQuad",@"travelGather3",RGB);
 }
 void reset(){version=0;}
 bool prepare(U& u,Shot source,bool enabled,int mode,float hour){
  bool run=enabled&&available;
  if(!run||W!=width||lastMode!=mode||fabsf(lastHour-hour)>.018f||distance(source.eye.xyz,last.eye.xyz)>1.85f)reset();
  if(!run)return false;
  if(version){
   auto a=source.vp.columns,b=last.vp.columns;
   // Large turns and zoom jumps get a fresh frame even when the eye
   // remains on the same point. Small pans can use the old projection.
   float r=0;
   for(int j=0;j<3;j++)r+=dot(a[j]-b[j],a[j]-b[j]);
   if(r>1.14f)reset();
  }
  if(width!=W||!trail[0]){
   width=W;
   for(auto& t:trail)t=surface(W,H,RGB);
  }
  lastMode=mode;lastHour=hour;
  if(!version)last=source;
  // Zero net offset. Each adjacent pair is complementary.
  static const float2 phase[]={{-.318f,-.105f},{.318f,.105f},{.105f,-.318f},{-.105f,.318f},
                               {-.113f,-.323f},{.113f,.323f},{.323f,-.113f},{-.323f,.113f}};
  float2 shift=version?sampleRadius*phase[(version-1)&7]*float2{2.f/W,-2.f/H}:float2{0,0};
  for(auto& q:u.cam.vp.columns){q.x+=shift.x*q.w;q.y+=shift.y*q.w;}
  u.cam.inv=inverse(u.cam.vp);
  return true;
 }
 T finish(Cmd cb,const Shot& source,T post,T normals,T base){
  auto dst=trail[version&1],history=trail[1-(version&1)];
  struct Params {Shot eye,old;float4 flags;};
  Params params{source,last,{float(std::min(4,version)),1.f/W,1.f/H,0.f}};
  auto p=begin(cb,compose,dst,nil,nil,nil);
  [p setFragmentBytes:&params length:sizeof(params) atIndex:1];
  [p setFragmentTexture:post atIndex:0];[p setFragmentTexture:history atIndex:1];
  [p setFragmentTexture:normals atIndex:2];[p setFragmentTexture:base atIndex:3];
  [p drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[p endEncoding];
  last=source;version=version<65535?version+1:8;
  return dst;
 }
};
