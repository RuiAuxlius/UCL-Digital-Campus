// Synthetic Metal completion and presentation callbacks. No live window.
#include "refresh3.hpp"
#include <cassert>
#include <cstdio>
#include <thread>
static bool near(double x,double y){return std::abs(x-y)<1e-6;}
int main(){
    auto &m=*refresh3;
    m.show(true);auto t=m.ticket();
    assert(t&1);
    for(int j=120;j>=0;--j){
        double time=1.+j/60.;
        m.display(t,time);
        m.complete(t,time,.012+.001*(j&1));
    }
    m.display(t,1.);m.display(t,0.);
    auto a=m.read(3.);
    assert(a.shown==121&&a.completed==121&&near(a.screen,60.)&&near(a.slow,1000./60.));
    assert(near(a.gpu,12.+60./121.));
    m.show(false);m.show(true);auto q=m.ticket();
    m.complete(t,8.,1.);m.display(t,8.);
    assert(m.read(8.).shown==0&&m.read(8.).completed==0);
    for(int j=0;j<=120;j++){
        double time=7.+j/60.;
        m.display(q,j%4==1?0.:time);
        m.complete(q,time,.016);
    }
    auto b=m.read(9.);
    assert(b.shown==91&&b.completed==121&&near(b.screen,45.)&&near(b.slow,2000./60.)&&near(b.gpu,16.));
    assert(m.read(12.).shown==0);
    m.show(false);m.show(true);auto id=m.ticket();
    std::thread gpu([&]{for(int i=0;i<=600;++i)m.complete(id,20.+i/120.,.008);});
    std::thread present([&]{for(int i=0;i<=600;++i)m.display(id,20.+i/120.);});
    for(int j=0;j<100;++j)m.read(25.);
    gpu.join();present.join();
    auto c=m.read(25.);
    assert(c.shown==241&&c.completed==241&&near(c.screen,120.)&&near(c.slow,1000./120.)&&near(c.gpu,8.));
    m.show(false);m.display(id,25.);
    assert(!m.read(25.).shown);
    for(auto r:{a,b,c})
       printf("presented %.3f Hz / p90 %.3f ms / gpu %.3f ms / frames %d, completed %d\n",r.screen,r.slow,r.gpu,r.shown,r.completed);
}
