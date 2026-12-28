#include "GardenSave.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "DawnCheckpoint.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/AutomationTest.h"

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FGardenSaveRoundTrip,"MoonGarden.Dawn.CheckpointRoundTrip",
    EAutomationTestFlags::EditorContext | EAutomationTestFlags::EngineFilter)

bool FGardenSaveRoundTrip::RunTest(const FString&)
{
    Dawn::Flow Chapter;
    for(int I=0;I<2;I++)
    {
        Chapter.Use(I);
        Chapter.Use(I);
    }
    Chapter.Advance(.6f,true,true);
    auto* Source=NewObject<UGardenSave>();
    Source->Payload.SetNumUninitialized(Dawn::Checkpoint::Size);
    if(!TestTrue(TEXT("Encode partial repair"),
        Dawn::Checkpoint::Encode(Chapter,1,Source->Payload.GetData()))) return false;

    TArray<uint8> Bytes;
    if(!TestTrue(TEXT("Serialize"),UGameplayStatics::SaveGameToMemory(Source,Bytes))) return false;
    auto* Loaded=Cast<UGardenSave>(UGameplayStatics::LoadGameFromMemory(Bytes));
    if(!TestNotNull(TEXT("Deserialize"),Loaded)) return false;
    Dawn::Flow Restored;
    int Active=-1;
    if(!TestTrue(TEXT("Read payload"),Dawn::Checkpoint::Decode(
        Loaded->Payload.GetData(),Loaded->Payload.Num(),Restored,Active))) return false;
    TestEqual(TEXT("Mint retains control"),Active,1);
    TestTrue(TEXT("Unfinished deck remains closed"),Restored.Stone>.49f && Restored.Stone<1);
    Restored.Advance(1,true,true);
    TestTrue(TEXT("Both ready travelers can finish the repair"),Restored.Stone==1);
    Restored.Gather(1,{0,0,-32});
    auto& Payload=Loaded->Payload;
    if(!TestTrue(TEXT("Encode found eastern fragment"),
        Dawn::Checkpoint::Encode(Restored,0,Payload.GetData()))) return false;
    Bytes.Reset();
    if(!TestTrue(TEXT("Save new collection"),UGameplayStatics::SaveGameToMemory(Loaded,Bytes))) return false;
    const auto* Again=Cast<UGardenSave>(UGameplayStatics::LoadGameFromMemory(Bytes));
    if(!TestNotNull(TEXT("Load collection"),Again)) return false;
    Dawn::Flow Recovered;
    if(!TestTrue(TEXT("Decode collection"), Dawn::Checkpoint::Decode(
        Again->Payload.GetData(),Again->Payload.Num(),Recovered,Active))) return false;
    TestTrue(TEXT("One shared eastern fragment"), Recovered.Collected[1] && Recovered.StarCount()==1);
    TestFalse(TEXT("Cedar cannot claim Mint's fragment twice"),Recovered.Gather(1,{0,0,-32}));
    return true;
}
#endif
