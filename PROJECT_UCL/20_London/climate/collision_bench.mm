// Metal micromeasurement. Build separate versions from the original collision
// equation. Do not change the stored half-precision populations or the order
// of float sums. Hash all visible solver fields and both distribution buffers.
#include "engine.hpp"
#include "frame_steps.hpp"
#include <CommonCrypto/CommonDigest.h>
#include <iomanip>
#include <map>
#include <algorithm>
using namespace UCL;
static string signature(Engine& e){
 CC_SHA256_CTX ctx;CC_SHA256_Init(&ctx);
 auto feed=[&](Buffer b){
  if(!b)return;
  require(b.contents!=nullptr,"Unreadable solver result");CC_SHA256_Update(&ctx,b.contents,CC_LONG(b.length));
 };
 for(auto b:{e.mask,e.flow,e.heat,e.cal,e.svf,e.wallHeat,e.wallCal,e.wallSVF})feed(b);
 auto mirror=e.block(e.buf[0].length,true,@"Verification only");
 for(auto src:{e.buf[0],e.buf[1]}){
  auto c=[e.queue commandBuffer];auto bl=[c blitCommandEncoder];
  [bl copyFromBuffer:src sourceOffset:0 toBuffer:mirror destinationOffset:0 size:src.length];[bl endEncoding];
  [c commit];[c waitUntilCompleted];require(!c.error,"Failed verification copy");feed(mirror);
 }
 unsigned char bytes[CC_SHA256_DIGEST_LENGTH];CC_SHA256_Final(bytes,&ctx);
 ostringstream s;for(auto b:bytes)s<<hex<<setw(2)<<setfill('0')<<int(b);
 return s.str();
}

// Split a fixed number of logical four-step warm groups / two-step running
// groups among frames. Alternate controls halfway through a group. Compare the
// complete solvers at common endpoints. Include two subsequent sun advances.
static void controls(){
 for(int t=0;t<160;t++)for(int b:{1,2,4})for(int sol:{0,15,60,120}){
   auto a=fieldFrame(t,160,2,sol,b);
   require(a.wind>=1&&a.wind<=b&&t%4+a.wind<=4&&!a.solarSeconds,"bad warm step");
   require(a.heat==((t+a.wind)%4?0:2),"premature heat");
 }
 for(int t=160;t<208;t++)for(int b:{1,2,4})for(int sol:{0,15,60,120}){
   auto a=fieldFrame(t,160,2,sol,b);
   if(t%2)require(a.wind==1&&a.heat==1&&a.solarSeconds==0,"unclosed pair");
   else if(sol)require(a.wind==2&&a.heat==sol/15&&a.solarSeconds==sol,"solar rate");
   else require(a.wind==min(2,b)&&a.heat==(b>1),"steady rate");
 }
}
static void test(Engine& e,string key,Inputs a,int repeats){
 e.load(key,a);e.walls();
 auto quiet=e.kernel(@"propagate");
 cout<<key<<" • "<<e.cells<<" nodes / "<<e.mapsize<<" surfaces / "<<e.wallCount<<" facades"<<endl;
 map<int,string> reference;
 vector<int> strategies={0,4,2,1,3}; // reference, detail, auto, smooth, mixed
 for(int r=0;r<repeats;r++){
  if(r)strategies=r%2?vector<int>{4,0}:vector<int>{0,4};
  for(int mode:strategies)@autoreleasepool{
   e.inputs=a;
   ForcingClock time;time.sync(a);
   e.intermediate=mode==0?nil:quiet;
   e.advance(0,0,15,true,true);
   double total=0;
   int calls=0;
   for(int mark:{72,160,166,170}){
    while(e.ticks<mark)@autoreleasepool{
     int at=e.ticks;
     int solar=at<166?0:at<168?60:120;
     FrameSteps q;
     if(mode==0)q={at<160?4:2,at<160?2:(solar?solar/15:1),solar};
     else q=fieldFrame(at,160,2,solar,mode==3?frameBudget((calls+at)%3):mode);
     if(q.solarSeconds)time.advance(e.inputs,q.solarSeconds);
     auto cb=[e.queue commandBuffer];
     e.encode(cb,q.wind,q.heat,15.f,q.solarSeconds>0,false,false,false);
     [cb commit];[cb waitUntilCompleted];
     require(!cb.error&&!e.alarms(),"solver error");
     if(at<160)total+=1000*(cb.GPUEndTime-cb.GPUStartTime);
     ++calls;
    }
    require(e.ticks==mark,"incorrect endpoint");
    if(!r){
     auto id=signature(e);
     if(mode==0)reference[mark]=id;
     cout<<key<<" state "<<mode<<" "<<mark<<" "<<calls<<" "<<e.fluidTime<<" "<<e.thermalTime<<" "<<id<<" "<<(id==reference[mark]?"EQUAL":"DIFFERENT")<<endl;
     require(id==reference[mark],"state mismatch");
     require(e.thermalTime==(mark==170?1425.:mark/2*15.),"heat clock mismatch");
    }
    if(mark==160)cout<<key<<" cost "<<mode<<" "<<total<<" "<<calls<<" "<<total/calls<<" ms"<<endl;
   }
  }
 }
 e.clear();
}
int main(int argc,char** argv){@autoreleasepool{
 try{
   fs base=argc>1?argv[1]:"climate";
   controls();
   Engine e(base);
   Inputs a;a.wind=5.f;a.from=325.7;a.test=3;
   test(e,"block",a,1);
   int n=argc>2?clamp(atoi(argv[2]),1,8):1;
   for(string k:{"campus","quad"})test(e,k,Inputs(),n);
   return 0;
 }catch(const std::exception& e){cerr<<e.what()<<endl;return 1;}
}}
