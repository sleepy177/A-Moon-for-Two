#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GardenStar.generated.h"

class USoundBase;
class USoundAttenuation;
class UStaticMeshComponent;

// One persistent level actor per garden. A load can return the same object to its bed.
UCLASS()
class MOONGARDEN_API AGardenStar : public AActor
{
    GENERATED_BODY()
public:
    AGardenStar();
    void InitializeStar(const FVector& DisplayLocation);
    void UpdateStar(const FVector& Traveler, bool Collected, bool JustFound);
    FVector OffsetFromBed(const FVector& Traveler) const { return Traveler-Bed; }

    UPROPERTY(VisibleAnywhere, Category="Garden")
    TObjectPtr<UStaticMeshComponent> Gem;

    UPROPERTY(EditAnywhere, Category="Garden")
    TObjectPtr<USoundBase> Chime;

private:
    UPROPERTY() TObjectPtr<USoundAttenuation> Falloff;
    FVector Bed=FVector::ZeroVector;
    FVector Display=FVector::ZeroVector;
    bool Approached=false;
    bool OnDisplay=false;
};
