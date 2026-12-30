#pragma once
#include <algorithm>
namespace DawnJ {
struct Pair {
    enum class Phase { Find,Return,Reveal,Done };
    Phase Stage=Phase::Find;
    float Held=0,Elapsed=0;
    unsigned Occupied=0;
    void Step(float Delta,unsigned Slots,bool Together,bool BothStars,bool Reset){
        if(Reset){*this=Pair{};return;}
        Occupied=Slots;
        Delta=std::clamp(Delta,0.f,.1f);
        if(Stage==Phase::Find){
            Held=Slots==3 && BothStars?Held+Delta:0;
            if(Held>=2)Stage=Phase::Return;
        }else if(Stage==Phase::Return){
            if(!BothStars){*this=Pair{};return;}
            if(Together)Stage=Phase::Reveal;
        }else if(Stage==Phase::Reveal){
            Elapsed+=Delta;
            if(Elapsed>=5)Stage=Phase::Done;
        }
    }
};
}
