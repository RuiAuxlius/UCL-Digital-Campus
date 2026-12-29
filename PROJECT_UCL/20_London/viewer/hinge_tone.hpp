#pragma once
// Included inside ucl_sound3. Two panel resonances, a pair of displaced
// journal bearings and the stop. All excitation comes from hinge travel.
// The window sends just one 32-bit pose. No file, timer or lock in the callback.
struct GateTone {
    static_assert(std::atomic<uint32_t>::is_always_lock_free);
    static constexpr uint32_t away=0xffffffffu;
    std::atomic<uint32_t> cue{away};
    struct Panel {
        bool grille=false;
        Ring low,mid,iron,seat;
        Ring plate[5],pin[3];
        float rub=0.f,grit=0.f,contact=0.f,metal=0.f;
        int rebound=0;
        void knock(float amount,Random& gen){
            // Short noisy energy transfer into the plate, stop and fasteners.
            contact=.00255f*amount;metal=.00427f*amount;grit=.0013f*amount;
            static constexpr float mode[5]={192,343,634,1265,2862};
            for(int i=0;i<5;++i){
                plate[i].strike((grille?1.42f:1.f)*mode[i]*gen.between(.927f,1.069f),0.f,
                                grille?.029f+.046f/(i+1):.008f+.012f/(i+1));
            }
        }
        static float drive(Ring& r,float a){r.y+=a;return r.next();}
        Band bearing{187,827},friction{410,2717};
        float last=-1.f,drag=0.f,pulse=0.f;
        unsigned clicks=0;
        void reset(){last=-1.f;drag=pulse=0.f;clicks=0;low=mid=iron=seat=Ring{};for(auto& f:plate)f=Ring{};for(auto& f:pin)f=Ring{};
            pin[0].strike(473.f,0,.041f);pin[1].strike(767.f,0,.029f);pin[2].strike(341.f,0,.024f);
            contact=grit=metal=rub=0;rebound=0;bearing.a=bearing.b=friction.a=friction.b=0;}
        float next(float t,int side,Random& gen){
            t=sat((t-(side?.054f:0.f))/.946f);
            if(last<0)last=t;
            // Two modes of the latch plate and low timber at the jamb.
            if((t>.018f&&last<=.018f)||(t<.982f&&last>=.982f)){
                knock(.76f,gen);rebound=gen.wait(.023f,.043f);
                mid.strike(side?287:346,.00067f,.016f);pulse=.00036f;
            }
            if((t>=.994f&&last<.994f)||(t<=.006f&&last>.006f)){
                float a=t<.5f?1.f:.563f;
                knock(1.21f*a,gen);rebound=gen.wait(.041f,.054f);
                low.strike(grille?(side?194:173):(side?94:82),(grille?.00156f:.00319f)*a,.049f);
                mid.strike(side?147:178,.00178f*a,.033f);
                seat.strike(grille?(side?934:1117):(side?657:741),(grille?.00153f:.00049f)*a,grille?.119f:.021f);
                pulse=.00114f*a;
            }
            // d(6x^5-15x^4+10x^3)/dx. Angular rate drives stick-slip.
            float q=t*(1.f-t);
            float v=std::min(1.6f,std::abs(t-last)*rate)*30.f*q*q;
            last=t;drag+=.0015f*(v-drag);
            if(!clicks&&drag>.231f){
                // The asperities on the pin follow angle as well as speed.
                float hz=(side?438.f:384.f)+119.f*q+6.f*gen.noise();
                iron.strike(hz,.00015f*drag*(.61f+.39f*gen.noise()),.014f);
                rub=gen.between(.21f,1.49f);grit+=.000411f*drag*rub;
                clicks=unsigned(gen.wait(.009f,.064f));
            }
            if(clicks)--clicks;
            if(rebound>0&&--rebound==0)knock(.251f,gen);
            pulse*=.9954f;contact*=.99411f;metal*=.9874f;grit*=.9979f;
            float u=gen.noise(),n=metal*u+contact*gen.noise();
            float mode=0.f;
            for(auto& a:plate)mode+=drive(a,n*.0813f);
            float x=drag*rub;
            float edge=side?.33f:.58f;
            float y=x*std::max(.035f,1.f-std::abs(t-edge)*5.38f);
            float scrape=drive(pin[0],gen.noise()*y*.000078f)+drive(pin[1],gen.noise()*y*.000029f)+drive(pin[2],gen.noise()*x*.000032f);
            return mode+scrape+low.next()+mid.next()+iron.next()+seat.next()+
                bearing.next(u)*(.00018f*x+grit)+friction.next(gen.noise())*(.000061f*x+pulse)+n*.94f;
        }
    };
    Panel leaf[2];
    Random noise{0x46463348u};
    float t=-1.f,end=0.f,pan=0.f,gain=0.f;
    unsigned ring=0;
    bool wrought=false;
    explicit GateTone(bool isIron=false):wrought(isIron){
        for(auto& p:leaf)p.grille=isIron;
    }
    void locate(float phase,Vec p,Vec f){
        float x=(wrought?236.57639f:74.97f)-p.x,y=(wrought?-6.98577f:-64.92f)-p.y;
        if(phase<0.f||x*x+y*y>320.f||p.z>6.f){cue.store(away,std::memory_order_relaxed);return;}
        float d=std::sqrt(x*x+y*y+.64f);
        float offset=(x*f.y-y*f.x)/d;
        uint32_t l=uint32_t(sat((wrought?6.67f:3.7f)/(1.2f+d))*255.f);
        uint32_t b=uint32_t(sat(.5f+.5f*offset)*254.f);
        cue.store((b<<24)|(l<<16)|uint32_t(sat(phase)*65535.f+.5f),std::memory_order_relaxed);
    }
    bool receive(){
        uint32_t v=cue.load(std::memory_order_relaxed);
        if(v==away){t=-1.f;ring=0;return false;}
        float x=(v&65535u)/65535.f;
        if(t<0.f||std::abs(t-x)>.4f){
            for(auto& a:leaf)a.reset();
            t=end=x;ring=0;return false;
        }
        if(x!=end)ring=unsigned(.96f*rate);
        end=x;pan=((v>>24)/127.f-1.f)*.76f;
        gain=((v>>16)&255u)/255.f;
        return ring>0;
    }
    Stereo next(){
        if(!ring)return {};
        --ring;
        // Bounded slew prevents variations of the monitor or audio buffer
        // refresh interval from turning into noise in the hinge.
        t+=std::clamp(end-t,-1.33f/rate,1.33f/rate);
        float a=leaf[0].next(t,0,noise),b=leaf[1].next(t,1,noise);
        return Stereo{(a*.97f+b*.72f)*(1-pan),(a*.72f+b*.97f)*(1+pan)}*gain;
    }
};
