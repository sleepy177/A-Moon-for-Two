using UnrealBuildTool;
public class MoonGarden : ModuleRules
{
    public MoonGarden(ReadOnlyTargetRules target) : base(target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {"Core","CoreUObject","Engine","InputCore","PhysicsCore"});
        PrivateDependencyModuleNames.Add("CableComponent");
    }
}
