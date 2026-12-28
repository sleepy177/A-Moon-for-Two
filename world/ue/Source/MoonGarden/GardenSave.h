#pragma once
#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "GardenSave.generated.h"

UCLASS()
class MOONGARDEN_API UGardenSave : public USaveGame
{
    GENERATED_BODY()
public:
    UPROPERTY(SaveGame) TArray<uint8> Payload;
};
