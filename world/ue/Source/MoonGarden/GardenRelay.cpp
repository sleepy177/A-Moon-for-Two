#include "GardenRelay.h"
#include "Components/AudioComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"

AGardenRelay::AGardenRelay()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=false;
    Housing=CreateDefaultSubobject<UCapsuleComponent>(TEXT("Housing"));
    SetRootComponent(Housing);
    Housing->InitCapsuleSize(42,76);
    Housing->SetCollisionProfileName(TEXT("BlockAll"));
    Recorder=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Recorder"));
    Recorder->SetupAttachment(Housing);
    Recorder->SetRelativeLocation(FVector(0,0,-76));
    Recorder->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Lantern=CreateDefaultSubobject<UPointLightComponent>(TEXT("Lantern"));
    Lantern->SetupAttachment(Recorder);
    Lantern->SetRelativeLocation(FVector(0,36,81.5));
    Lantern->SetMobility(EComponentMobility::Movable);
    Lantern->SetCastShadows(false);
    Lantern->SetLightColor(FLinearColor(1.f,.63f,.25f));
    Lantern->SetAttenuationRadius(365);
    Lantern->SetIntensity(0);
    Transport=CreateDefaultSubobject<UAudioComponent>(TEXT("Transport"));
    Transport->SetupAttachment(Recorder);
    Transport->SetRelativeLocation(FVector(0,30,90));
    Transport->bAutoActivate=false;
}

void AGardenRelay::BeginPlay()
{
    Super::BeginPlay();
    const int32 Slot=Recorder->GetMaterialIndex(TEXT("MoteCore"));
    if(ensure(Slot!=INDEX_NONE))
        Lens=Recorder->CreateDynamicMaterialInstance(Slot);
    SetLamp(0);
}

void AGardenRelay::SetLamp(float Strength)
{
    if(Lens) Lens->SetVectorParameterValue(TEXT("Glow"),FLinearColor(1.f,.57f,.16f)*Strength);
    Lantern->SetIntensity(Strength*115.f);
}

void AGardenRelay::SetSignal(bool Aligned,bool Recalled,bool PlayRecording)
{
    Calling=Aligned && !Recalled;
    Heard=Recalled;
    if(PlayRecording) Transport->Play();
    else Transport->Stop();
    SetActorTickEnabled(Calling || PlayRecording);
    SetLamp(Calling ? 5.f : Heard ? 1.2f : 0.f);
}

void AGardenRelay::Tick(float DeltaTime)
{
    Super::Tick(DeltaTime);
    const float Time=GetWorld()->GetTimeSeconds();
    if(Calling)
        SetLamp(2.8f+2.3f*FMath::Sin(Time*3.f));
    else if(Transport->IsPlaying())
        SetLamp(1.8f+.35f*FMath::Sin(Time*18.f));
    else
    {
        SetLamp(Heard ? 1.2f : 0.f);
        SetActorTickEnabled(false);
    }
}
