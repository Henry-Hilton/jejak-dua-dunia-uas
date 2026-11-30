using UnrealBuildTool;
public class JejakDuaDuniaTarget : TargetRules {
    public JejakDuaDuniaTarget(TargetInfo Target) : base(Target) {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.Add("JejakDuaDunia");
    }
}
