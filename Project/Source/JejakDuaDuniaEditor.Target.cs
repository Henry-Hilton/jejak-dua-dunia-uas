using UnrealBuildTool;
public class JejakDuaDuniaEditorTarget : TargetRules {
    public JejakDuaDuniaEditorTarget(TargetInfo Target) : base(Target) {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        ExtraModuleNames.AddRange(new[]{"JejakDuaDunia","JejakEditor"});
    }
}
