#include "../Source/MoonGarden/DawnCheckpoint.h"
#include <cassert>
#include <cmath>
#include <cstdio>
#include <set>
#include <array>

using namespace Dawn;
using Bytes=std::array<unsigned char,Checkpoint::Size>;
std::set<Bytes> Seen;
std::set<std::array<float,3>> Anchors;

void Visit(Flow F)
{
    Bytes B{};
    assert(Checkpoint::Encode(F,0,B.data()));
    if(!Seen.insert(B).second) return;
    for(int I=0;I<2;I++)
    {
        assert(Checkpoint::Encode(F,I,B.data()));
        Flow Copy;
        int Index=-1;
        assert(Checkpoint::Decode(B.data(),B.size(),Copy,Index));
        assert(Index==I && Copy.Stage[I]==F.Stage[I] && Copy.Complete()==F.Complete());
        assert(Copy.Ring==F.Ring && Copy.ReadStars==F.ReadStars && Copy.Ready[I]==F.Ready[I]);
        assert(Copy.Stone<=F.Stone && F.Stone-Copy.Stone<.004f);
        assert(Copy.Light<=F.Light && F.Light-Copy.Light<.004f);
        const auto P=Anchor(Copy,I),Q=Anchor(Copy,1-I);
        Anchors.insert({P.X,P.Y,P.Z});
        assert(std::hypot(P.X-Q.X,P.Y-Q.Y)>70);
        assert(!NeedsRescue(P.X,-P.Y,P.Z+83,83));
        Flow Next=F;
        Next.Use(I);
        Visit(Next);
    }
    F.Advance(.6f,true,true);
    Visit(F);
}

int main()
{
    Visit({});
    bool Won=false;
    for(auto B:Seen)
    {
        Flow F;
        int I=-1;
        assert(Checkpoint::Decode(B.data(),B.size(),F,I));
        Won|=F.Complete();
        for(int K=0;K<Checkpoint::Size*8;++K)
        {
            auto Corrupt=B;
            Corrupt[K/8]^=1u<<(K%8);
            assert(!Checkpoint::Decode(Corrupt.data(),Corrupt.size(),F,I));
        }
        for(int N=0;N<Checkpoint::Size;N++)
            assert(!Checkpoint::Decode(B.data(),N,F,I));
    }
    assert(Won);
    Flow F;
    int I=1;
    for(Bytes B : {Bytes{2},Bytes{1,2},Bytes{1,0,255},Bytes{1,0,7,7},Bytes{1,0,0,0,16},
                   Bytes{1,0,0,0,0,1},Bytes{1,0,0,0,0,0,255},Bytes{1,0,0,0,0,0,0,1}})
    {
        B.back()=Checkpoint::Check(B.data());
        assert(!Checkpoint::Decode(B.data(),B.size(),F,I));
        assert(I==1 && F.Stage[0]==Step::Training);
    }
    for(auto P:Anchors) std::printf("anchor %g %g %g\n",P[0],P[1],P[2]);
    std::printf("%zu reachable chapter snapshots tested\n",Seen.size());
}
