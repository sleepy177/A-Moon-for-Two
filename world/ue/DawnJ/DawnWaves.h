#pragma once
#include "CoreMinimal.h"
#include "RHIResources.h"
struct FWaveInputs
{
    FVector4f A,B,Boat,Heading,Zones;
    int32 Steps;
    bool Reset;
};
DAWNWAVES_API void StepDawn(class FTextureRenderTargetResource* Front,class FTextureRenderTargetResource* Back,FWaveInputs Input);
