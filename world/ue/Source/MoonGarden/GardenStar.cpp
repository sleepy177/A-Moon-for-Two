#include "GardenStar.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

AGardenStar::AGardenStar()
{
    Gem=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Gem"));
    SetRootComponent(Gem);
    Gem->SetMobility(EComponentMobility::Movable);
    Gem->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Gem->SetGenerateOverlapEvents(false);
    Gem->SetCanEverAffectNavigation(false);
}

void AGardenStar::InitializeStar(const FVector& DisplayLocation)
{
    Bed=GetActorLocation();
    Display=DisplayLocation;
    Falloff=NewObject<USoundAttenuation>(this);
    auto& Settings=Falloff->Attenuation;
    Settings.bAttenuate=true;
    Settings.bSpatialize=true;
    Settings.AttenuationShape=EAttenuationShape::Sphere;
    Settings.AttenuationShapeExtents=FVector(450,0,0);
    Settings.FalloffDistance=1550.f;
}

void AGardenStar::UpdateStar(const FVector& Traveler, bool Collected, bool JustFound)
{
    if(JustFound && Chime)
        UGameplayStatics::PlaySoundAtLocation(this,Chime,Bed,.7f,1.f,0.f,Falloff);

    if(Collected)
    {
        if(!OnDisplay)
        {
            SetActorTransform(FTransform(FRotator::ZeroRotator,Display,FVector(.46)));
            OnDisplay=true;
        }
        return;
    }
    if(OnDisplay)
    {
        OnDisplay=false;
        Approached=false;
        SetActorScale3D(FVector::OneVector);
    }

    const double Distance=FVector::DistSquared(Traveler,Bed);
    if(Distance>FMath::Square(1250.)) Approached=false;
    if(!Approached && Distance<FMath::Square(950.))
    {
        Approached=true;
        if(Chime) UGameplayStatics::PlaySoundAtLocation(this,Chime,Bed,.42f,.88f,0.f,Falloff);
    }

    const float Phase=GetWorld()->GetTimeSeconds()*1.7f;
    const FVector Hover=Bed+FVector(0,0,7*FMath::Sin(Phase));
    // Keep the broad face of the gem readable along either approach.
    const float Yaw=(Traveler-Bed).Rotation().Yaw-90.f;
    SetActorLocationAndRotation(Hover,FRotator(0,Yaw,6*FMath::Sin(.7f*Phase)));
}
