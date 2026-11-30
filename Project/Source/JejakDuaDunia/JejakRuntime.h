#pragma once
#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "JejakRuntime.generated.h"

class UAudioComponent; class UParticleSystemComponent; class UTextRenderComponent;
class UStaticMeshComponent; class UPointLightComponent; class UTextBlock;
class UVerticalBox; class UPhysicsHandleComponent; class UCameraComponent;
class UWidgetComponent; class UWidgetInteractionComponent;

UCLASS()
class JEJAKDUADUNIA_API AJejakExhibit : public AActor {
 GENERATED_BODY()
public:
 AJejakExhibit();
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly) TObjectPtr<UStaticMeshComponent> Mesh;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly) TObjectPtr<UTextRenderComponent> Label;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly) TObjectPtr<UParticleSystemComponent> Effect;
 UPROPERTY(VisibleAnywhere,BlueprintReadOnly) TObjectPtr<UAudioComponent> SpatialSound;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Accent;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Museum") FString ExhibitTitle;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Museum",meta=(MultiLine=true)) FString Description;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Museum") FName Destination;
 UPROPERTY(EditAnywhere,BlueprintReadWrite,Category="Museum") bool bActive = false;
 UFUNCTION(BlueprintImplementableEvent,Category="Museum") void Selected(APlayerController* Visitor);
 UFUNCTION(BlueprintCallable,Category="Museum") void ShowDetails(APlayerController* Visitor);
 UFUNCTION(BlueprintCallable,Category="Museum") void SetExhibitActive(bool Active);
 UFUNCTION(BlueprintCallable,Category="Museum") void TravelToDestination(APlayerController* Visitor);
 UFUNCTION(BlueprintCallable,Category="Museum") void ResetReplicas(APlayerController* Visitor);
 void Focus(bool Focused);
 virtual void BeginPlay() override;
};

UCLASS()
class JEJAKDUADUNIA_API AJejakCharacter : public ACharacter {
 GENERATED_BODY()
public:
 AJejakCharacter();
 UPROPERTY(VisibleAnywhere) TObjectPtr<UCameraComponent> Camera;
 UPROPERTY(VisibleAnywhere) TObjectPtr<UPhysicsHandleComponent> PhysicsHandle;
 virtual void SetupPlayerInputComponent(UInputComponent* Input) override;
 void Forward(float Value); void Strafe(float Value); void Turn(float Value); void Look(float Value);
};

UCLASS()
class JEJAKDUADUNIA_API UJejakMenu : public UUserWidget {
 GENERATED_BODY()
public:
 UPROPERTY() TObjectPtr<UTextBlock> Information;
 UPROPERTY() TObjectPtr<UTextBlock> Status;
 UPROPERTY() TObjectPtr<UVerticalBox> Menu;
 virtual TSharedRef<SWidget> RebuildWidget() override;
 void ShowInformation(const FString& Title,const FString& Body);
 void SetMenuVisible(bool Visible);
 void SetStatus(const FString& Value);
 UFUNCTION() void StartVisit();
 UFUNCTION() void Gallery();
 UFUNCTION() void Forest();
 UFUNCTION() void Ruins();
 UFUNCTION() void Reset();
 UFUNCTION() void Quality();
 UFUNCTION() void Quit();
 UFUNCTION() void Sound();
private:
 class UButton* AddButton(UVerticalBox* Box,const FString& Text);
};

UCLASS()
class JEJAKDUADUNIA_API AJejakController : public APlayerController {
 GENERATED_BODY()
public:
 AJejakController();
 virtual void BeginPlay() override;
 virtual void SetupInputComponent() override;
 virtual void Tick(float Delta) override;
 void Interact(); void Grab(); void Teleport(); void ToggleMenu();
 void ResumeVisit(); void Travel(FName Level); void ResetArtifacts();
 void ShowInformation(const FString& Title,const FString& Body);
 bool bMenuOpen=false;
 UPROPERTY() TObjectPtr<UJejakMenu> HUD;
 UPROPERTY() TObjectPtr<UWidgetComponent> VRPanel;
 UPROPERTY() TObjectPtr<UWidgetInteractionComponent> VRPointer;
 TMap<TWeakObjectPtr<UPrimitiveComponent>,FTransform> ArtifactHomes;
 TWeakObjectPtr<AJejakExhibit> Focused;
 TWeakObjectPtr<AJejakExhibit> SelectedExhibit;
 void ToggleSound();
private:
 void Ray(FVector& Origin,FVector& Direction) const;
 void CheckRuntime();
 void InitializeReplicas();
 void RunDemo(float Delta);
 float RuntimeAge=0,DemoCapture=0;
 int32 DemoPhase=-1;
 int32 DemoStartFrame=0;
 bool bChecked=false,bMuted=false;
 bool bDemo=false,bRuntimeTest=false;
 bool bTestFailed=false;
};

UCLASS()
class JEJAKDUADUNIA_API AJejakGameMode : public AGameModeBase {
 GENERATED_BODY()
public:
 AJejakGameMode();
 virtual void StartPlay() override;
 virtual APawn* SpawnDefaultPawnFor_Implementation(AController* Player,AActor* StartSpot) override;
};
