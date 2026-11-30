using UnrealBuildTool;
public class JejakEditor : ModuleRules {
 public JejakEditor(ReadOnlyTargetRules Target) : base(Target) {
  PCHUsage=PCHUsageMode.UseExplicitOrSharedPCHs;
  PublicDependencyModuleNames.AddRange(new[]{"Core","CoreUObject","Engine","JejakDuaDunia","UnrealEd","Kismet","KismetCompiler","BlueprintGraph","AssetRegistry","AudioEditor","EnhancedInput"});
 }
}
