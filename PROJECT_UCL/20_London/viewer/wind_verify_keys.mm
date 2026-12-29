// CPU-only keyboard and clock checks. Reuse the native parser and its dry suite.
// Including this file does not run the synthetic GPU path or start a viewer.
#include "climate3.hpp"
#define main standaloneClimateCheck
#include "climate3_test.mm"
#undef main

int main(){@autoreleasepool {
    try {
        dry();
        Overlay app;
        require(!app.key(38,false),"J captured while the climate layer is off");
        require(app.key(8,false)&&app.opts.layer==Wind,"C → Wind");
        app.dirty=app.restart=false; // simulate a prepared layer without creating the device
        for(int direction:{1,-1}){
            constexpr int rates[]={0,15,60,120};
            for(int i=1;i<=4;++i){
                require(app.key(38,direction<0)&&app.dirty&&!app.restart,"J must not re-prime the field");
                require(app.opts.sunSeconds==rates[(4+direction*i)%4],"Incorrect J cycle");
                app.dirty=false;
            }
        }
        require(app.key(38,false)&&app.key(8,false)&&app.opts.layer==Temperature&&
                app.opts.sunSeconds==15&&!app.restart,"C changed the running clock or reset the field");
        app.view(true,false,640.f);
        require(app.pause&&!app.hud&&app.opts.sunSeconds==15,"Pause/HUD state");
        app.view(false,true,640.f);
        require(!app.pause&&app.hud,"Resume");
        app.opts.input.from=351;
        require(app.key(47,false)&&app.opts.input.from==6&&app.restart,"Heading did not wrap or re-prime");
        app.restart=false;
        require(app.key(43,false)&&app.opts.input.from==351&&app.restart,"Reverse heading");
        app.restart=false;
        app.opts.input.utc=23.875f;
        require(app.key(24,true)&&app.opts.input.utc==.125f&&app.restart,"UTC did not wrap at midnight");
        require(app.key(27,true)&&app.opts.input.utc==23.875f,"UTC reverse");
        app.restart=false;
        auto initial=app.opts.input.cloud;
        require(app.key(31,false)&&app.restart&&app.opts.input.cloud!=initial,"Cloud forcing did not restart");
        require(app.key(31,true)&&app.opts.input.cloud==initial,"Cloud reverse");
        require(!app.key(16,false)&&!app.requested(),"Y should return to ordinary daylight");
        for(int seconds:{0,15,60,120,240}){
            auto o=Options::parse(@{@"climate":@{@"mode":@"wind",@"sunSeconds":@(seconds)}},false);
            require(o.sunSeconds==seconds,"Unable to retain a clock rate");
        }
        for(int seconds:{-15,1,14,61,255}){
            bool rejected=false;
            try{Options::parse(@{@"climate":@{@"mode":@"wind",@"sunSeconds":@(seconds)}},false);}
            catch(const std::exception&){rejected=true;}
            require(rejected,"Accepted unsupported solar step");
        }
        UCL::ForcingClock clock;
        UCL::Inputs a;
        a.year=2024;a.day=366;a.utc=23.5f;a.meteoDNI=520.f;a.meteoDHI=81.f;
        clock.sync(a);
        for(int i=0;i<120;i++)clock.advance(a,15.);
        require(a.utc==0&&a.day==1&&a.year==2025&&a.meteoDNI<0&&a.meteoDHI<0,
                "Rollover or snapshot irradiance invalidation");
        std::cerr<<"Wind controls • J / Shift-J, C B T Y O, wind and UTC, pause, leap-year rollover OK\n";
    }catch(const std::exception& ex){std::cerr<<"FAIL "<<ex.what()<<"\n";return 1;}
    return 0;
}}
