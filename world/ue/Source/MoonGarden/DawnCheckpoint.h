#pragma once
#include "DawnFlow.h"

namespace Dawn
{
// Save chapter milestones, never a potentially airborne world transform.
inline Point Anchor(const Flow& F,int I)
{
    const float Side=I ? 1.f : -1.f;
    switch(F.Stage[I])
    {
    case Step::Training: return I ? Point{1900,3000,0} : Point{-2400,3200,0};
    case Step::Moon:
        if(!F.Ready[I]) return I ? Point{1200,1400,0} : Point{-1600,1700,0};
        [[fallthrough]];
    case Step::Gate: return {Side*315,0,8};
    case Step::Tower: return {1600+Side*75,-1300,122};
    case Step::Lens:
        if(I==0 && F.ReadStars) return {990,-4830,598};
        if(I==1 && F.Ring!=0) return {1210,-4830,598};
        return {1500+Side*85,-3800,459};
    case Step::Message: return {1100+Side*110,-4830,598};
    case Step::Sail: return {RelayFloor.X+Side*95,RelayFloor.Y,RelayFloor.Z};
    default: return {3000+Side*85,-9400,972};
    }
}

inline bool Consistent(const Flow& F)
{
    const Step A=F.Stage[0], B=F.Stage[1];
    if(A>Step::Aboard || B>Step::Aboard || F.Ring<0 || F.Ring>3) return false;
    if(!(F.Stone>=0 && F.Stone<=1 && F.Light>=0 && F.Light<=1)) return false;
    if((A==Step::Training && F.Ready[0]) || (B==Step::Training && F.Ready[1])) return false;
    if(F.StarCount() && F.Stone<1) return false;
    if(F.Stone>0 && !(F.Ready[0] && F.Ready[1])) return false;
    if((A>=Step::Gate)!=(F.Stone==1) || (B>=Step::Gate)!=(F.Stone==1)) return false;
    if(F.ReadStars && A<Step::Lens) return false;
    if(F.Ring && (!F.ReadStars || B<Step::Lens)) return false;
    if((A>=Step::Message)!=F.Aligned() || (B>=Step::Message)!=F.Aligned()) return false;
    if((A>=Step::Sail)!=F.Recall || (B>=Step::Sail)!=F.Recall) return false;
    if(!F.Recall && F.Light>0) return false;
    return (A!=Step::Aboard && B!=Step::Aboard) || F.Light==1;
}

struct Checkpoint
{
    static constexpr int Size=9;
    static constexpr unsigned char CurrentVersion=2;
    // CRC-8 catches accidental corruption of otherwise valid stage values.
    static unsigned char Check(const unsigned char* Data)
    {
        unsigned char Value=0;
        for(int I=0;I<Size-1;++I)
        {
            Value^=Data[I];
            for(int Bit=0;Bit<8;++Bit)
                Value=static_cast<unsigned char>((Value<<1)^((Value&128)?7:0));
        }
        return Value;
    }
    static bool Encode(const Flow& F,int Active,unsigned char* Data)
    {
        if(!Data || !Consistent(F) || Active<0 || Active>1) return false;
        Data[0]=CurrentVersion;
        Data[1]=Active;
        Data[2]=static_cast<unsigned char>(F.Stage[0]);
        Data[3]=static_cast<unsigned char>(F.Stage[1]);
        Data[4]=F.Ready[0]+2*F.Ready[1]+4*F.ReadStars+8*F.Recall
               +16*F.Collected[0]+32*F.Collected[1];
        Data[5]=F.Ring;
        // Round down to avoid granting collision on an unfinished bridge.
        Data[6]=static_cast<unsigned char>(F.Stone*255);
        Data[7]=static_cast<unsigned char>(F.Light*255);
        Data[8]=Check(Data);
        return true;
    }
    static bool Decode(const unsigned char* Data,int Count,Flow& Out,int& Active)
    {
        if(!Data || Count!=Size || Data[1]>1 || Data[8]!=Check(Data)) return false;
        // v1 reserved the upper four flag bits. Its two flower beds are untouched.
        if(Data[0]!=1 && Data[0]!=CurrentVersion) return false;
        if(Data[4]>(Data[0]==1 ? 15 : 63)) return false;
        Flow F;
        F.Stage[0]=static_cast<Step>(Data[2]);
        F.Stage[1]=static_cast<Step>(Data[3]);
        F.Ready[0]=Data[4]&1;
        F.Ready[1]=Data[4]&2;
        F.ReadStars=Data[4]&4;
        F.Recall=Data[4]&8;
        F.Collected[0]=Data[4]&16;
        F.Collected[1]=Data[4]&32;
        F.Ring=Data[5];
        F.Stone=Data[6]/255.f;
        F.Light=Data[7]/255.f;
        if(!Consistent(F)) return false;
        Out=F;
        Active=Data[1];
        return true;
    }
};
}
