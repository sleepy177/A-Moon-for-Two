#include <initializer_list>
#include "../Source/MoonGarden/DawnFlow.h"
#include <cassert>
#include <cmath>
#include <cstdio>

// Replay the actual compass from both eyepiece anchors. The Blender geometry
// check consumes these points and tests the clearances along the guided walk.
void Follow(int Traveler,int Caller){
    Dawn::Flow Flow;
    Flow.Stage[0]=Flow.Stage[1]=Dawn::Step::Message;
    Dawn::Point Here{Traveler ? 1210.f : 990.f,-4830.f,598.f};
    for(int Step=0;Step<800;Step++){
        std::printf("guide %d %d %.3f %.3f\n",Traveler,Caller,Here.X/100,-Here.Y/100);
        const auto Goal=Flow.Goal(Traveler);
        const float Remaining=std::hypot(Goal.X-Here.X,Goal.Y-Here.Y);
        if(Flow.Stage[Traveler]==Dawn::Step::Message && (Caller || Remaining<145))
            Flow.Use(Caller ? 1-Traveler : Traveler);
        if(Flow.Stage[Traveler]==Dawn::Step::Sail && Here.Y<-9340) return;
        const auto Target=Flow.Guide(Traveler,Here);
        const float DX=Target.X-Here.X, DY=Target.Y-Here.Y;
        const float Length=std::hypot(DX,DY);
        assert(Length>0);
        Here.X+=DX*10/Length;
        Here.Y+=DY*10/Length;
    }
    assert(false && "Beacon bearing trapped the traveler");
}
int main(){
    assert(!Dawn::NeedsRescue(0,0,96,88));
    assert(Dawn::NeedsRescue(0,0,-452,88));
    assert(Dawn::NeedsRescue(100,7600,514,83));
    assert(!Dawn::NeedsRescue(450,7600,514,83));
    assert(!Dawn::NeedsRescue(3000,8550,1060,83));
    assert(Dawn::NeedsRescue(3000,8550,650,83));
    for(int first:{0,1}){
        Follow(first,0);
        Follow(first,1);
        Dawn::Flow f;
        assert(!f.Gather(0,{0,0,0}));
        f.Use(first); f.Use(first);
        f.Advance(2,true,true);
        assert(f.Stone==0);
        f.Use(1-first); f.Use(1-first);
        f.Advance(.6f,true,true);
        f.Advance(2,false,true);
        assert(f.Stone==.5f);
        f.Advance(.61f,true,true);
        assert(f.Stone==1);
        assert(!f.Gather(-1,{0,0,0}) && !f.Gather(2,{0,0,0}));
        assert(!f.Gather(first,{100,100,0}) && !f.Gather(first,{0,0,86}));
        assert(f.Gather(first,{135,0,-85}) && f.StarCount()==1);
        assert(!f.Gather(first,{0,0,0}));
        assert(f.Gather(1-first,{0,0,-37}) && f.StarCount()==2);
        for(int i=0;i<2;i++){f.Use(i);f.Use(i);}
        f.Use(1);
        assert(!f.Aligned() && f.Ring==0);
        f.Use(0);
        for(int i=0;i<2;i++) f.Use(1);
        assert(!f.Aligned());
        f.Use(1);
        assert(f.Aligned() && f.Stage[0]==Dawn::Step::Message && f.Stage[1]==Dawn::Step::Message);
        const Dawn::Point byRelay{2195,-6100,858};
        assert(!f.CanReplay(first,byRelay));
        f.Use(first); f.Advance(3,true,true);
        assert(f.CanReplay(first,byRelay) && f.CanReplay(1-first,byRelay));
        assert(!f.CanReplay(first,{2100,-6100,990}));
        assert(!f.CanReplay(first,{2500,-6100,858}));
        f.Use(first); assert(f.Light==.5f && f.Stage[first]==Dawn::Step::Sail);
        f.Advance(3,true,true);
        f.Use(first); assert(!f.Complete() && !f.CanReplay(first,byRelay));
        f.Use(1-first); assert(f.Complete());
    }
}
