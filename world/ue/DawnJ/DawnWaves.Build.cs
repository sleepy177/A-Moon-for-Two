using UnrealBuildTool;
public class DawnWaves : ModuleRules
{
    public DawnWaves(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[]{"Core","Engine","RHI","RenderCore"});
    }
}
