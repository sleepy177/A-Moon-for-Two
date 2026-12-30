#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DawnWake.generated.h"

UCLASS()
class MOONGARDEN_API ADawnWake : public AActor
{
    GENERATED_BODY()
public:
    ADawnWake();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
private:
    UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> Water;
    TArray<TWeakObjectPtr<AActor>> Sources;
    UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> Bed;
    UPROPERTY(Transient) TObjectPtr<class UTextureRenderTarget2D> Front;
    UPROPERTY(Transient) TObjectPtr<class UTextureRenderTarget2D> Back;
    float Acc=0,Life=0;
    FVector4f Centers=FVector4f(-500,-500,-500,0);
    TSet<TWeakObjectPtr<AActor>> InWater;
    float Refresh = 0;
};
