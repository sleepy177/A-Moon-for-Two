#include "PetalMode.h"
#include "Engine/World.h"
#include "GardenStar.h"
#include "Camera/CameraComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"

APetalMode::APetalMode(){
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=true;
    HUDClass=APetalHUD::StaticClass();
}
void APetalMode::Tick(float Dt){
    Super::Tick(Dt);
    Refresh-=Dt;
    if(Refresh<=0){
        Refresh=.75f;Walkers.Reset();Flowers.Reset();
        for(TActorIterator<AGardenTraveler> I(GetWorld());I;++I)Walkers.Add(*I);
        for(TActorIterator<AGardenStar> I(GetWorld());I;++I)Flowers.Add(*I);
    }
    if(Walkers.Num()!=2 || Flowers.Num()!=2)return;
    for(auto W:Walkers)if(!W.IsValid())return;
    for(auto F:Flowers)if(!F.IsValid())return;
    RunTime+=Dt;
    int Joined=0,Home=0,Seen=0;
    unsigned Beds[2]={};
    int WalkerIndex=0;
    InGarden=false;
    for(auto W:Walkers){
        unsigned& Slots=Beds[WalkerIndex++];
        const FVector P=W->GetActorLocation();
        Home+=P.Y>500;
        InGarden|=P.Y<-1450 && P.Y>-4100;
        if(!W->GetCharacterMovement()->IsMovingOnGround()||W->IsAwaitingRescue())continue;
        const double FootZ=P.Z-W->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        Joined+=DawnJ::Pair::AtTower(P.X,P.Y,FootZ);
        for(auto F:Flowers){
            const FVector D=F->OffsetFromBed(P);
            if(D.Size2D()<=135 && FMath::Abs(D.Z)<=85)
                Slots|=F->ActorHasTag(TEXT("StarWest"))?1u:2u;
        }
    }
    for(auto F:Flowers)Seen+=F->IsOnDisplay();
    auto Previous=Glades.Stage;
    Glades.Step(Dt,DawnJ::Pair::Beds(Beds[0],Beds[1]),Joined==2,Seen==2,Home==2);
    if(Previous!=Glades.Stage)
        UE_LOG(LogTemp,Display,TEXT("DawnJ: flower phase %d, elapsed %.1fs"),int32(Glades.Stage),RunTime);
    using Phase=DawnJ::Pair::Phase;
    // Return focus to the pair without overriding camera rotation, possession or telescope.
    const float Pulse=Glades.Stage==Phase::Reveal?FMath::Square(FMath::Sin(PI*Glades.Elapsed/5.f))*7.f:0;
    if(Pulse!=Applied){
        for(auto W:Walkers)if(auto* Eye=W->FindComponentByClass<UCameraComponent>())
            Eye->SetFieldOfView(Eye->FieldOfView+Pulse-Applied);
        Applied=Pulse;
    }
}
void APetalHUD::DrawHUD(){
    Super::DrawHUD();
    auto* M=GetWorld()->GetAuthGameMode<APetalMode>();
    auto* PC=Cast<AGardenController>(GetOwningPlayerController());
    if(!PC||!Canvas||!M||!GEngine||PC->DialogueRemaining()>0)return;
    using Phase=DawnJ::Pair::Phase;
    const auto& G=M->Glades;
    if(G.Stage==Phase::Done||(!M->InGarden && G.Stage!=Phase::Reveal))return;
    FString Prompt;
    if(G.Stage==Phase::Reveal) Prompt=TEXT("两枚星屑已在露珠塔相遇");
    else if(G.Stage==Phase::Return)Prompt=TEXT("花谷支线  ·  两人在露珠塔前会合");
    else if(G.Occupied==3)Prompt=FString::Printf(TEXT("共同守住花圃  ·  %.1f / 2 秒"),G.Held);
    else Prompt=G.Occupied==1?TEXT("同伴前往东花圃"):G.Occupied==2?TEXT("同伴前往西花圃"):TEXT("花谷支线  ·  分赴东西花圃，同时停留两秒");
    auto* Font=GEngine->GetMediumFont();
    float X=0,Y=0;GetTextSize(Prompt,X,Y,Font,1);
    const float Scale=FMath::Min(1.f,Canvas->SizeX*.74f/FMath::Max(X,1.f));
    DrawText(Prompt,FLinearColor(1.f,.87f,.57f),.5f*(Canvas->SizeX-X*Scale),Canvas->SizeY*.74f,Font,Scale);
}
