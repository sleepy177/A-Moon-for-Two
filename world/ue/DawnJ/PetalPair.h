#pragma once
#include <algorithm>
namespace DawnJ {
struct Pair {
    enum class Phase { Find,Return,Reveal,Done };
    Phase Stage=Phase::Find;
    float Held=0,Elapsed=0;
    unsigned Occupied=0;
    // A single traveler inside overlapping trigger volumes cannot fill two beds.
    static unsigned Beds(unsigned A,unsigned B){
        if(((A&1) && (B&2)) || ((A&2) && (B&1)))return 3;
        return ((A|B)&1)?1:((A|B)&2);
    }
    static bool AtTower(double X,double Y,double FootZ){
        const double DX=X-1500,DY=Y+3800;
        return DX*DX+DY*DY<340*340 && FootZ>=374 && FootZ<=544;
    }
    void Step(float Delta,unsigned Slots,bool Together,bool BothStars,bool Reset){
        if(Reset || (!BothStars && Stage!=Phase::Find)){*this=Pair{};return;}
        Occupied=Slots;
        Delta=std::clamp(Delta,0.f,.1f);
        if(Stage==Phase::Find){
            Held=Slots==3 && BothStars?Held+Delta:0;
            if(Held>=2)Stage=Phase::Return;
        }else if(Stage==Phase::Return){
            if(Together)Stage=Phase::Reveal;
        }else if(Stage==Phase::Reveal){
            Elapsed+=Delta;
            if(Elapsed>=5)Stage=Phase::Done;
        }
    }
};
}
