#include <initializer_list>
#include "../Source/MoonGarden/DawnFlow.h"
#include <cassert>
int main(){
    assert(!Dawn::NeedsRescue(0,0,96,88));
    assert(Dawn::NeedsRescue(0,0,-452,88));
    assert(Dawn::NeedsRescue(100,7600,514,83));
    assert(!Dawn::NeedsRescue(450,7600,514,83));
    assert(!Dawn::NeedsRescue(3000,8550,1060,83));
    assert(Dawn::NeedsRescue(3000,8550,650,83));
    for(int first:{0,1}){
        Dawn::Flow f;
        f.Use(first); f.Use(first);
        f.Advance(2,true,true);
        assert(f.Stone==0);
        f.Use(1-first); f.Use(1-first);
        f.Advance(.6f,true,true);
        f.Advance(2,false,true);
        assert(f.Stone==.5f);
        f.Advance(.61f,true,true);
        assert(f.Stone==1);
        for(int i=0;i<2;i++){f.Use(i);f.Use(i);}
        f.Use(1);
        assert(!f.Aligned() && f.Ring==0);
        f.Use(0);
        for(int i=0;i<2;i++) f.Use(1);
        assert(!f.Aligned());
        f.Use(1);
        assert(f.Aligned() && f.Stage[0]==Dawn::Step::Message && f.Stage[1]==Dawn::Step::Message);
        f.Use(first); f.Advance(3,true,true);
        f.Use(first); assert(f.Light==.5f && f.Stage[first]==Dawn::Step::Sail);
        f.Advance(3,true,true);
        f.Use(first); assert(!f.Complete());
        f.Use(1-first); assert(f.Complete());
    }
}
