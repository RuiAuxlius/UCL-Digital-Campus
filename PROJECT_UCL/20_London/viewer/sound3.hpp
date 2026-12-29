#pragma once
// UCL · spatial ambience. The real-time DSP has no file or device access.
// The optional macOS host below constructs an output-only engine on explicit opt-in.
// Define UCL_SOUND3_OFFLINE to build the independent WAV test instead.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <memory>
#include <fstream>
#include <vector>
#include <string>
#ifdef __APPLE__
#include <simd/simd.h>
#endif

namespace ucl_sound3 {
constexpr float rate=48000.f,pi=3.141592653589793f,tau=2.f*pi;
#ifdef __APPLE__
using Vec=simd_float3;
#else
struct Vec {float x,y,z;};
#endif
inline float sat(float x){return std::clamp(x,0.f,1.f);}
inline float mix(float a,float b,float t){return a+(b-a)*t;}
inline float smooth(float x){x=sat(x);return x*x*(3.f-2.f*x);}
inline float decay(float seconds){return std::exp(-1.f/(seconds*rate));}
struct Random {
    uint32_t s;
    float noise(){
        s^=s<<13;s^=s>>17;s^=s<<5;
        return float(s>>8)*(1.f/8388608.f)-1.f;
    }
    float between(float a,float b){return a+(b-a)*(.5f+.5f*noise());}
    int wait(float a,float b){return int(between(a,b)*rate);}
};
struct Stereo {
    float l=0,r=0;
    Stereo& operator+=(Stereo b){l+=b.l;r+=b.r;return *this;}
    Stereo operator*(float gain)const{return {gain*l,gain*r};}
};

enum Param { City,Street,RoadPan,Along,Leaves,Birds,TreePan,River,RiverPan,Room,Quiet,Social,SocialPan,
             Stage,Drizzle,Wet,Flakes,Air,Steps,Riser,WindPan,FlowEnergy,Count };
#include "foley3.hpp"
struct Control {
    std::array<float,Count> value{};
    double feet=0.;
    uint32_t episode=0;
    float master=1.f;
};
// Aural mapping, not a calibrated pressure level. The received vector is
// in scene metres/second, never in lattice units. Use its upwind direction.
inline void thermalWeather(Control& c,Vec look,Vec speed,float sunHeight){
    float h=std::hypot(look.x,look.y);
    float run=std::hypot(speed.x,speed.y);
    float v=std::hypot(run,speed.z);
    auto& t=c.value;
    if(!std::isfinite(v)||v>120.f||t[Room]>.5f)return;
    float gust=v/std::sqrt(16.f+v*v);
    t[Air]*=.04f+2.94f*gust;
    t[Leaves]*=.073f+2.72f*gust;
    t[FlowEnergy]=gust;
    t[WindPan]=-.61f*gust*(speed.x*look.y-speed.y*look.x)/std::max(.001f,h*run);
    t[Birds]*=.047f+.953f*smooth((sunHeight+5.f)/11.f);
}
struct Location {
    Vec previous{};
    bool first=true,flying=false;
    double feet=0.;
    uint32_t episode=0;
    void reset(){first=true;++episode;feet=0.;}
    Control at(bool east,Vec p,Vec forward,float metres,int weather,bool covered,bool airborne){
        auto finite=[](Vec p){return std::isfinite(p.x)&&std::isfinite(p.y)&&std::isfinite(p.z);};
        if(!finite(p)||!finite(forward)){reset();return {};}
        float norm=std::hypot(forward.x,forward.y);
        float rx=norm>.01f?forward.y/norm:1.f,ry=norm>.01f?-forward.x/norm:0.f;
        auto pan=[&](float dx,float dy){
            return std::clamp((dx*rx+dy*ry)/std::sqrt(dx*dx+dy*dy+4.f),-.945f,.945f);
        };
        Control c;auto& v=c.value;
        float open=covered?0.f:1.f;
        float height=smooth((p.z-4.f)/54.f),high=1.f/(1.f+std::max(0.f,p.z-25.f)*.011f);
        float wind=.84f,activity=1.f,birds=1.f;
        switch(weather){
            case 0:v[Wet]=1.f;wind=.64f;break;                          // after rain
            case 1:wind=.69f;birds=1.12f;break;
            case 2:wind=1.33f;birds=.59f;break;
            case 3:wind=.78f;activity=.72f;birds=.38f;break;
            case 4:wind=.48f;activity=.47f;birds=0;break;
            case 5:wind=1.18f;birds=.63f;break;
            case 6:wind=1.05f;birds=.11f;v[Wet]=1.f;v[Drizzle]=1.f;break;
            case 7:wind=.93f;activity=.79f;birds=.33f;break;
            case 8:wind=.66f;activity=.58f;birds=.065f;v[Flakes]=1.f;break;
            default:break;
        }
        auto line=[&](float x,float y,float X,float Y,float width,float gain,bool water=false){
            float u=X-x,w=Y-y,len=std::sqrt(u*u+w*w);
            float t=sat(((p.x-x)*u+(p.y-y)*w)/(len*len));
            float dx=x+u*t-p.x,dy=y+w*t-p.y;
            float g=gain/(1.f+(dx*dx+dy*dy)/(width*width));
            if(water){
                if(g>v[River]){v[River]=g;v[RiverPan]=pan(dx,dy);}
            }else if(g>v[Street]){
                v[Street]=g;v[RoadPan]=pan(dx,dy);v[Along]=(u*rx+w*ry)/len;
            }
        };
        auto grove=[&](float x,float y,float r){
            float dx=x-p.x,dy=y-p.y,t=smooth(1.f-(dx*dx+dy*dy)/(r*r));
            if(t>v[Leaves]){v[Leaves]=t;v[TreePan]=pan(dx,dy);}
        };
        // These are crossfading acoustic regions centred on authored viewing
        // positions, not a second floor plan or a promise of surveyed acoustics.
        auto zone=[&](Param kind,float x,float y,float z,float radius,float floors){
            if(!covered)return;
            float dx=x-p.x,dy=y-p.y;
            float g=smooth(1.27f-(dx*dx+dy*dy)/(radius*radius))*
                    smooth(1.45f-std::abs(p.z-z)/floors);
            if(g>v[kind]){
                v[kind]=g;
                if(kind==Social)v[SocialPan]=pan(dx,dy);
            }
        };
        if(!east){
            line(-158,-73,616,-76,21,1);                  // Gower Street
            line(-165,-140,-130,304,32,1.15f);           // Euston Road
            line(-153,105,74,98,16,.58f);               // Gordon Street
            line(241,-196,245,10,17,.53f);               // Torrington Place
            grove(-25,-39,58);grove(29,-43,53);grove(34,42,32);
            grove(116,123,95);grove(556,255,116);grove(679,462,83);grove(77,-11,25);
            zone(Quiet,0,33,8,34,3.2f);                  // Donaldson
            zone(Quiet,155,-21,7,30,10);                  // Science Library
            zone(Quiet,28,-119,-1,22,3);                  // Cruciform
            zone(Quiet,318,210,8,49,10);                  // Newsam
            zone(Quiet,65,14,1,15,3);                     // Graduate Hub
            zone(Quiet,36,75,9,19,12);                    // Student Centre
            zone(Quiet,261,-26,1.6f,20,3);                // bookshop
            zone(Stage,-2,69,5,17,5);zone(Stage,5,83,-1,10,3);
            zone(Social,0,29,-2,22,3);                    // lower dining hall
            zone(Social,-65,86,12.7f,18,3);
            zone(Social,-98,-45,1.6f,12,3);zone(Social,-96,-58,-2,12,3);
            zone(Social,-83,88,1.7f,9,2);zone(Social,-90,-62,1.6f,9,2.7f);
            zone(Social,-3,88,3.4f,10,2.6f);zone(Social,62,-9,1.7f,11,2.4f);
            zone(Social,410,178,5.5f,15,3);zone(Social,364,230,1.7f,13,2);
            zone(Social,33,63,16.6f,10,2.4f);zone(Social,226,-20,1.7f,11,2.8f);
        }else{
            line(48,-163,190,0,23,.61f);line(-143,-292,48,-163,18,.54f);
            line(118,51,178,180,15,.34f);
            line(-28,108,60,-131,22,1.f,true);            // Waterworks River
            grove(-37,-35,63);grove(48,-69,51);grove(67,46,52);grove(-80,55,98);
            zone(Quiet,-98,-94,11,21,7);zone(Quiet,91,15,6,12,3);
            zone(Stage,87,-25,10,18,5);zone(Stage,-90,-59,8,15,4);
            zone(Social,-71,-116,11,18,3);zone(Social,-51,-80,2,12,3);
        }
        v[Room]=1.f-open;
        v[Quiet]*=1.f-v[Social];
        v[City]=(.08f+.92f*open)*(east?.63f:1.f)*activity*high;
        v[Street]*=high*activity*(.07f+.93f*open)*(1.f-.87f*height);
        v[Birds]=v[Leaves]*birds*open*(1.f-height);
        v[Leaves]*=wind*(1.f-height)*open;
        v[River]*=(.062f+.938f*open)*(1.f-height);
        v[Air]=wind*(.043f+.957f*open)*(1.f+.93f*height);
        v[Steps]=airborne?0.f:1.f;
        float dx=p.x-previous.x,dy=p.y-previous.y,dz=p.z-previous.z;
        bool cut=first||airborne!=flying||dx*dx+dy*dy+dz*dz>2.56f;
        if(cut){feet=0.;++episode;}
        else if(!airborne&&std::isfinite(metres)&&metres>0.f&&metres<=1.45f){
            float stair=smooth(std::abs(dz)/(.028f+metres)*2.2f);
            v[Riser]=smooth(std::abs(dz)/std::max(metres,.00001f)*2.6f);
            feet+=metres/(.722f-.209f*stair);
        }
        previous=p;first=false;flying=airborne;
        c.episode=episode;c.feet=feet;
        return c;
    }
};

// Single producer (main thread), single consumer (audio callback).
// Values are absolute, including gait. If the queue is full the next
// successful update recovers elapsed distance without queuing one-shot jobs.
struct Mailbox {
    static_assert(std::atomic<uint32_t>::is_always_lock_free&&std::atomic<bool>::is_always_lock_free);
    std::array<Control,16> frames{};
    std::atomic<uint32_t> write{0},read{0};
    std::atomic<bool> audible{false};
    std::atomic<uint32_t> fades{0};
    void post(const Control& c){
        uint32_t w=write.load(std::memory_order_relaxed);
        if(w-read.load(std::memory_order_acquire)>=frames.size())return;
        frames[w%frames.size()]=c;write.store(w+1,std::memory_order_release);
    }
    bool latest(Control& c){
        uint32_t r=read.load(std::memory_order_relaxed),w=write.load(std::memory_order_acquire);
        if(r==w)return false;
        c=frames[(w-1)%frames.size()];read.store(w,std::memory_order_release);return true;
    }
};

// Unit-RMS, low-cost filtered noise. Two one-pole responses driven by the
// same white stream give a band. Their covariance fixes the output scale.
struct Band {
    float fast,slow,scale,a=0,b=0;
    Band(float lo,float hi){
        fast=1.f-std::exp(-tau*hi/rate);slow=1.f-std::exp(-tau*lo/rate);
        float power=fast/(2.f-fast)+slow/(2.f-slow)-2.f*fast*slow/(fast+slow-fast*slow);
        scale=std::sqrt(3.f/power);
    }
    float next(float x){a+=fast*(x-a);b+=slow*(x-b);return (a-b)*scale;}
};
struct Drift {
    float v=0,slope=0;
    int remaining=0;
    float next(Random& rng,float a,float b){
        if(--remaining<=0){
            remaining=rng.wait(a,b);slope=(rng.noise()-v)/float(remaining);
        }
        v+=slope;return v;
    }
};
struct Ring {
    float x=0,y=0,c=0,s=0;
    void strike(float frequency,float amplitude,float seconds){
        float w=frequency*tau/rate,g=decay(seconds);
        c=g*std::cos(w);s=g*std::sin(w);x=0;y=amplitude;
    }
    float next(){
        float n=x*c+y*s;
        y=y*c-x*s;x=n;
        if(std::abs(x)+std::abs(y)<1.e-17f)x=y=0;
        return n;
    }
};
// Head-relative delay and shadow: the more distant ear receives a slightly
// darker wave up to 26 samples later. Fractional taps prevent panning clicks.
struct Ears {
    float history[64]{},dark=0;
    unsigned j=0;
    Stereo add(float source,float pan){
        pan=std::clamp(pan,-1.f,1.f);
        float k=std::abs(pan),delay=25.2f*k;
        unsigned n=unsigned(delay);
        history[j]=source;
        float late=mix(history[(j-n)&63u],history[(j-n-1)&63u],delay-n);
        j=(j+1)&63u;dark+=.35f*(late-dark)+1.e-23f;
        float far=mix(late,dark,k*.62f)*std::sqrt(1.f-.83f*k);
        float near=source*std::sqrt(1.f+.83f*k);
        return pan>=0?Stereo{far,near}:Stereo{near,far};
    }
};


// Heel, forefoot, sole shear, then a shorter scuff. Cadence is supplied by
// actual travelled distance. A camera cut resets the stride accumulator.
struct Shoe {
    Ring heel,stone,toe;
    Band grit{950,6100},soft{220,1200};
    int age=-1,land=0;
    float a=0,b=0,heelAmp=0,wet=0,snow=0,cloth=0,side=0,pitch=0;
    float fast=decay(.016f),drag=decay(.036f);
    void trigger(Random& rng,float surface,float water,float flakes,float quiet,float left){
        age=0;land=rng.wait(.056f,.099f);wet=water;snow=flakes;cloth=quiet;
        pitch=rng.between(.89f,1.11f);
        heelAmp=rng.between(.72f,.96f)*(1.f-.29f*quiet-.16f*flakes);
        side=left*rng.between(.14f,.24f);
        heel.strike((104.f+28.f*surface)*pitch,.057f*heelAmp,.026f);
        stone.strike((393.f+113.f*surface)*rng.between(.84f,1.2f),.022f*heelAmp*(1.f-.82f*snow),.010f);
        a=.0124f*heelAmp;b=0;
    }
    Stereo next(float noise){
        if(age<0)return {};
        ++age;
        if(age==land){
            toe.strike(169.f*pitch,.026f*heelAmp,.016f);
            b=.0065f*heelAmp*(1.f+.3f*wet+.37f*snow);
        }
        float scrape=soft.next(noise)*(.61f+.38f*snow)+grit.next(noise)*(.41f+.31f*wet-.32f*cloth);
        float wave=heel.next()+stone.next()+toe.next()+scrape*(a+b);
        a*=fast;b*=drag;
        if(age>int(rate*.33f))age=-1;
        wave*=std::min(1.f,float(age)*.016f);
        return {wave*(1.f-side),wave*(1.f+side)};
    }
};
struct Swell {
    int age=-1,delay=int(.75f*rate);
    float interval=0,sign=1,level=0,phase=0,base=0;
    Band tyre{410,2450},roll{58,320};
    Ears ears;
    Stereo next(Random& rng,float gain,float bearing,float along,float wet){
        if(age<0){
            if(--delay>0)return {};
            age=0;interval=1.f/rng.between(.58f,1.06f)/rate;
            sign=rng.noise()>0.f?1.f:-1.f;level=rng.between(.65f,1.16f);base=rng.between(69.f,112.f);
        }
        float u=age*interval-3.12f;
        float p=u/std::sqrt(1.f+u*u);
        float envelope=sat(3.12f-std::abs(u))/(1.f+u*u);
        float pan=.61f*bearing+sign*p*.86f*along;
        phase+=tau/rate*base*(1.f-.062f*p);
        if(phase>=tau)phase-=tau;
        float noise=roll.next(rng.noise())*.0087f+tyre.next(rng.noise())*(.0029f+.0016f*wet);
        float sound=noise+.0023f*std::sin(phase)+.00059f*std::sin(phase*2.f+.1f);
        ++age;
        if(u>3.12f){age=-1;delay=rng.wait(.75f,6.1f);}
        return ears.add(sound*gain*envelope*level,pan);
    }
};
struct Song {
    int until=int(rate*2.73f),remaining=0,age=-1,limit=0;
    float pan=0,pitch=0,note=0,inverse=0,phase=0,bend=0,amp=0;
    Ears ears;
    Stereo next(Random& rng,float gain,float tree){
        if(age<0){
            if(--until>0)return {};
            if(gain<.011f){until=rng.wait(1.7f,4.41f);return {};}
            if(!remaining){
                remaining=int(rng.between(2.f,4.97f));pitch=rng.between(1790.f,2620.f);
                pan=rng.between(-.37f,.37f);amp=rng.between(.0026f,.0051f);
            }
            --remaining;note=pitch*rng.between(.87f,1.21f);bend=rng.between(0,4.1f);
            age=0;phase=0;limit=rng.wait(.076f,.193f);inverse=1.f/float(limit);
        }
        float u=age*inverse,t=float(age)/rate;
        float env=std::sin(pi*u);env*=env*(.881f+.108f*std::sin(93.f*t));
        float f=note*(1.f+.149f*std::sin(u*4.73f+bend)+.026f*std::sin(t*111.f)-.089f*u);
        phase+=tau*f/rate;if(phase>tau)phase-=tau;
        float song=std::sin(phase)+.135f*std::sin(phase*2.f+.41f)+.021f*rng.noise();
        if(++age>=limit){until=remaining?rng.wait(.042f,.123f):rng.wait(8.9f,25.f);age=-1;}
        return ears.add(song*amp*gain*env,tree*.74f+pan);
    }
};
struct Droplets {
    struct Note {
        Ring mode;float pan=0;
        int left=0;
    };
    std::array<Note,6> notes{};
    int wait=7200;
    unsigned current=0;
    Stereo next(Random& rng,float rain,float wet,float roof){
        if(--wait<=0){
            float intensity=.035f+rain;
            wait=int(float(rng.wait(.014f,.096f))/intensity);
            auto& n=notes[current++%notes.size()];
            float pitch=rng.between(850.f,3310.f);
            float level=(.37f+.63f*rain)*wet*(1.f-.84f*roof)*rng.between(.00091f,.0041f);
            n.mode.strike(pitch,level,rng.between(.0027f,.0091f));
            n.left=int(.053f*rate);n.pan=rng.between(-.93f,.93f);
        }
        Stereo s;
        for(auto& n:notes)if(n.left>0){
            --n.left;float m=n.mode.next();
            s.l+=m*(1.f-n.pan);s.r+=m*(1.f+n.pan);
        }
        return s;
    }
};
struct Activity {
    Ring bell,lip;
    Band paper{1780,7240},low{131,590},high{421,1280};
    Drift swell,voice;
    int cupWait=int(3.9f*rate),paperWait=int(4.4f*rate),age=-1;
    float phase=0;
    Ears seats;
    Stereo next(Random& rng,float gathering,float study,float pan){
        // Filtered fluctuating energy only; there are no words or recordings.
        float soft=.73f+.18f*swell.next(rng,.32f,1.71f)+.137f*voice.next(rng,.071f,.209f);
        float sound=(low.next(rng.noise())*.0028f+high.next(rng.noise())*.00154f)*soft*gathering;
        if(--cupWait<=0){
            cupWait=rng.wait(9.f,29.f);
            float f=rng.between(1280.f,2280.f);
            bell.strike(f,.0038f*gathering,.075f);lip.strike(f*1.537f,.00192f*gathering,.042f);
        }
        sound+=bell.next()+lip.next();
        if(--paperWait<=0){
            paperWait=rng.wait(11.f,34.f);age=0;phase=rng.between(-pi,pi);
        }
        if(age>=0){
            float t=float(age)/rate;
            float hull=sat(27.f*t)*sat((.52f-t)*5.8f);
            float crinkle=.41f+.30f*std::sin(21.f*t+phase)+.12f*std::sin(67.f*t);
            sound+=paper.next(rng.noise())*hull*crinkle*.00287f*study;
            if(++age>=int(.52f*rate))age=-1;
        }
        return seats.add(sound,pan*.73f);
    }
};
// Four damped, mutually decorrelated delay lines. The normalized Hadamard
// feedback stays passive even in the most reverberant hall.
template<unsigned N> struct Delay {
    float samples[N]{},dark=0;
    unsigned p=0;
    float tap()const{return samples[p];}
    void send(float v){
        dark+=.387f*(v-dark)+1.e-23f;
        samples[p]=dark;
        if(++p==N)p=0;
    }
};
struct Reflections {
    Delay<1399> a;Delay<1867> b;Delay<2347> c;Delay<2917> d;
    Stereo next(float x,float room,float study,float hall){
        float p=a.tap(),q=b.tap(),u=c.tap(),v=d.tap();
        float gain=.5f*(.207f+room*(.348f-.169f*study+.16f*hall));
        a.send(x+gain*(p+q+u+v)); b.send(.81f*x+gain*(p-q+u-v));
        c.send(-.63f*x+gain*(p+q-u-v));d.send(.56f*x+gain*(p-q-u+v));
        float amount=(.048f+.099f*room+.037f*hall)*(1.f-.56f*study);
        return {(p+.64f*u+.22f*v)*amount,(q-.53f*u+.34f*v)*amount};
    }
};
struct Output {
    float last=0,dc=0;
    float next(float x){
        float y=x-last+.9972f*dc;
        last=x;dc=y;
        return y/(1.f+1.95f*std::abs(y));
    }
};


#include "hinge_tone.hpp"
class Engine {
    bool gateLive=false,barLive=false;
    Random noise{0x3e1fd871u},events{0x90b0ba05u};
    Control target;
    std::array<float,Count> p{};
    float master=0.f,trim=1.48f;
    bool first=true;
    double nextStep=.53;
    unsigned hold=0,footCount=0;
    std::array<Shoe,2> feet;
    Soundwalk foley;
    Band deep{41,364},traffic{163,1107},edge{237,1109},wind{103,883},crown{700,4380};
    Band eddy{58,304};
    Band rainA{641,6230},rainB{842,5649},room{82,317},ducts{341,1097};
    Band water{223,1968},ripples{801,3340};
    Drift rush,gust,branch,wash,waves;
    Ears road,leaves,bank;
    Swell passing;
    Song birds;
    Droplets weather;
    Activity people;
    Reflections space;
    Output left,right;
    void accept(const Control& c){
        if(first||c.episode!=target.episode){
            nextStep=c.feet+.52;hold=0;
            if(first)p=c.value;
        }else if(c.feet>=nextStep){
            if(!hold&&c.value[Steps]>.5f){
                float exposed=1.f-p[Room];
                feet[footCount%2].trigger(events,p[Room],p[Wet]*exposed,p[Flakes]*exposed,
                                  sat(p[Quiet]+p[Stage]*.38f),footCount%2?1.f:-1.f);
                foley.step(p,footCount);
                ++footCount;hold=unsigned(.168f*rate);
            }
            nextStep=std::max(nextStep+events.between(.954f,1.048f),c.feet+.21);
        }
        target=c;first=false;
    }
    Stereo sample(){
        for(int k=0;k<Count;k++){
            float alpha=k==RoadPan||k==TreePan||k==RiverPan||k==SocialPan||k==Along?.00055f:.00012f;
            p[k]+=(target.value[k]-p[k])*alpha;
        }
        if(hold)--hold;
        float shut=p[Room],out=1.f-shut;
        float n1=noise.noise(),n2=noise.noise(),n3=noise.noise(),n4=noise.noise();
        float air=1.f+.201f*gust.next(events,1.23f,4.35f);
        float street=1.f+.214f*rush.next(events,1.39f,5.47f);
        float waterLevel=.78f+.221f*waves.next(events,.43f,1.59f);
        float rustle=.84f+.292f*branch.next(events,.196f,.77f);
        float inside=1.f-.49f*p[Quiet]-.26f*p[Stage];
        float city=deep.next(n1)*(.00183f*p[City]+.0039f*p[Street])*street;
        float windSound=wind.next(n2)*(.00168f*p[Air]*air);
        float mid=windSound+room.next(n3)*(.00182f*shut*inside);
        mid+=ducts.next(n4)*(.00061f*inside)*shut;
        float diffuse=edge.next(noise.noise())*(.00062f*p[Air]+.00053f*p[City]+.00026f*shut*inside);
        diffuse+=windSound*p[WindPan];
        Stereo bed{city+mid-diffuse,city+mid+diffuse};
        bed+=road.add(traffic.next(noise.noise())*.00268f*p[Street]*street,p[RoadPan]*.84f);
        bed+=passing.next(events,p[Street],p[RoadPan],p[Along],p[Wet]);
        bed+=leaves.add(crown.next(n3)*.00156f*p[Leaves]*air*rustle,p[TreePan]*.59f);
        bed+=bank.add((water.next(n4)*.00267f+ripples.next(n2)*.00128f)*p[River]*waterLevel,p[RiverPan]*.71f);
        if(foley.bank){bed=bed*(.31f+.219f*shut+.061f*p[Wet]+.221f*p[Flakes]);bed+=foley.landscape(p);}
        // Low, directional component of moving air near the listener.
        // Reuse the existing noise stream. No change to non-field movies.
        float pulse=eddy.next(n2)*(.00241f*p[FlowEnergy]*air);
        bed.l+=pulse*(1.f-p[WindPan]);bed.r+=pulse*(1.f+p[WindPan]);
        float rain=p[Drizzle]*(.13f+.87f*out)*(.00543f+.00099f*wash.next(events,.82f,2.4f));
        bed.l+=rain*rainA.next(noise.noise());bed.r+=rain*rainB.next(noise.noise());
        Stereo local=weather.next(events,p[Drizzle],p[Wet],shut);
        local+=birds.next(events,p[Birds],p[TreePan])*(foley.bank?.14f:1.f);
        local+=people.next(events,p[Social],p[Quiet],p[SocialPan]);
        Stereo shoe=feet[0].next(n1);shoe+=feet[1].next(n2);
        if(foley.bank){
            // Keep a soft edge of water / snow on top of the recorded strike.
            shoe=shoe*(.021f+.027f*p[Wet]+.143f*p[Flakes]);shoe+=foley.padding();
        }
        local+=shoe*p[Steps];
        if(featureMix)bed=bed*.566f;
        if(gateLive)local+=gate.next()*(featureMix?2.23f:1.f);
        if(barLive)local+=bars.next()*(featureMix?1.38f:1.f);
        auto tail=space.next(.5f*(local.l+local.r),shut,p[Quiet],p[Stage]);
        bed+=local;bed+=tail;
        return bed;
    }
public:
    Mailbox box;
    GateTone gate,bars{true};
    bool featureMix=false;
    bool loadSoundwalk(const std::string& path,int seed=0){return foley.load(path,seed);}
    // Offline films normalise during mastering. Use a separately limited
    // audition level for live listening, set just once before graph start.
    void auditorium(){trim=1.48f*(foley.bank?3.85f:1.86f);}
    unsigned steps()const{return footCount;}
    // One callback, no heap activity, blocking, Objective-C messages or I/O.
    bool render(float* l,float* r,uint32_t count,unsigned stride=1)noexcept{
        Control c;
        gateLive=gate.receive();barLive=bars.receive();
        if(box.latest(c))accept(c);
        bool enabled=box.audible.load(std::memory_order_acquire);
        float desired=!enabled||first?0.f:target.master;
        if(desired==0.f&&master<.000008f){
            master=0;
            for(uint32_t j=0;j<count;j++){l[j*stride]=0.f;r[j*stride]=0.f;}
            return true;
        }
        float alpha=desired>master?.00054f:.0021f;
        for(uint32_t i=0;i<count;i++){
            master+=(desired-master)*alpha;
            auto s=sample();
            l[stride*i]=master*left.next(trim*s.l);
            r[stride*i]=master*right.next(trim*s.r);
        }
        return false;
    }
};
} // namespace ucl_sound3

#if defined(__OBJC__) && !defined(UCL_SOUND3_OFFLINE)
#import <AVFoundation/AVFoundation.h>

// The host owns this object on its main thread. Default-constructed and muted,
// it owns no audio graph, output stream or DSP. A first explicit toggle builds
// an AVAudioSourceNode -> main mixer graph. There is no input node or capture.
class CampusSound3 {
    AVAudioEngine *engine_=nil;
    AVAudioSourceNode *node_=nil;
    std::shared_ptr<ucl_sound3::Engine> dsp_;
    ucl_sound3::Location location_;
    ucl_sound3::Control last_;
    bool east_=false,enabled_=false,paused_=false;
    float volume_=1.f;
    void create(){
        if(engine_)return;
        dsp_=std::make_shared<ucl_sound3::Engine>();
        NSString *bankPath=[NSBundle.mainBundle pathForResource:@"Soundwalk" ofType:@"ucl"];
        if(bankPath)dsp_->loadSoundwalk(bankPath.fileSystemRepresentation,east_?73:11);
        dsp_->auditorium();
        auto state=dsp_;
        auto *fmt=[[AVAudioFormat alloc] initStandardFormatWithSampleRate:48000. channels:2];
        engine_=[[AVAudioEngine alloc]init];
        node_=[[AVAudioSourceNode alloc] initWithFormat:fmt renderBlock:
            ^OSStatus(BOOL* silent,const AudioTimeStamp*,AVAudioFrameCount n,AudioBufferList *out){
                bool zero=true;
                if(out->mNumberBuffers==2&&out->mBuffers[0].mData&&out->mBuffers[1].mData&&
                    out->mBuffers[0].mDataByteSize>=n*4&&out->mBuffers[1].mDataByteSize>=n*4){
                    zero=state->render(static_cast<float*>(out->mBuffers[0].mData),
                                       static_cast<float*>(out->mBuffers[1].mData),n);
                }else if(out->mNumberBuffers==1&&out->mBuffers[0].mNumberChannels==2&&
                         out->mBuffers[0].mData&&out->mBuffers[0].mDataByteSize>=n*8){
                    auto *p=static_cast<float*>(out->mBuffers[0].mData);
                    zero=state->render(p,p+1,n,2);
                }else{
                    for(UInt32 j=0;j<out->mNumberBuffers;++j)
                        if(out->mBuffers[j].mData)std::memset(out->mBuffers[j].mData,0,out->mBuffers[j].mDataByteSize);
                }
                if(silent)*silent=zero;
                return noErr;
            }];
        [engine_ attachNode:node_];
        [engine_ connect:node_ to:engine_.mainMixerNode format:fmt];
    }
    void fade(){
        if(!dsp_||!engine_)return;
        dsp_->box.audible.store(false,std::memory_order_release);
        dsp_->auditorium();
        auto state=dsp_;
        uint32_t ticket=state->box.fades.fetch_add(1,std::memory_order_relaxed)+1;
        __weak AVAudioEngine *weak=engine_;
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW,145*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
            AVAudioEngine *engine=weak;
            if(engine&&ticket==state->box.fades.load(std::memory_order_relaxed)&&
               !state->box.audible.load(std::memory_order_acquire))[engine pause];
        });
    }
    bool begin(){
        @try {
            create();
            if(!dsp_||!engine_||!node_)return false;
            last_.episode=++location_.episode;
            dsp_->box.post(last_);
            if(!engine_.isRunning){
                NSError *error=nil;
                [engine_ prepare];
                if(![engine_ startAndReturnError:&error])return false;
            }
            dsp_->box.audible.store(true,std::memory_order_release);
            return true;
        } @catch(NSException *exception){
            return false;
        }
    }
public:
    CampusSound3()=default;
    CampusSound3(const CampusSound3&)=delete;
    CampusSound3& operator=(const CampusSound3&)=delete;
    ~CampusSound3(){stop();}
    void gate(float pose,simd_float3 ear,simd_float3 f,float metal=-1.f){
        if(dsp_&&enabled_&&!paused_)dsp_->bars.locate(east_?-1.f:metal,ear,f);
        if(dsp_&&enabled_&&!paused_)dsp_->gate.locate(east_?-1.f:pose,ear,f);
    }
    void campus(bool east){
        if(east_==east)return;
        east_=east;location_.reset();
    }
    bool enabled()const{return enabled_;}
    void volume(float gain){
        if(std::isfinite(gain))volume_=std::clamp(gain,0.f,1.6f);
        last_.master=volume_;
    }
    void update(simd_float3 eye,simd_float3 forward,float walkedMetres,int weather,bool covered,bool flying=false,
                simd_float4 localAir=simd_float4{0,0,0,-1},float solarAltitude=35.f){
        last_=location_.at(east_,eye,forward,walkedMetres,weather,covered,flying);
        if(localAir.w>=0.f)ucl_sound3::thermalWeather(last_,forward,localAir.xyz,solarAltitude);
        last_.master=volume_;
        if(enabled_&&!paused_&&dsp_)dsp_->box.post(last_);
    }
    bool toggle(){
        if(enabled_){enabled_=false;fade();return false;}
        enabled_=true;
        if(!paused_&&!begin())stop();
        return enabled_;
    }
    void pause(bool value){
        if(value==paused_)return;
        paused_=value;location_.reset();
        if(value)fade();
        else if(enabled_&&!begin())stop();
    }
    void stop(){
        enabled_=false;
        if(dsp_)dsp_->box.audible.store(false,std::memory_order_release);
        if(engine_)[engine_ stop];
        node_=nil;engine_=nil;dsp_.reset();location_.reset();
    }
};
#endif


#ifdef UCL_SOUND3_OFFLINE
// No Apple audio framework is included in this translation unit. The harness
// calls the same callback directly and writes a deterministic test waveform.
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <stdexcept>
#include <vector>
namespace ucl_sound3 {
inline double db(double x){return 20.*std::log10(std::max(1.e-12,x));}
inline void require(bool condition,const char* text){if(!condition)throw std::runtime_error(text);}
struct Stats {
    double peak=0,sq=0,sum=0,side=0,step=0,corr=0,lsq=0,rsq=0;
    float a=0,b=0;
    unsigned n=0;
    void take(float l,float r){
        require(std::isfinite(l)&&std::isfinite(r),"Nonfinite audio");
        peak=std::max({peak,double(std::abs(l)),double(std::abs(r))});
        if(n)step=std::max({step,double(std::abs(l-a)),double(std::abs(r-b))});
        a=l;b=r;++n;sq+=l*l+r*r;sum+=l+r;side+=(l-r)*(l-r);corr+=l*r;lsq+=l*l;rsq+=r*r;
    }
    double rms()const{return std::sqrt(sq/(2.*std::max(1u,n)));}
    double balance()const{return sq<1.e-15?0.:.5*db(rsq/std::max(1.e-15,lsq));}
    void report(const char* label,unsigned shoes)const{
        std::printf("%-19s  rms %+5.1f   peak %+5.1f   DC %.2g   R/L %+5.2f   stereo %.3f   steps %u\n",
            label,db(rms()),db(peak),sum/(2.*n),balance(),corr/std::sqrt(std::max(1.e-20,lsq*rsq)),shoes);
    }
};
struct Wav {
    std::ofstream f;
    uint32_t frames=0;
    void u32(uint32_t x){f.write(reinterpret_cast<const char*>(&x),4);}
    void u16(uint16_t x){f.write(reinterpret_cast<const char*>(&x),2);}
    explicit Wav(const char* name):f(name,std::ios::binary|std::ios::trunc){
        f.exceptions(std::ios::badbit|std::ios::failbit);
        f.write("RIFF",4);u32(0);f.write("WAVEfmt ",8);u32(16);
        u16(1);u16(2);u32(uint32_t(rate));u32(uint32_t(rate)*4);u16(4);u16(16);
        f.write("data",4);u32(0);
    }
    void write(float l,float r){
        auto sample=[](float v){return uint16_t(int16_t(std::lround(std::clamp(v,-1.f,1.f)*32767.f)));};
        u16(sample(l));u16(sample(r));++frames;
    }
    void finish(){f.seekp(4);u32(36+frames*4);f.seekp(40);u32(frames*4);f.close();}
};
inline Stats measure(bool east,Vec position,Vec facing,int weather,bool room,bool flight,
                     float speed,unsigned seconds,unsigned& steps,bool cut=false){
    auto dsp=std::make_unique<Engine>();
    Location location;Stats s;
    dsp->box.audible.store(true);
    float pair[1600];
    for(unsigned i=0;i<60*seconds;i++){
        if(cut&&i%12==0)position.x+=37.f;
        float d=speed/60.f;position.y+=d;
        dsp->box.post(location.at(east,position,facing,d,weather,room,flight));
        dsp->render(pair,pair+1,800,2);
        if(i>=30)for(int j=0;j<800;j++)s.take(pair[2*j],pair[2*j+1]);
    }
    steps=dsp->steps();return s;
}
inline void validations(){
    unsigned steps=0;
    Vec gower{0,-67,1.62f},north{1,0,0},south{-1,0,0},study{0,33,8.2f},pub{-65,86,12.7f};
    auto right=measure(false,gower,north,1,false,false,0,7,steps);
    auto left=measure(false,gower,south,1,false,false,0,7,steps);
    auto reading=measure(false,study,north,1,true,false,0,7,steps);
    auto evening=measure(false,pub,north,4,true,false,0,7,steps);
    auto rain=measure(false,gower,north,6,false,false,0,7,steps);
    auto shelter=measure(false,gower,north,6,true,false,0,7,steps);
    right.report("Gower • right",0);left.report("Gower • left",0);
    reading.report("Donaldson",0);evening.report("Phineas",0);
    rain.report("Open rain",0);shelter.report("Sheltered rain",0);
    require(right.balance()>.65&&left.balance()<-.65,"Facing should swap the street side");
    require(reading.rms()<evening.rms()*.72&&reading.rms()<right.rms()*.6,"Room contrast lost");
    require(rain.rms()>shelter.rms()*1.69&&rain.rms()>right.rms(),"Rain contrast lost");
    auto walk=measure(false,gower,north,0,false,false,1.52f,8,steps);
    walk.report("Walk",steps);
    require(steps>=15&&steps<=18,"Invalid gait or doubled footfalls");
    auto fly=measure(false,gower,north,0,false,true,3.6f,4,steps);
    require(steps==0&&fly.peak<walk.peak,"Footsteps during flight");
    measure(false,gower,north,0,false,false,0,3,steps,true);
    require(!steps,"Footsteps caused by cuts");
    for(int k=0;k<9;k++){
        auto s=measure(false,Vec{0,-32,1.62f},north,k,false,false,0,2,steps);
        require(s.rms()>.00018&&s.rms()<.025&&s.peak<.17,"Weather out of range");
    }
    // With no audio consumer the bounded queue drops intermediate positions.
    // Absolute stride position on the next update must restore synchrony.
    Mailbox q;
    for(unsigned k=0;k<64;k++){Control c;c.feet=k;q.post(c);}
    Control read;require(q.latest(read)&&read.feet==15.,"Queue upper bound");
    Control c;c.feet=64;q.post(c);require(q.latest(read)&&read.feet==64.,"Queue recovery");
}

inline void record(const char* name){
    Wav wav(name);
    auto engine=std::make_unique<Engine>();Location position;
    Stats all;
    float l[800],r[800];
    constexpr Vec forward{0,1,0};
    auto take=[&](const char *title,int seconds,Vec from,Vec to,int weather,bool room,bool eastern,
                 bool flying,bool audible,bool walking,bool turn=false){
        Stats section;
        unsigned before=engine->steps();
        engine->box.audible.store(audible);
        int frames=seconds*60;
        float step=std::hypot(to.x-from.x,to.y-from.y)/frames;
        for(int j=0;j<frames;++j){
            float u=float(j)/frames;
            Vec face=turn?Vec{std::cos(pi*u),std::sin(pi*u),0}:forward;
            Vec eye{mix(from.x,to.x,u),mix(from.y,to.y,u),mix(from.z,to.z,u)};
            engine->box.post(position.at(eastern,eye,face,walking?step:0.f,weather,room,flying));
            engine->render(l,r,800);
            for(int n=0;n<800;n++){
                section.take(l[n],r[n]);all.take(l[n],r[n]);wav.write(l[n],r[n]);
                if(!audible&&j>14)require(l[n]==0.f&&r[n]==0.f,"Muted output not silent");
            }
        }
        section.report(title,engine->steps()-before);
        if(!walking||flying)require(engine->steps()==before,"Unexpected stride");
    };
    Vec entrance{0,-67.f,1.63f},bench{-19,-41,1.63f},table{0,33,8.18f},pub{-65,86,12.7f};
    take("Start muted",1,entrance,entrance,0,false,false,false,false,false);
    take("Gower • turn",7,entrance,entrance,0,false,false,false,true,false,true);
    take("Gate to lawn",8,entrance,Vec{0,-54,1.63f},0,false,false,false,true,true);
    take("London planes",9,bench,bench,1,false,false,false,true,false,true);
    take("Rain on stone",6,bench,Vec{-19,-33,1.63f},6,false,false,false,true,true);
    take("Inside cloister",6,Vec{0,13,2.36f},Vec{0,22,2.36f},6,true,false,false,true,true);
    take("Donaldson",7,table,table,1,true,false,false,true,false);
    take("Phineas",6,pub,pub,4,true,false,false,true,false);
    take("Theatre",5,Vec{-7,69,4.2f},Vec{1,69,4.2f},3,true,false,false,true,true);
    take("Winter",5,Vec{34,44,2.1f},Vec{34,37,2.1f},8,false,false,false,true,true);
    take("Waterworks River",7,Vec{10,1,1.61f},Vec{16,-6,1.61f},1,false,true,false,true,true,true);
    take("Flight",4,Vec{16,-6,1.61f},Vec{-32,-29,20.61f},5,false,true,true,true,false);
    take("Fade out",1,table,table,0,true,false,false,false,false);
    wav.finish();all.report("Overall",engine->steps());
    require(all.peak<.28&&all.rms()<.025&&all.rms()>.0007&&std::abs(all.sum/(2.*all.n))<.00005,
            "Unexpected audio headroom");
    std::printf("Stereo 48 kHz • %u frames • largest single sample change %.4f\n",wav.frames,all.step);
}
} // namespace ucl_sound3
int main(int argc,char** argv){
    try{
        if(argc!=2){std::fprintf(stderr,"Usage: sound3-test OUT.wav\n");return 2;}
        auto start=std::chrono::steady_clock::now();
        ucl_sound3::validations();ucl_sound3::record(argv[1]);
        std::printf("Checks and bounce: %.2f seconds\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
        return 0;
    }catch(const std::exception& e){std::fprintf(stderr,"sound3: %s\n",e.what());return 1;}
}
#endif

