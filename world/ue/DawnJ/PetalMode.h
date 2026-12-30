#pragma once
#include "GardenMode.h"
#include "PetalPair.h"
#include "PetalMode.generated.h"

UCLASS()
class MOONGARDEN_API APetalMode : public AGardenMode
{
    GENERATED_BODY()
public:
    APetalMode();
    virtual void Tick(float Dt) override;
    DawnJ::Pair Glades;
    bool InGarden=false;
    float RunTime=0;
private:
    TArray<TWeakObjectPtr<AGardenTraveler>> Walkers;
    TArray<TWeakObjectPtr<class AGardenStar>> Flowers;
    float Refresh=0;
    float Applied=0;
};
UCLASS()
class MOONGARDEN_API APetalHUD : public AGardenHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
