// Read the exported cameras exactly as the viewer receives them. This checker
// needs no graphics device. Run on developer builds or on the two app folders.
#import <Foundation/Foundation.h>
#include <simd/simd.h>
#include <vector>
#include <cmath>
#include <cstring>
#include <cassert>
using namespace simd;
struct Shot {float4x4 vp,inv;float4 eye;};
#include "stride3.hpp"
#include "track3.hpp"
static NSDictionary* readDoc(NSString *path){
    NSData *data=[NSData dataWithContentsOfFile:path];
    assert(data);
    return [NSJSONSerialization JSONObjectWithData:data options:0 error:nil];
}
static float3 forward(const Shot& q){return transpose(q.vp).columns[3].xyz;}
static void test(NSString* folder){
    auto doc=readDoc([folder stringByAppendingPathComponent:@"inside.json"]);
    auto guide=readDoc([folder stringByAppendingPathComponent:@"guide3.json"]);
    bool east=[doc[@"site"] isEqual:@"east"];
    NSMutableSet *verified=[NSMutableSet set];
    assert([guide[@"sha256"] isEqual:doc[@"sha256"]]);
    for(NSDictionary *m in guide[@"walks"])[verified addObject:m[@"key"]];
    int full=0,partial=0,others=0,tracks=0;
    size_t archiveBytes=0,indexBytes=0;
    double centre=0.,head=0.,rise=0.,avg=0.,samples=0.;
    for(NSDictionary *m in doc[@"walks"]) @autoreleasepool {
        int key=[m[@"id"] intValue];
        bool walking=stride3::pedestrian(key,east);
        assert([verified containsObject:@(key)]==walking);
        auto data=[NSData dataWithContentsOfFile:[folder stringByAppendingPathComponent:m[@"file"]]];
        assert(data.length==[m[@"frames"] intValue]*sizeof(Shot));
        std::vector<Shot> original(data.length/sizeof(Shot));
        memcpy(original.data(),data.bytes,data.length);
        if(key!=11)for(auto &frame:original)frame.eye.w=1.f;
        Track3 mapped;
        assert(mapped.open([folder stringByAppendingPathComponent:m[@"file"]],[m[@"frames"] intValue],key));
        auto path=std::move(mapped);
        assert(path.size()==original.size()&&path.nearby.size()==(path.size()+15)/16);
        assert(path.source&&path.source.bytes==path.frames);
        archiveBytes+=data.length;indexBytes+=path.nearby.capacity()*sizeof(float3);
        if(walking)tracks++;else others++;
        for(size_t i=0;i<path.size();i++){
            auto a=path[i];auto saved=stride3::position(path,key,east,i);
            assert(!memcmp(&a,&saved,sizeof(Shot)));
            assert(!memcmp(&a,&original[i],sizeof(Shot)));
            if(!(i%16))assert(simd::distance(a.eye.xyz,path.nearby[i/16])==0.f);
            if(walking)full++;
            if(!walking||i+1==path.size()){
                auto still=stride3::position(path,key,east,i+.66);
                assert(!memcmp(&a,&still,sizeof(Shot)));
                continue;
            }
            auto b=path[i+1];
            auto f0=forward(a),f1=forward(b);
            for(float at:{.2f,.4f,.5f,.6f,.8f}){
                auto frame=stride3::position(path,key,east,i+at);
                auto e=frame.eye.xyz;
                double miss=length(e-(a.eye.xyz+at*(b.eye.xyz-a.eye.xyz)));
                centre=std::max(centre,miss);
                double baseline=length(f0-f1);
                double residual=fabs(length(forward(frame)-f0)-baseline*at);
                head=std::max(head,residual);
                // The actual central ray must meet the new eye's forward axis.
                float4 p=frame.inv*float4{0,0,.002,1};
                auto delta=normalize(p.xyz/p.w-e);
                double mispoint=length(delta-forward(frame));
                rise=std::max(rise,mispoint);
                if(!(miss<.00012&&residual<.00013&&mispoint<.00021)){
                    fprintf(stderr,"Non-conforming %d at %zu + %.2f (%.7g %.7g %.7g)\n",key,i,at,miss,residual,mispoint);
                    abort();
                }
                if(fabsf(at-.4f)<.01f){avg+=distance(e,a.eye.xyz);samples++;}
                partial++;
            }
        }
    }
    printf("Mapped %zu bytes / %zu eye table bytes\n",archiveBytes,indexBytes);
    printf("%s • %d walks • %d archive frames • %d interframes • %d unaltered edits • max eye %.8g m, heading %.8g, ray %.8g • 60 Hz step %.5f m\n",
           east?"east":"bloomsbury",tracks,full,partial,others,centre,head,rise,avg/samples);
}
int main(int n,char**v){
 @autoreleasepool{
    for(int i=1;i<n;i++)test([NSString stringWithUTF8String:v[i]]);
 }
 return n>1?0:2;
}
