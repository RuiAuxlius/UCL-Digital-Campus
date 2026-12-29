// The Torrington Place ironwork is instanced. Each draw may contain one
// leaf or both. Keep both matrices together when the culler joins a draw.
#pragma once
namespace gate15 {
 struct Iron : Gate {
    static float side(const float4x4& a){return a.columns[3].y<-7.f?-1.f:1.f;}
    bool detect(const Batch& m,const float4x4& a){
        float s=side(a);
        float3 t=a.columns[3].xyz;
        float x=s<0?236.829793f:236.322991f,y=s<0?-8.713560f:-5.257976f;
        if(fabsf(t.x-x)>.003f||fabsf(t.y-y)>.003f||fabsf(t.z)>.002f)return false;
        float q=3.30496924236f-s*.025f;
        if(fabsf(a.columns[0].x-cosf(q))>.001f||fabsf(a.columns[0].y-sinf(q))>.001f)return false;
        if(!parts.empty()&&parts.back().index>=m.xf)fail("Ironwork instance order changed");
        parts.push_back({m.xf,a});low=std::min(low,m.xf);high=std::max(high,m.xf);
        return true;
    }
    // Camera coordinates in the local gate section. X goes along the street
    // normal, Y is distance from the centre line of the carriage opening.
    static float2 relative(float3 eye){
        float x=eye.x-236.57639f,y=eye.y+6.98577f;
        return {x*.986684f+y*.162650f,fabsf(y*.986684f-x*.162650f)};
    }
    bool canToggle(float3 eye)const{
        auto a=relative(eye);
        if(parts.empty()||eye.z<.03f||eye.z>5.f||a.y>10.8f||fabsf(a.x)>14.2f)return false;
        return !(a.y<2.25f&&a.x> -3.42f&&a.x<1.68f);
    }
    bool toggle(float3 eye){
        if(!canToggle(eye))return false;
        command=-2;shut=!shut;mark=CACurrentMediaTime();
        return true;
    }
    bool pose(const float3& eye,float seconds){
        if(command==-3.f)phase=1.f-(seconds-92.32f)/2.16f;
        else if(command==-2.f){
            auto a=relative(eye);
            double now=CACurrentMediaTime();
            if(fabsf(a.x)>18.f||a.y>13.f||eye.z>5.5f){shut=false;command=-1;phase=1.f;}
            else {
                float dt=float(std::clamp(now-mark,0.,.166));mark=now;
                if(a.y<2.3f&&a.x> -3.44f&&a.x<1.71f)shut=false;
                phase+=(shut?-1.f:1.f)*dt/1.29f;
                // Open before a runner, a reverse approach or a direct jump.
                if(a.y<2.24f)phase=std::max(phase,std::min((a.x+3.45f)/1.34f,(1.72f-a.x)/1.37f));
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
        float4x4 a[2];
        if(m.number>2)fail("Mixed ironwork instances");
        for(unsigned j=0;j<m.number;++j,++it){
            if(it==parts.end()||it->index!=m.xf+64*j)fail("Ironwork instance not captured");
            a[j]=it->rest;
            float s=side(a[j]);
            float u=ease((phase-(s>0?.054f:0.f))/.946f);
            float q=3.30496924236f+s*(1.57079632679f-u*1.59579632679f);
            float sn=sinf(q),cs=cosf(q);
            a[j].columns[0]={cs,sn,0,0};a[j].columns[1]={-sn,cs,0,0};
        }
        [p setVertexBytes:a length:sizeof(float4x4)*m.number atIndex:1];
        return true;
    }
 };
 static Iron iron;
}
