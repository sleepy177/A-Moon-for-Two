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
    float Refresh = 0;
};
