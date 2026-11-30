using UnrealBuildTool;
public class JejakDuaDunia : ModuleRules {
    public JejakDuaDunia(ReadOnlyTargetRules Target) : base(Target) {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicIncludePaths.Add(ModuleDirectory);
        PublicDependencyModuleNames.AddRange(new[]{"Core","CoreUObject","Engine","InputCore","UMG","Slate","SlateCore","HeadMountedDisplay","XRBase","EnhancedInput","NavigationSystem","PhysicsCore","AudioMixer"});
    }
}
