#include "DawnWake.h"
#include "DawnRillShoreline.h"
#include "Components/StaticMeshComponent.h"
#include "Components/CapsuleComponent.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "Materials/MaterialInstanceDynamic.h"

ADawnWake::ADawnWake()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickInterval=1.f/30.f;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}
void ADawnWake::BeginPlay()
{
    Super::BeginPlay();
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        if(!It->ActorHasTag(TEXT("RillFL13_Surface")) && !It->ActorHasTag(TEXT("RillFL13_Rapids"))) continue;
        auto* Mesh=It->GetStaticMeshComponent();
        if(!Water) Water=UMaterialInstanceDynamic::Create(Mesh->GetMaterial(0),this);
        if(Water) Mesh->SetMaterial(0,Water);
    }
    SetActorTickEnabled(Water!=nullptr);
}
void ADawnWake::Tick(float Dt)
{
    Super::Tick(Dt);
    if(!Water) return;
    Refresh-=Dt;
    if(Refresh<=0)
    {
        Refresh=1;
        Sources.Reset();
        for(TActorIterator<AActor> It(GetWorld());It;++It)
            if(It->IsA<ACharacter>() || It->ActorHasTag(TEXT("DawnBoat"))) Sources.Add(*It);
    }
    FLinearColor Hits[3]={FLinearColor::Black,FLinearColor::Black,FLinearColor::Black};
    int32 Seat=0;
    for(auto Weak:Sources)
    {
        auto* A=Weak.Get();
        if(!A) continue;
        auto* Pawn=Cast<ACharacter>(A);
        const FVector P=A->GetActorLocation(),V=A->GetVelocity();
        const double N=-P.Y,Z=FMath::Clamp((N-400)*.135,0.,972.)-540.+FMath::Min(0.,(N+300)*.11);
        const double Foot=P.Z-(Pawn?Pawn->GetCapsuleComponent()->GetScaledCapsuleHalfHeight():0.);
        if(Foot<Z-120 || !Dawn::RillWaterContact(P.X,N,Foot-12,Z)) continue;
        if(Pawn && Seat>=2) continue;
        Hits[Pawn?Seat++:2]=FLinearColor(P.X*.01,P.Y*.01,FMath::Clamp(V.Size2D()/300.,.1,1.),1);
        if(!Pawn) Water->SetVectorParameterValue(TEXT("Heading"),FLinearColor(V.GetSafeNormal2D().X,V.GetSafeNormal2D().Y,0,1));
    }
    Water->SetVectorParameterValue(TEXT("RippleA"),Hits[0]);
    Water->SetVectorParameterValue(TEXT("RippleB"),Hits[1]);
    Water->SetVectorParameterValue(TEXT("WakeBoat"),Hits[2]);
}
