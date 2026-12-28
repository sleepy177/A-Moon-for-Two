#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/HUD.h"
#include "DawnFlow.h"
#include "GardenMode.generated.h"

UCLASS(Blueprintable)
class MOONGARDEN_API AGardenTraveler : public ACharacter
{
    GENERATED_BODY()
public:
    AGardenTraveler();
    void Fit(int32 Index);
    virtual void Tick(float Seconds) override;
    void Climb();
    void LinkMoon(AActor* Moon, bool Holding);

    FVector RescuePoint;
private:
    UPROPERTY() TObjectPtr<class UAnimSequence> Stride;
    UPROPERTY() TObjectPtr<class UCableComponent> MoonThread;
    UPROPERTY() TObjectPtr<class UMaterialInterface> MoonSilk;
    FName Hand;
    bool Walking=false;
};

UCLASS()
class MOONGARDEN_API AGardenController : public APlayerController
{
    GENERATED_BODY()
public:
    virtual void PlayerTick(float Seconds) override;
    virtual void UpdateRotation(float DeltaTime) override;
    void EnterGarden(TSubclassOf<AGardenTraveler> Body);
    FString Objective() const;
    FString Dialogue() const;
private:
    bool WriteCheckpoint(const FString& Slot);
    bool ReadCheckpoint(const FString& Slot);
    void ApplyBridges();
    void SyncThreads();
    bool AtRecording() const;
    UPROPERTY() TObjectPtr<class AGardenRelay> Relay;
    float DialogueTime=0;
    void UpdateStars(bool AllowGather);
    UPROPERTY() TArray<TObjectPtr<class AGardenStar>> Stars;
    void UpdateRescuePoints();
    FString Feedback;
    float FeedbackTime=0;
    bool Near(int32 Index) const;
    UPROPERTY() TArray<TObjectPtr<AGardenTraveler>> Team;
    UPROPERTY() TObjectPtr<AActor> Repair;
    UPROPERTY() TObjectPtr<AActor> Skyway;
    UPROPERTY() TObjectPtr<AActor> Moon;
    UPROPERTY() TObjectPtr<AActor> OpticalRing;
    UPROPERTY() TObjectPtr<class ACameraActor> Eyepiece;
    bool Inspecting=false;
    int32 Active=0;
    Dawn::Flow Chapter;
};

UCLASS()
class MOONGARDEN_API AGardenMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AGardenMode();
    virtual void RestartPlayer(AController* Player) override;
};

UCLASS()
class MOONGARDEN_API AGardenHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
