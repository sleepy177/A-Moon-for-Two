#include "PetalPair.h"
#include <cassert>
#include <cstdio>
int main(){
    using Pair=DawnJ::Pair;
    using Phase=Pair::Phase;
    for(unsigned a=0;a<4;++a)for(unsigned b=0;b<4;++b){
        assert(Pair::Beds(a,b)==Pair::Beds(b,a));
        assert((Pair::Beds(a,b)==3)==(a && b && (a|b)==3));
    }
    assert(Pair::AtTower(1500,-3800,459));
    assert(!Pair::AtTower(1500,-3800,200));
    assert(!Pair::AtTower(1500,-3800,640));
    assert(!Pair::AtTower(1840,-3800,459));
    for(int fps:{30,60,90,120}){
        Pair p;
        auto wait=[&](int frames,unsigned beds,bool together=false,bool collected=true){
            while(frames-->0)p.Step(1.f/fps,beds,together,collected,false);
        };
        wait(3*fps,3,false,false);
        wait(fps,3);
        wait(fps*2,1);
        assert(p.Stage==Phase::Find && p.Held==0);
        wait(2*fps-1,3);
        assert(p.Stage==Phase::Find);
        wait(2,3);
        wait(fps,0);
        assert(p.Stage==Phase::Return);
        wait(5*fps,0,true);
        assert(p.Stage==Phase::Reveal);
        auto reload=p;
        reload.Step(.01f,0,false,false,false);
        assert(reload.Stage==Phase::Find && reload.Elapsed==0);
        wait(3,0,true);
        assert(p.Stage==Phase::Done);
        reload=p;
        reload.Step(.01f,0,false,false,false);
        assert(reload.Stage==Phase::Find && reload.Held==0);
        p.Step(0,0,false,false,true);
        assert(p.Stage==Phase::Find);
        std::printf("%d Hz PASS\n",fps);
    }
}
