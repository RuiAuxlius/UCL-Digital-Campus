// Window statistics. Display acknowledgments arrive on a Metal callback queue.
// Access only scalar timestamps. Rejected drawables and paused intervals must
// never contribute fictitious screen presentations. No file or network I/O.
#pragma once
#include <array>
#include <atomic>
#include <algorithm>
#include <cmath>
#include <memory>
#include <mutex>
#include <cstdint>
struct Refresh3 {
    struct Reading {
        double screen=0.,slow=0.,gpu=0.;
        int shown=0,completed=0;
    };
private:
    static constexpr size_t limit=320;
    static constexpr double horizon=2.;
    struct Sample {double when=0.,cost=0.;};
    std::array<double,limit> screen{};
    std::array<Sample,limit> work{};
    std::mutex gate;
    size_t ns=0,ng=0;
    std::atomic<uint64_t> epoch{0};
public:
    // Main thread only. A transition invalidates unretired callback tickets.
    void show(bool live) {
        auto e=epoch.load(std::memory_order_relaxed);
        if(bool(e&1)==live)return;
        std::lock_guard<std::mutex> lock(gate);
        ns=ng=0;
        epoch.store(e+1,std::memory_order_release);
    }
    uint64_t ticket()const{return epoch.load(std::memory_order_acquire);}
    void display(uint64_t e,double presented) {
        if(!(e&1)||!(presented>0.))return;
        std::lock_guard<std::mutex> lock(gate);
        if(e==ticket())screen[ns++%limit]=presented;
    }
    void complete(uint64_t e,double end,double seconds) {
        if(!(e&1)||!(seconds>0.)||!(end>0.))return;
        std::lock_guard<std::mutex> lock(gate);
        if(e==ticket())work[ng++%limit]={end,1000.*seconds};
    }
    Reading read(double now){
        Reading r;
        std::array<double,limit> stamps;
        {
            std::lock_guard<std::mutex> lock(gate);
            for(size_t j=0;j<std::min(ns,limit);++j){
                auto at=screen[j];
                if(at>=now-horizon&&at<=now)stamps[r.shown++]=at;
            }
            for(size_t j=0;j<std::min(ng,limit);++j){
                auto p=work[j];
                if(p.when>=now-horizon&&p.when<=now){r.completed++;r.gpu+=p.cost;}
            }
        }
        if(r.completed)r.gpu/=r.completed;
        if(r.shown<2)return r;
        std::sort(stamps.begin(),stamps.begin()+r.shown);
        auto end=std::unique(stamps.begin(),stamps.begin()+r.shown);
        r.shown=int(end-stamps.begin());
        if(r.shown<3||end[-1]-stamps.front()<.24)return r;
        const int n=r.shown-1;
        r.screen=double(n)/(end[-1]-stamps.front());
        for(int j=0;j<n;++j)stamps[j]=1000.*(stamps[j+1]-stamps[j]);
        auto k=stamps.begin()+((9*n+9)/10-1);
        std::nth_element(stamps.begin(),k,stamps.begin()+n);
        r.slow=*k;
        return r;
    }
};
static const auto refresh3=std::make_shared<Refresh3>();
