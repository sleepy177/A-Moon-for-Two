#include "GardenMode.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "Kismet/GameplayStatics.h"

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
    RescuePoint=GetActorLocation();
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
        GetCharacterMovement()->StopMovementImmediately();
        TeleportTo(RescuePoint,GetActorRotation());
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
    OpticalRing=Tagged(TEXT("OpticalRing"));
    if(!ensure(Repair && Skyway && Moon && OpticalRing)) return;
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
    Possess(Team[0]);
    SetControlRotation(FRotator(-17,-90,0));
}

bool AGardenController::Near(int32 Index) const
{
    const auto P=Chapter.Goal(Index);
    const FVector D=Team[Index]->GetActorLocation()-FVector(P.X,P.Y,P.Z);
    return D.Size2D()<265 && FMath::Abs(D.Z)<185;
}

void AGardenController::PlayerTick(float Seconds)
{
    Super::PlayerTick(Seconds);
    if(Team.Num()!=2 || !IsLocalController()) return;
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
    float DX=0,DY=0;
    GetInputMouseDelta(DX,DY);
    AddYawInput(DX);
    AddPitchInput(-DY);
    Hero->AddMovementInput(Facing.Vector(),int(IsInputKeyDown(EKeys::W))-int(IsInputKeyDown(EKeys::S)));
    Hero->AddMovementInput(FRotationMatrix(Facing).GetUnitAxis(EAxis::Y),int(IsInputKeyDown(EKeys::D))-int(IsInputKeyDown(EKeys::A)));
    if(WasInputKeyJustPressed(EKeys::SpaceBar)) Hero->Jump();
    if(WasInputKeyJustReleased(EKeys::SpaceBar)) Hero->StopJumping();
    if(WasInputKeyJustPressed(EKeys::F)) Hero->Climb();
    if(WasInputKeyJustPressed(EKeys::E) && Near(Active) && Hero->GetCharacterMovement()->IsMovingOnGround())
    {
        Hero->RescuePoint=Hero->GetActorLocation()+FVector(0,0,5);
        if(!Active && Chapter.Stage[0]==Dawn::Step::Lens)
        {
            Inspecting=true;
            Hero->StopJumping();
            Hero->GetCharacterMovement()->StopMovementImmediately();
            SetViewTargetWithBlend(Eyepiece,.3f);
        }
        Chapter.Use(Active);
    }
    const FQuat Target(FVector::RightVector, FMath::DegreesToRadians(Chapter.Ring*72.f));
    OpticalRing->SetActorRotation(FMath::QInterpConstantTo(OpticalRing->GetActorQuat(),Target,Seconds,PI));
    const float PreviousStone=Chapter.Stone, PreviousLight=Chapter.Light;
    Chapter.Advance(Seconds,Near(0),Near(1));
    if(PreviousStone!=Chapter.Stone)
    {
        Repair->SetActorHiddenInGame(false);
        Repair->SetActorLocation(FVector(0,0,-400*(1-Chapter.Stone)));
        Repair->SetActorEnableCollision(Chapter.Stone>=1);
        Moon->SetActorLocation(FVector(0,0,300*Chapter.Stone));
    }
    if(PreviousLight!=Chapter.Light)
    {
        Skyway->SetActorHiddenInGame(false);
        Skyway->SetActorScale3D(FVector(1,Chapter.Light,1));
        Skyway->SetActorLocation(FVector(0,-7813.5*(1-Chapter.Light),0));
        Skyway->SetActorEnableCollision(Chapter.Light>=1);
    }
}

FString AGardenController::Objective() const
{
    if(Team.Num()!=2) return TEXT("Missing garden actors");
    if(Inspecting) return TEXT("观察星刻  ·  E 离开目镜    Tab 切换到薄荷");
    if(Chapter.Complete()) return TEXT("航帆已升 · 风之海传来了求救讯号");
    const auto Goal=Chapter.Goal(Active);
    const FVector D=FVector(Goal.X,Goal.Y,Goal.Z)-Team[Active]->GetActorLocation();
    FString Task;
    switch(Chapter.Stage[Active])
    {
    case Dawn::Step::Training: Task=Active?TEXT("溪边织光"):TEXT("牵引藤蔓"); break;
    case Dawn::Step::Moon: Task=Chapter.Ready[Active]?TEXT("留在桥头，等待同伴触月"):TEXT("在断桥边触月"); break;
    case Dawn::Step::Gate: Task=TEXT("穿过东岸月门"); break;
    case Dawn::Step::Tower: Task=TEXT("点亮露珠塔"); break;
    case Dawn::Step::Lens:
        if(!Active) Task=TEXT("辨认星刻");
        else if(!Chapter.ReadStars) Task=TEXT("等待雪松观察星刻");
        else Task=FString::Printf(TEXT("调整光学环 · %d 格"),Chapter.Ring);
        break;
    case Dawn::Step::Message: Task=TEXT("唤醒北侧信使"); break;
    case Dawn::Step::Sail: Task=Chapter.Light<1?TEXT("守潮人：请把月亮送回塔顶。"):TEXT("越过光桥，登帆"); break;
    default: Task=TEXT("等待另一位旅人"); break;
    }
    return FString::Printf(TEXT("%s   %s   %.0f m   %s"),Active?TEXT("薄荷"):TEXT("雪松"),*Task,D.Size2D()/100,
        Near(Active)?TEXT("[E]"):*FString::Printf(TEXT("%+.0f°"),FRotator::NormalizeAxis(D.Rotation().Yaw-GetControlRotation().Yaw)));
}

void AGardenHUD::DrawHUD()
{
    Super::DrawHUD();
    if(auto* PC=Cast<AGardenController>(GetOwningPlayerController()))
    {
        DrawText(PC->Objective(),FLinearColor::White,40,40,GEngine->GetLargeFont(),1.2f);
        DrawText(TEXT("WASD   Space 跳跃   F 攀上   E 互动   Tab 换人"),FLinearColor::White,40,85);
    }
}
