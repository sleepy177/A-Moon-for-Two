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
    PrimaryActorTick.TickInterval=0;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Root")));
}
#include "DawnWaves.h"
#include "Engine/TextureRenderTarget2D.h"
#include "TextureResource.h"
#include "GameFramework/PlayerController.h"
void ADawnWake::BeginPlay()
{
    Super::BeginPlay();
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It)
    {
        auto* Mesh=It->GetStaticMeshComponent();
        if(It->ActorHasTag(TEXT("Meadow"))) Bed=Mesh->CreateDynamicMaterialInstance(0);
        if(!It->ActorHasTag(TEXT("RillFL13_Surface")) && !It->ActorHasTag(TEXT("RillFL13_Rapids"))) continue;
        if(!Water) Water=UMaterialInstanceDynamic::Create(Mesh->GetMaterial(0),this);
        Mesh->SetMaterial(0,Water);
    }
    SetActorTickEnabled(Water && Bed);
}
void ADawnWake::Tick(float Dt)
{
    Super::Tick(Dt);
    Refresh-=Dt;
    if(Refresh<=0){
        Refresh=1;Sources.Reset();
        for(TActorIterator<AActor> It(GetWorld());It;++It)
            if(It->IsA<ACharacter>() || It->ActorHasTag(TEXT("DawnBoat"))) Sources.Add(*It);
    }
    FWaveInputs Input{};
    Input.A=Input.B=Input.Boat=Input.Heading=FVector4f(0,0,0,0);
    int Seat=0;
    TSet<TWeakObjectPtr<AActor>> Wet;
    for(auto Weak:Sources){
        auto* A=Weak.Get();if(!A)continue;
        auto* Pawn=Cast<ACharacter>(A);
        const FVector P=Pawn?A->GetActorLocation():A->GetComponentsBoundingBox(true).GetCenter();
        const FVector V=A->GetVelocity();
        const double N=-P.Y,Z=FMath::Clamp((N-400)*.135,0.,972.)-540.+FMath::Min(0.,(N+300)*.11);
        const double Foot=Pawn?P.Z-Pawn->GetCapsuleComponent()->GetScaledCapsuleHalfHeight():A->GetComponentsBoundingBox(true).Min.Z;
        if(Foot<Z-150 || !Dawn::RillWaterContact(P.X,N,Foot-8,Z))continue;
        const double Speed=V.Size2D();
        const bool Enter=!InWater.Contains(Weak);
        Wet.Add(Weak);
        if(!Pawn){
            // The authored boarding set remains static. Only Chaos-enabled hulls receive force.
            auto* Hull=Cast<UPrimitiveComponent>(A->GetRootComponent());
            if(Hull && Hull->IsSimulatingPhysics()){
                const double Lift=FMath::Clamp((Z-Foot)/45.-V.Z*.006,0.,2.);
                Hull->AddForce(FVector(0,0,980.*Hull->GetMass()*Lift));
            }
        }
        if(!Enter && Speed<5 && FMath::Abs(V.Z)<10)continue;
        if(Pawn && Seat>=2)continue;
        int Index=Pawn?Seat++:2;
        float Strength=FMath::Clamp((Speed+FMath::Abs(V.Z))/260.,.05,2.)+(Enter?2.f:0.f);
        FVector4f Hit(P.X*.01,P.Y*.01,Strength,0);
        (Index==0?Input.A:Index==1?Input.B:Input.Boat)=Hit;
        Centers[Index]=(P.Y+8200)/12.5;
        if(!Pawn)Input.Heading=FVector4f(V.GetSafeNormal2D().X,V.GetSafeNormal2D().Y,0,0);
    }
    Input.Reset=Life<=0;
    if(Seat || Input.Boat.Z>0)Life=3.5f;
    if(Life<=0){InWater.Reset();return;}
    if(!Front){
        auto Make=[this](){
            auto* T=NewObject<UTextureRenderTarget2D>(this);
            T->bCanCreateUAV=true;T->ClearColor=FLinearColor::Black;
            T->InitCustomFormat(128,1024,PF_FloatRGBA,true);
            T->UpdateResourceImmediate(true);return T;
        };
        Front=Make();Back=Make();
    }
    Acc=FMath::Min(.066667f,Acc+Dt);
    Input.Steps=FMath::FloorToInt(Acc*90);
    if(!Input.Steps){if(Input.Reset)Life=0;return;}
    InWater=MoveTemp(Wet);
    Acc-=Input.Steps/90.f;Input.Zones=Centers;
    StepDawn(Front->GameThread_GetRenderTargetResource(),
             Back->GameThread_GetRenderTargetResource(),Input);
    if(Input.Steps&1)Swap(Front,Back);
    Life-=Input.Steps/90.f;
    for(auto* M:{Water.Get(),Bed.Get()}){
        M->SetTextureParameterValue(TEXT("LocalWave"),Front);
        M->SetScalarParameterValue(TEXT("ActiveWave"),FMath::Clamp(Life*3.f,0.f,1.f));
    }
}
