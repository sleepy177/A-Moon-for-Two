using UnrealBuildTool;
public class MoonGardenTarget : TargetRules
{
    public MoonGardenTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("MoonGarden");
    }
}
