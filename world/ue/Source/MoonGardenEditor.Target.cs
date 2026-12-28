using UnrealBuildTool;
public class MoonGardenEditorTarget : TargetRules
{
    public MoonGardenEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("MoonGarden");
    }
}
