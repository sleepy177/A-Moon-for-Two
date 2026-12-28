#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GardenRelay.generated.h"

class UAudioComponent;
class UCapsuleComponent;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class UStaticMeshComponent;

UCLASS()
class MOONGARDEN_API AGardenRelay : public AActor
{
    GENERATED_BODY()
public:
    AGardenRelay();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaTime) override;
    void SetSignal(bool Aligned, bool Recalled, bool PlayRecording);

    UPROPERTY(VisibleAnywhere, Category="Relay")
    TObjectPtr<UCapsuleComponent> Housing;

    UPROPERTY(VisibleAnywhere, Category="Relay")
    TObjectPtr<UStaticMeshComponent> Recorder;

    UPROPERTY(VisibleAnywhere, Category="Relay")
    TObjectPtr<UPointLightComponent> Lantern;

    UPROPERTY(VisibleAnywhere, Category="Relay")
    TObjectPtr<UAudioComponent> Transport;

private:
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Lens;
    bool Calling=false;
    bool Heard=false;
    void SetLamp(float Strength);
};
