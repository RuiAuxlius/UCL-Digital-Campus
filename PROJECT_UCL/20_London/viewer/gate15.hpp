// Both leaves use the actual hinge axes of the Blender collection instances.
// Keep the shared scene and the two outstanding command buffers immutable.
#pragma once
namespace gate15 {
 using namespace simd;
 struct Joint {size_t index;float4x4 rest;};
 struct Gate {
    vector<Joint> parts;
    size_t low=SIZE_MAX,high=0;
    float phase=1.f,previous=1.f;
    bool shut=false;
    double mark=-1.;
    // Negative values are the normal open master. -2 arms the hand control,
    // and -3 cues a programmed move to the clock of the opening shot.
    float command=-1.f;
    bool moving()const{return command==-2.f&&(shut?phase>0.f:phase<1.f);}
    void reset(){parts.clear();low=SIZE_MAX;high=0;phase=previous=1.f;mark=-1.;shut=false;command=-1.f;}
    bool capture(const Batch& b,const float4x4& a){
        if(b.number!=1||fabsf(a.columns[3].y+64.920f)>.001f)return false;
        float dx=a.columns[3].x-74.970f;
        if(fabsf(fabsf(dx)-.708f)>.001f||fabsf(a.columns[3].z)>.001f||
           fabsf(a.columns[0].x)>.001f||fabsf(a.columns[0].y+(dx>0?1.f:-1.f))>.001f)return false;
        if(!parts.empty()&&parts.back().index>=b.xf)fail("Hinge order changed");
        parts.push_back({b.xf,a});low=std::min(low,b.xf);high=std::max(high,b.xf);
        return true;
    }
    bool canToggle(float3 eye)const{
        float t=eye.y+64.920f,side=fabsf(eye.x-74.970f);
        if(parts.empty()||eye.z<.03f||eye.z>4.3f||side>6||fabsf(t)>14)return false;
        if(side<1.14f&&t> -1.54f&&t<2.38f)return false;
        return true;
    }
    bool toggle(float3 eye){
        if(!canToggle(eye))return false;
        command=-2;shut=!shut;mark=CACurrentMediaTime();
        return true;
    }
    static float ease(float x){x=std::clamp(x,0.f,1.f);return x*x*x*(10.f+x*(6.f*x-15.f));}
    bool pose(const float3& eye,float seconds){
        if(command==-3.f)phase=(seconds-6.014f)*.56818f;
        else if(command==-2.f){
            float t=eye.y+64.920f,side=fabsf(eye.x-74.970f);
            double now=CACurrentMediaTime();
            if(fabsf(t)>16.f||side>7.3f||eye.z>5.f){shut=false;command=-1;phase=1.f;}
            else {
                float dt=float(std::clamp(now-mark,0.,.166));mark=now;
                if(side<1.46f&&t> -1.75f&&t<2.52f)shut=false;
                phase+=(shut?-1.f:1.f)*dt/.974f;
                // Do not trap a runner inside the hinge arc after jumping to
                // a bookmark or touching the sprint key as the gate closes.
                if(side<1.26f)phase=std::max(phase,std::min((t+1.75f)/1.46f,(2.52f-t)/1.48f));
            }
        }else phase=command<0.f?1.f:command;
        phase=std::clamp(phase,0.f,1.f);
        bool moved=previous!=phase;previous=phase;
        return moved;
    }
    bool install(Pass p,const Batch& m)const{
        if(phase>=1.f||m.xf<low||m.xf>high)return false;
        auto it=std::lower_bound(parts.begin(),parts.end(),m.xf,[](const Joint& k,size_t x){return k.index<x;});
        if(it==parts.end()||it->index!=m.xf)return false;
        auto a=it->rest;
        float sign=a.columns[0].y>.0f?1.f:-1.f;
        float theta=1.570796326795f*sign*ease(sign>0.f?phase/.946f:(phase-.054f)/.946f);
        float sn=sinf(theta),cs=cosf(theta);
        a.columns[0]={cs,sn,0,0};a.columns[1]={-sn,cs,0,0};
        [p setVertexBytes:&a length:sizeof(a) atIndex:1];
        return true;
    }
 };
 // Scene lifetime is confined to the single render thread, including --job.
 static Gate gate;
}
