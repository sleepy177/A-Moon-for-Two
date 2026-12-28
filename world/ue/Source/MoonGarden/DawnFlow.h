#pragma once

namespace Dawn
{
enum class Step { Training, Moon, Gate, Tower, Lens, Message, Sail, Aboard };
struct Point { float X,Y,Z; };

// Centimetres. FBX X east, -Y north.
inline bool NeedsRescue(float East,float North,float Center,float Half)
{
    const float Rise=North<=400 ? 0.f : (North>=7600 ? 972.f : (North-400)*.135f);
    const float Surface=Rise-540.f+(North<-300 ? (North+300)*.11f : 0.f);
    const bool InStream=East>-400 && East<400 && North>=-4800 && North<7900 && Center-Half<=Surface;
    const bool BelowFalls=North>=7900 && North<9100 && Center<670;
    return InStream || BelowFalls || Center < -900;
}

struct Flow
{
    Step Stage[2]{};
    bool Ready[2]{}, ReadStars=false, Recall=false;
    static constexpr int MoteCount=2;
    bool Collected[MoteCount]{};
    int Ring=0;
    float Stone=0, Light=0;

    bool Aligned() const { return ReadStars && Ring==3; }
    bool Complete() const { return Stage[0]==Step::Aboard && Stage[1]==Step::Aboard; }
    int StarCount() const { return int(Collected[0])+int(Collected[1]); }

    // A shared reward. Use the unswayed collection point even while the mesh floats.
    bool Gather(int Index, Point Relative)
    {
        if(Index<0 || Index>=MoteCount || Collected[Index] || Stone<1 || Complete()) return false;
        const float RadialSquared=Relative.X*Relative.X+Relative.Y*Relative.Y;
        if(!(RadialSquared<=135.f*135.f && Relative.Z>=-85 && Relative.Z<=85)) return false;
        Collected[Index]=true;
        return true;
    }

    Point Goal(int I) const
    {
        switch(Stage[I])
        {
        case Step::Training: return I ? Point{1200,1400,0}:Point{-1600,1700,0};
        case Step::Moon: return {I?300.f:-300.f,0,8};
        case Step::Gate: return {1600,-1300,122};
        case Step::Tower: return {1500,-3800,459};
        case Step::Lens: return {I?1210.f:990.f,-4830,598};
        case Step::Message: return {2100,-6100,770};
        default: return {3000,-9400,976};
        }
    }
    void Use(int I)
    {
        switch(Stage[I])
        {
        case Step::Training: Stage[I]=Step::Moon; break;
        case Step::Moon: Ready[I]=true; break;
        case Step::Gate: Stage[I]=Step::Tower; break;
        case Step::Tower: Stage[I]=Step::Lens; break;
        case Step::Lens:
            if(I && ReadStars) Ring=(Ring+1)%5;
            else if(I) break;
            else ReadStars=true;
            if(Aligned()) Stage[0]=Stage[1]=Step::Message;
            break;
        case Step::Message: Recall=true; Stage[0]=Stage[1]=Step::Sail; break;
        case Step::Sail: if(Light>=1) Stage[I]=Step::Aboard; break;
        default: break;
        }
    }
    void Advance(float Seconds,bool West,bool East)
    {
        if(Stone<1 && Ready[0] && Ready[1] && West && East)
        {
            Stone+=Seconds/1.2f;
            if(Stone>=1){ Stone=1; Stage[0]=Stage[1]=Step::Gate; }
        }
        if(Recall && Light<1)
        {
            Light+=Seconds/6;
            if(Light>1) Light=1;
        }
    }
};
}
