#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "JejakAuthoring.generated.h"
UCLASS()
class JEJAKEDITOR_API UJejakAuthoring : public UBlueprintFunctionLibrary {
 GENERATED_BODY()
public:
 UFUNCTION(BlueprintCallable,Category="Museum Authoring") static void BuildBlueprints();
 UFUNCTION(BlueprintCallable,Category="Museum Authoring") static void BuildParticles();
 UFUNCTION(BlueprintCallable,Category="Museum Authoring") static void BuildInputsAndCues();
 UFUNCTION(BlueprintCallable,Category="Museum Authoring") static FString CopySelectedScene();
 UFUNCTION(BlueprintCallable,Category="Museum Authoring") static void PasteScene(const FString& Text);
};
