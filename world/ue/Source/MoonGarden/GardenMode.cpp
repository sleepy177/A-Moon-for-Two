#include "GardenMode.h"
#include "GardenSave.h"
#include "GardenStar.h"
#include "GardenRelay.h"
#include "CableComponent.h"
#include "Materials/MaterialInterface.h"
#include "DawnCheckpoint.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/Canvas.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Kismet/GameplayStatics.h"

namespace
{
const FString ManualSlot=TEXT("MoonGarden_Dawn_Manual");
const FString AutoSlot=TEXT("MoonGarden_Dawn_Auto");

bool FindLanding(AGardenTraveler* Hero,const FVector& FloorHint,AGardenTraveler* MovingPartner,
                 const FVector* Reserved,FVector& Out)
{
    const auto* Capsule=Hero->GetCapsuleComponent();
    const float Half=Capsule->GetScaledCapsuleHalfHeight();
    const FCollisionShape Shape=Capsule->GetCollisionShape();
    FCollisionQueryParams Query;
    Query.AddIgnoredActor(Hero);
    if(MovingPartner) Query.AddIgnoredActor(MovingPartner);
    const FVector Offsets[]={FVector::ZeroVector,{90,0,0},{-90,0,0},{0,90,0},{0,-90,0}};
    for(const FVector& Offset:Offsets)
    {
        const FVector Base=FloorHint+Offset+FVector(0,0,Half);
        FHitResult Ground;
        if(!Hero->GetWorld()->SweepSingleByChannel(Ground,Base+FVector(0,0,60),
            Base-FVector(0,0,60),FQuat::Identity,ECC_Pawn,Shape,Query)) continue;
        if(Ground.bStartPenetrating || !Hero->GetCharacterMovement()->IsWalkable(Ground)) continue;
        const AActor* Surface=Ground.GetActor();
        if(!Surface || !(Surface->ActorHasTag(TEXT("Meadow")) || Surface->ActorHasTag(TEXT("Bridge")))) continue;
        const FVector Candidate=Ground.Location+FVector(0,0,3);
        if(Reserved && FVector::Dist2D(*Reserved,Candidate)<72) continue;
        if(Dawn::NeedsRescue(Candidate.X,-Candidate.Y,Candidate.Z,Half)) continue;
        if(Hero->GetWorld()->OverlapBlockingTestByChannel(Candidate,FQuat::Identity,ECC_Pawn,Shape,Query)) continue;
        Out=Candidate;
        return true;
    }
    return false;
}

void PlaceTraveler(AGardenTraveler* Hero,const FVector& Destination)
{
    Hero->StopJumping();
    Hero->ConsumeMovementInput();
    Hero->GetCharacterMovement()->StopMovementImmediately();
    Hero->SetActorLocation(Destination,false,nullptr,ETeleportType::TeleportPhysics);
    Hero->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
}
}

bool AGardenController::WriteCheckpoint(const FString& Slot)
{
    auto* Save=Cast<UGardenSave>(UGameplayStatics::CreateSaveGameObject(UGardenSave::StaticClass()));
    if(!Save) return false;
    Save->Payload.SetNumUninitialized(Dawn::Checkpoint::Size);
    if(!Dawn::Checkpoint::Encode(Chapter,Active,Save->Payload.GetData())) return false;
    return UGameplayStatics::SaveGameToSlot(Save,Slot,0);
}

bool AGardenController::ReadCheckpoint(const FString& Slot)
{
    if(!UGameplayStatics::DoesSaveGameExist(Slot,0)) return false;
    auto* Save=Cast<UGardenSave>(UGameplayStatics::LoadGameFromSlot(Slot,0));
    Dawn::Flow Restored;
    int Selected=0;
    if(!Save || !Dawn::Checkpoint::Decode(Save->Payload.GetData(),Save->Payload.Num(),Restored,Selected))
        return false;
    FVector Positions[2];
    // Reject both placements before changing the live level if either fails.
    for(int I=0;I<2;I++)
    {
        const auto P=Dawn::Anchor(Restored,I);
        if(!FindLanding(Team[I],FVector(P.X,P.Y,P.Z),Team[1-I],I?&Positions[0]:nullptr,Positions[I]))
            return false;
    }
    Inspecting=false;
    DialogueTime=0;
    Chapter=Restored;
    if(Relay) Relay->SetSignal(Chapter.Aligned(),Chapter.Recall,false);
    ApplyBridges();
    OpticalRing->SetActorRotation(FQuat(FVector::RightVector,FMath::DegreesToRadians(Chapter.Ring*72.f)));
    for(int I=0;I<2;I++) PlaceTraveler(Team[I],Positions[I]);
    UpdateRescuePoints();
    Active=Selected;
    SyncThreads();
    UpdateStars(false);
    if(GetPawn()!=Team[Active].Get()) Possess(Team[Active]);
    SetViewTarget(Team[Active]);
    SetControlRotation(FRotator(-17,-90,0));
    return true;
}

void AGardenController::UpdateRescuePoints()
{
    for(int I=0;I<2;I++)
    {
        const auto P=Dawn::Anchor(Chapter,I);
        Team[I]->RescuePoint=FVector(P.X,P.Y,P.Z);
    }
}

void AGardenController::UpdateStars(bool AllowGather)
{
    const FVector Traveler=Team[Active]->GetActorLocation();
    for(int Index=0;Index<Stars.Num();++Index)
    {
        AGardenStar* Star=Stars[Index];
        if(!IsValid(Star)) continue;
        const FVector Offset=Star->OffsetFromBed(Traveler);
        const bool Found=AllowGather && Chapter.Gather(Index,
            {float(Offset.X),float(Offset.Y),float(Offset.Z)});
        Star->UpdateStar(Traveler,Chapter.Collected[Index],Found);
        if(Found)
        {
            Feedback=FString::Printf(TEXT("%s发现了%s花圃的星屑  ·  观星仪已点亮 %d/2"),
                Active?TEXT("薄荷"):TEXT("雪松"),Index?TEXT("东"):TEXT("西"),Chapter.StarCount());
            FeedbackTime=3.5f;
        }
    }
}

void AGardenController::SyncThreads()
{
    for(int I=0;I<2;++I)
    {
        const bool Holding=Chapter.Ready[I] && Chapter.Stage[I]==Dawn::Step::Moon &&
            Near(I) && Team[I]->GetCharacterMovement()->IsMovingOnGround();
        Team[I]->LinkMoon(Moon,Holding);
    }
}

void AGardenController::ApplyBridges()
{
    Repair->SetActorEnableCollision(Chapter.Stone>=1);
    Repair->SetActorHiddenInGame(Chapter.Stone<=0);
    Repair->SetActorLocation(FVector(0,0,-400*(1-Chapter.Stone)));
    Moon->SetActorLocation(FVector(0,0,300*Chapter.Stone));
    Skyway->SetActorEnableCollision(Chapter.Light>=1);
    Skyway->SetActorHiddenInGame(Chapter.Light<=0);
    Skyway->SetActorScale3D(FVector(1,FMath::Max(.001f,Chapter.Light),1));
    Skyway->SetActorLocation(FVector(0,-7813.5*(1-Chapter.Light),0));
}

AGardenMode::AGardenMode()
{
    PlayerControllerClass=AGardenController::StaticClass();
    DefaultPawnClass=AGardenTraveler::StaticClass();
    HUDClass=AGardenHUD::StaticClass();
}

void AGardenMode::RestartPlayer(AController* Player)
{
    if(auto* PC=Cast<AGardenController>(Player))
        PC->EnterGarden(DefaultPawnClass.Get());
}

AGardenTraveler::AGardenTraveler()
{
    PrimaryActorTick.bCanEverTick=true;
    bUseControllerRotationYaw=false;
    auto* Move=GetCharacterMovement();
    Move->bOrientRotationToMovement=true;
    Move->bRunPhysicsWithNoController=true;
    Move->MaxWalkSpeed=415;
    Move->JumpZVelocity=465;
    Move->RotationRate=FRotator(0,560,0);
    auto* Boom=CreateDefaultSubobject<USpringArmComponent>(TEXT("Boom"));
    Boom->SetupAttachment(GetRootComponent());
    Boom->TargetArmLength=435;
    Boom->TargetOffset=FVector(0,0,78);
    Boom->bUsePawnControlRotation=true;
    auto* Eye=CreateDefaultSubobject<UCameraComponent>(TEXT("Eye"));
    Eye->SetupAttachment(Boom,USpringArmComponent::SocketName);
}

void AGardenTraveler::Fit(int32 Index)
{
    const float Half=Index?83.f:88.f;
    GetCapsuleComponent()->SetCapsuleSize(32,Half);
    const FString Id=Index?TEXT("Mint"):TEXT("Cedar");
    const FString Path=TEXT("/Game/MoonPort/Travelers/")+Id+TEXT("/");
    auto* Body=LoadObject<USkeletalMesh>(nullptr,*(Path+TEXT("SK_")+Id));
    Stride=LoadObject<UAnimSequence>(nullptr,*(Path+TEXT("A_Stride")));
    if(!ensure(Body)) return;
    GetMesh()->SetSkeletalMesh(Body);
    GetMesh()->SetRelativeLocationAndRotation(FVector(0,0,-Half),FRotator(0,-90,0));
    Hand=FName(Index ? TEXT("hand.L") : TEXT("hand.R"));
    if(!GetMesh()->DoesSocketExist(Hand))
        Hand=FName(Index ? TEXT("hand_L") : TEXT("hand_R"));
    ensure(GetMesh()->DoesSocketExist(Hand));
    MoonSilk=LoadObject<UMaterialInterface>(nullptr,Index ?
        TEXT("/Game/MoonPort/Garden/M_MoteFacet.M_MoteFacet") :
        TEXT("/Game/MoonPort/Garden/M_MoteCore.M_MoteCore"));
}

void AGardenTraveler::LinkMoon(AActor* Moon, bool Holding)
{
    if(!Holding)
    {
        if(MoonThread)
        {
            MoonThread->DestroyComponent();
            MoonThread=nullptr;
        }
        return;
    }
    if(!GetMesh()->DoesSocketExist(Hand)) return;
    // Pivot of the original Moon FBX is at the bridge datum, below the orb.
    const FVector Orb(0,0,155);
    const FVector End=Moon->GetActorTransform().TransformPosition(Orb);
    const float Span=FVector::Distance(GetMesh()->GetSocketLocation(Hand),End);
    const float RestLength=Span*1.025f;
    if(!MoonThread)
    {
        MoonThread=NewObject<UCableComponent>(this);
        MoonThread->SetupAttachment(GetMesh(),Hand);
        MoonThread->SetAttachEndToComponent(Moon->GetRootComponent(),NAME_None);
        MoonThread->EndLocation=Orb;
        MoonThread->CableLength=RestLength;
        MoonThread->CableWidth=1.65f;
        MoonThread->NumSegments=18;
        MoonThread->CableGravityScale=.13f;
        MoonThread->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        if(MoonSilk) MoonThread->SetMaterial(0,MoonSilk);
        MoonThread->RegisterComponent();
    }
    else MoonThread->CableLength=RestLength;
}

void AGardenTraveler::Tick(float Seconds)
{
    Super::Tick(Seconds);
    const bool Moving=GetVelocity().Size2D()>10 && GetCharacterMovement()->IsMovingOnGround();
    if(Moving!=Walking && Stride)
    {
        Walking=Moving;
        if(Walking) GetMesh()->PlayAnimation(Stride,true);
        else GetMesh()->SetAnimation(nullptr);
    }
    if(Walking) GetMesh()->SetPlayRate(FMath::Clamp(float(GetVelocity().Size2D()/230),.65f,1.8f));
    // Rill follows the uphill valley. A fixed sea-level trigger misses the upper channel.
    const FVector Here=GetActorLocation();
    if(Dawn::NeedsRescue(Here.X,-Here.Y,Here.Z,GetCapsuleComponent()->GetScaledCapsuleHalfHeight()))
    {
        FVector Landing;
        if(FindLanding(this,RescuePoint,nullptr,nullptr,Landing))
            PlaceTraveler(this,Landing);
    }
}

void AGardenTraveler::Climb()
{
    if(!GetCharacterMovement()->IsMovingOnGround()) return;
    const FVector Here=GetActorLocation(), Up=FVector::UpVector;
    const FVector Ahead=GetActorForwardVector()*105;
    const float Half=GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    FHitResult Hit;
    FCollisionQueryParams Query;
    Query.AddIgnoredActor(this);
    if(!GetWorld()->LineTraceSingleByChannel(Hit,Here+Ahead+Up*90,Here+Ahead-Up*Half,ECC_WorldStatic,Query)) return;
    const FVector Goal=Hit.ImpactPoint+Up*(Half+3);
    if(Goal.Z-Here.Z<45 || Goal.Z-Here.Z>135 || !GetCharacterMovement()->IsWalkable(Hit)) return;
    const FCollisionShape Shape=GetCapsuleComponent()->GetCollisionShape();
    const FVector Top(Here.X,Here.Y,Goal.Z);
    if(GetWorld()->SweepTestByChannel(Here,Top,FQuat::Identity,ECC_Pawn,Shape,Query) ||
       GetWorld()->SweepTestByChannel(Top,Goal,FQuat::Identity,ECC_Pawn,Shape,Query)) return;
    TeleportTo(Goal,GetActorRotation());
}

void AGardenController::EnterGarden(TSubclassOf<AGardenTraveler> Body)
{
    if(!Team.IsEmpty()) return;
    auto Tagged=[this](FName Tag)->AActor* {
        TArray<AActor*> Found;
        UGameplayStatics::GetAllActorsWithTag(this,Tag,Found);
        return Found.Num()==1 ? Found[0] : nullptr;
    };
    Repair=Tagged(TEXT("Repair"));
    Skyway=Tagged(TEXT("Skyway"));
    Moon=Tagged(TEXT("Moon"));
    Relay=Cast<AGardenRelay>(Tagged(TEXT("Messenger")));
    OpticalRing=Tagged(TEXT("OpticalRing"));
    if(!ensure(Repair && Skyway && Moon && OpticalRing)) return;
    // The two stars decorate the outer rim, outside the eyepiece puzzle.
    Stars.Add(Cast<AGardenStar>(Tagged(TEXT("StarWest"))));
    Stars.Add(Cast<AGardenStar>(Tagged(TEXT("StarEast"))));
    for(int Index=0;Index<Stars.Num();++Index)
    {
        if(ensure(IsValid(Stars[Index].Get())))
            Stars[Index]->InitializeStar(OpticalRing->GetActorLocation()+FVector(Index?65:-65,4,0));
    }
    const FVector Eye=OpticalRing->GetActorLocation()+FVector(0,92,0);
    Eyepiece=GetWorld()->SpawnActor<ACameraActor>(Eye,FRotator(0,-90,0));
    if(!ensure(Eyepiece)) return;
    Eyepiece->GetCameraComponent()->SetFieldOfView(52);
    for(AActor* Deck:{Repair.Get(),Skyway.Get()})
    {
        Deck->SetActorEnableCollision(false);
        Deck->SetActorHiddenInGame(true);
    }
    if(UClass* FittedClass=LoadClass<AGardenTraveler>(nullptr,TEXT("/Game/MoonPort/Travelers/BP_Traveler.BP_Traveler_C")))
        Body=FittedClass;
    for(int32 I=0;I<2;++I)
    {
        const FVector Start=I?FVector(1900,3000,115):FVector(-2400,3200,115);
        auto* Hero=GetWorld()->SpawnActor<AGardenTraveler>(Body.Get(),Start,FRotator(0,-90,0));
        if(!ensure(Hero)) return;
        Hero->Fit(I);
        Team.Add(Hero);
    }
    UpdateRescuePoints();
    ApplyBridges();
    Possess(Team[0]);
    SetControlRotation(FRotator(-17,-90,0));
}

bool AGardenController::Near(int32 Index) const
{
    const auto P=Chapter.Goal(Index);
    const FVector D=Team[Index]->GetActorLocation()-FVector(P.X,P.Y,P.Z);
    return D.Size2D()<265 && FMath::Abs(D.Z)<185;
}

bool AGardenController::AtRecording() const
{
    const FVector P=Team[Active]->GetActorLocation();
    return Chapter.CanReplay(Active,{float(P.X),float(P.Y),float(P.Z)});
}

void AGardenController::UpdateRotation(float DeltaTime)
{
    if(IsLocalController() && !Inspecting && Team.Num()==2)
    {
        float DX=0,DY=0;
        GetInputMouseDelta(DX,DY);
        AddYawInput(DX);
        AddPitchInput(-DY);
    }
    Super::UpdateRotation(DeltaTime);
}

void AGardenController::PlayerTick(float Seconds)
{
    Super::PlayerTick(Seconds);
    if(Team.Num()!=2 || !IsLocalController()) return;
    FeedbackTime-=Seconds;
    DialogueTime=FMath::Max(0.f,DialogueTime-Seconds);
    const bool ManualLoad=WasInputKeyJustPressed(EKeys::F9) || WasInputKeyJustPressed(EKeys::K);
    if(ManualLoad || WasInputKeyJustPressed(EKeys::F8) || WasInputKeyJustPressed(EKeys::L))
    {
        Feedback=ReadCheckpoint(ManualLoad?ManualSlot:AutoSlot)?
            TEXT("已返回双人检查点"):TEXT("无法恢复存档，保留当前进度");
        FeedbackTime=3;
        return;
    }
    if(WasInputKeyJustPressed(EKeys::F5) || WasInputKeyJustPressed(EKeys::J))
    {
        Feedback=WriteCheckpoint(ManualSlot)?TEXT("已手动保存双人检查点"):TEXT("手动保存失败");
        FeedbackTime=3;
    }
    if(WasInputKeyJustPressed(EKeys::Tab))
    {
        Inspecting=false;
        Team[Active]->StopJumping();
        Team[Active]->ConsumeMovementInput();
        Active=1-Active;
        Possess(Team[Active]);
        SetViewTarget(Team[Active]);
        SetControlRotation(FRotator(-17,Team[Active]->GetActorRotation().Yaw,0));
    }
    auto* Hero=Team[Active].Get();
    if(Inspecting)
    {
        if(WasInputKeyJustPressed(EKeys::E) || !Near(0))
        {
            Inspecting=false;
            SetViewTargetWithBlend(Hero,.25f);
        }
        return;
    }
    const FRotator Facing(0,GetControlRotation().Yaw,0);
    Hero->AddMovementInput(Facing.Vector(),int(IsInputKeyDown(EKeys::W))-int(IsInputKeyDown(EKeys::S)));
    Hero->AddMovementInput(FRotationMatrix(Facing).GetUnitAxis(EAxis::Y),int(IsInputKeyDown(EKeys::D))-int(IsInputKeyDown(EKeys::A)));
    if(WasInputKeyJustPressed(EKeys::SpaceBar)) Hero->Jump();
    if(WasInputKeyJustReleased(EKeys::SpaceBar)) Hero->StopJumping();
    if(WasInputKeyJustPressed(EKeys::F)) Hero->Climb();
    const Dawn::Flow Before=Chapter;
    const bool UsePressed=WasInputKeyJustPressed(EKeys::E) && Hero->GetCharacterMovement()->IsMovingOnGround();
    if(UsePressed && AtRecording() && DialogueTime<=0)
    {
        DialogueTime=16;
        if(Relay) Relay->SetSignal(true,true,true);
    }
    else if(UsePressed && Near(Active))
    {
        if(!Active && Chapter.Stage[0]==Dawn::Step::Lens)
        {
            Inspecting=true;
            Hero->StopJumping();
            Hero->GetCharacterMovement()->StopMovementImmediately();
            SetViewTargetWithBlend(Eyepiece,.3f);
        }
        Chapter.Use(Active);
    }
    UpdateStars(Hero->GetCharacterMovement()->IsMovingOnGround());
    const FQuat Target(FVector::RightVector, FMath::DegreesToRadians(Chapter.Ring*72.f));
    OpticalRing->SetActorRotation(FMath::QInterpConstantTo(OpticalRing->GetActorQuat(),Target,Seconds,PI));
    Chapter.Advance(Seconds,Near(0) && Team[0]->GetCharacterMovement()->IsMovingOnGround(),
                           Near(1) && Team[1]->GetCharacterMovement()->IsMovingOnGround());
    if(Before.Stone==0 && Chapter.Stone>0) DialogueTime=12;
    if(!Before.Aligned() && Chapter.Aligned() && Relay) Relay->SetSignal(true,false,false);
    if(!Before.Recall && Chapter.Recall)
    {
        DialogueTime=16;
        if(Relay) Relay->SetSignal(true,true,true);
    }
    if(Before.Stone!=Chapter.Stone || Before.Light!=Chapter.Light) ApplyBridges();
    if(Before.Stone<1) SyncThreads();
    if(Before.Stage[0]!=Chapter.Stage[0] || Before.Stage[1]!=Chapter.Stage[1] ||
       Before.Ready[Active]!=Chapter.Ready[Active] || Before.ReadStars!=Chapter.ReadStars ||
       Before.StarCount()!=Chapter.StarCount() || Before.Ring!=Chapter.Ring || (Before.Light<1 && Chapter.Light>=1))
    {
        UpdateRescuePoints();
        if(!WriteCheckpoint(AutoSlot))
        {
            Feedback=TEXT("自动保存失败，请按 J 手动保存");
            FeedbackTime=4;
        }
    }
}

FString AGardenController::Dialogue() const
{
    if(DialogueTime<=0) return {};
    if(Chapter.Recall)
    {
        if(DialogueTime>11) return TEXT("信使　月光航路全部断了。高空的归航仪仍在召回月亮。");
        if(DialogueTime>6) return TEXT("守潮人　如果你听见这段话，请把月亮送回塔顶。不要让夜继续下去。");
        if(DialogueTime>3) return TEXT("薄荷　有人知道会发生这件事。");
        return TEXT("雪松　那我们就赶在下次发生前找到他。");
    }
    if(DialogueTime>9) return TEXT("雪松　你也看见了？");
    if(DialogueTime>6) return TEXT("薄荷　如果你指的是地上这颗月亮……是。");
    if(DialogueTime>3) return TEXT("雪松　我们得把它送回去。");
    return TEXT("薄荷　先把你自己从那块石头上弄下来。");
}

FString AGardenController::Objective() const
{
    if(Team.Num()!=2) return TEXT("花园关卡缺少所需对象");
    if(Inspecting) return TEXT("观察星刻  ·  E 离开目镜    Tab 切换到薄荷");
    if(FeedbackTime>0) return Feedback;
    if(Chapter.Complete())
        return FString::Printf(TEXT("航帆已升 · 风之海传来了求救讯号    星屑 %d/2"),Chapter.StarCount());
    const auto Goal=Chapter.Goal(Active);
    const FVector Position=Team[Active]->GetActorLocation();
    const auto Waypoint=Chapter.Guide(Active,{float(Position.X),float(Position.Y),float(Position.Z)});
    const FVector Bearing=FVector(Waypoint.X,Waypoint.Y,Waypoint.Z)-Position;
    const FVector D=FVector(Goal.X,Goal.Y,Goal.Z)-Position;
    FString Task;
    switch(Chapter.Stage[Active])
    {
    case Dawn::Step::Training: Task=Active?TEXT("溪边织光"):TEXT("牵引藤蔓"); break;
    case Dawn::Step::Moon:
        if(!Chapter.Ready[Active]) Task=TEXT("在断桥边触月");
        else if(!Near(Active)) Task=TEXT("回到桥头接续月线");
        else if(!Chapter.Ready[1-Active] || !Near(1-Active)) Task=TEXT("留在桥头，等待同伴触月");
        else Task=FString::Printf(TEXT("合力抬升石桥  %d%%"),FMath::FloorToInt(Chapter.Stone*100));
        break;
    case Dawn::Step::Gate: Task=TEXT("穿过东岸月门"); break;
    case Dawn::Step::Tower:
        Task=TEXT("点亮露珠塔");
        if(Chapter.StarCount()<2 && Stars.Num()==2 && Stars[0] && Stars[1])
        {
            const FVector Here=Team[Active]->GetActorLocation();
            if(!Chapter.Collected[0] && FVector::Dist2D(Here,FVector(1600,-1500,0))<400)
                Task+=TEXT("  ·  出石门向左可探西花圃");
            else if(!Chapter.Collected[1] && FVector::Dist2D(Here,FVector(2400,-2400,0))<400)
                Task+=TEXT("  ·  右侧花径通向东花圃");
        }
        break;
    case Dawn::Step::Lens:
        if(!Active) Task=TEXT("辨认星刻");
        else if(!Chapter.ReadStars) Task=TEXT("等待雪松观察星刻");
        else Task=FString::Printf(TEXT("调整光学环 · %d 格"),Chapter.Ring);
        break;
    case Dawn::Step::Message: Task=TEXT("循灯光唤醒北侧信使"); break;
    case Dawn::Step::Sail: Task=Chapter.Light<1?TEXT("前往北门，等待光桥合拢"):TEXT("越过光桥，登帆"); break;
    default: Task=TEXT("等待另一位旅人"); break;
    }
    if(AtRecording() && DialogueTime<=0) Task+=TEXT("    [E] 重听留言");
    const bool Latched=Chapter.Stage[Active]==Dawn::Step::Moon && Chapter.Ready[Active];
    const bool Waiting=Latched || Chapter.Stage[Active]==Dawn::Step::Aboard ||
        (Chapter.Stage[Active]==Dawn::Step::Lens && Active && !Chapter.ReadStars);
    if(Near(Active) && Waiting) return Task;
    const FString Guide=Near(Active) ? FString(TEXT("[E]")) :
        FString::Printf(TEXT("%+.0f°"),FRotator::NormalizeAxis(Bearing.Rotation().Yaw-GetControlRotation().Yaw));
    return FString::Printf(TEXT("%s   %s   %.0f m   %s"),Active?TEXT("薄荷"):TEXT("雪松"),*Task,D.Size2D()/100,*Guide);
}

void AGardenHUD::DrawHUD()
{
    Super::DrawHUD();
    if(auto* PC=Cast<AGardenController>(GetOwningPlayerController()))
    {
        const FString Line=PC->Dialogue();
        if(!Line.IsEmpty())
        {
            float Width=0,Height=0;
            GetTextSize(Line,Width,Height,GEngine->GetLargeFont());
            const float X=(Canvas->SizeX-Width)*.5f;
            const float Y=Canvas->SizeY*.82f;
            DrawRect(FLinearColor(0.01f,.025f,.04f,.78f),X-16,Y-8,Width+32,Height+16);
            DrawText(Line,FLinearColor(1.f,.88f,.65f),X,Y,GEngine->GetLargeFont());
        }
        DrawText(PC->Objective(),FLinearColor::White,40,40,GEngine->GetLargeFont(),1.2f);
        DrawText(TEXT("WASD   Space 跳跃   F 攀上   E 互动   Tab 换人    J 保存    K 读档    L 读自动档"),FLinearColor::White,40,85);
    }
}
