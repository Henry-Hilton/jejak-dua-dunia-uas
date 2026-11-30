#include "JejakRuntime.h"
#include "AudioDevice.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/Border.h"
#include "Components/Button.h"
#include "Components/CanvasPanel.h"
#include "Components/CanvasPanelSlot.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextBlock.h"
#include "Components/TextRenderComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Components/WidgetComponent.h"
#include "Components/WidgetInteractionComponent.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "HeadMountedDisplayFunctionLibrary.h"
#include "MotionControllerComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameUserSettings.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetMathLibrary.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "NavigationSystem.h"
#include "Particles/ParticleSystemComponent.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "UnrealClient.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl,JejakDuaDunia,"JejakDuaDunia");
namespace {
const TArray<FName> Levels={TEXT("Gallery"),TEXT("Forest"),TEXT("Ruins")};
const TArray<FString> MapPaths={TEXT("/Game/UAS/Maps/Gallery"),TEXT("/Game/UAS/Maps/Forest"),TEXT("/Game/UAS/Maps/Ruins")};
const FLinearColor Teal(.10f,.83f,.72f), OffWhite(.91f,.94f,.91f);
int32 DemoFrame=0;
FString CurrentMap(UWorld* World){return UGameplayStatics::GetCurrentLevelName(World,true);}
int32 LevelIndex(UWorld* World){return FMath::Max(0,Levels.IndexOfByKey(FName(*CurrentMap(World))));}
}

AJejakExhibit::AJejakExhibit(){
 Mesh=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("ExhibitMesh"));SetRootComponent(Mesh);
 Mesh->SetCollisionProfileName(TEXT("BlockAll"));
 Label=CreateDefaultSubobject<UTextRenderComponent>(TEXT("ExhibitLabel"));Label->SetupAttachment(Mesh);
 Label->SetRelativeLocation(FVector(-65,0,100));Label->SetRelativeRotation(FRotator(0,180,0));
 Label->SetWorldSize(16);Label->SetHorizontalAlignment(EHTA_Center);Label->SetTextRenderColor(OffWhite.ToFColor(true));
 Effect=CreateDefaultSubobject<UParticleSystemComponent>(TEXT("SelectionParticles"));Effect->SetupAttachment(Mesh);
 Effect->SetRelativeLocation(FVector(0,0,110));Effect->bAutoActivate=false;
 SpatialSound=CreateDefaultSubobject<UAudioComponent>(TEXT("ExhibitSpatialSound"));SpatialSound->SetupAttachment(Mesh);SpatialSound->bAutoActivate=false;
 Accent=CreateDefaultSubobject<UPointLightComponent>(TEXT("SelectionLight"));Accent->SetupAttachment(Mesh);Accent->SetRelativeLocation(FVector(0,0,130));
 Accent->SetIntensity(0);Accent->SetAttenuationRadius(250);Accent->SetLightColor(Teal);Accent->SetCastShadows(false);
}
void AJejakExhibit::BeginPlay(){Super::BeginPlay();Label->SetText(FText::FromString(ExhibitTitle));SetExhibitActive(bActive);}
void AJejakExhibit::Focus(bool Value){Label->SetTextRenderColor((Value?Teal:OffWhite).ToFColor(true));}
void AJejakExhibit::ShowDetails(APlayerController* Visitor){
 if(auto* PC=Cast<AJejakController>(Visitor)){
  if(PC->SelectedExhibit.IsValid()&&PC->SelectedExhibit.Get()!=this) PC->SelectedExhibit->SetExhibitActive(false);
  PC->SelectedExhibit=this;PC->ShowInformation(ExhibitTitle,Description);
 }
}
void AJejakExhibit::SetExhibitActive(bool Value){
 bActive=Value;Accent->SetIntensity(Value?350:0);
 if(Value){if(!Effect->IsActive())Effect->ActivateSystem();if(SpatialSound->Sound&&!SpatialSound->IsPlaying())SpatialSound->Play();}
 else{Effect->DeactivateSystem();SpatialSound->Stop();}
}
void AJejakExhibit::TravelToDestination(APlayerController* Visitor){if(auto* PC=Cast<AJejakController>(Visitor))PC->Travel(Destination);}
void AJejakExhibit::ResetReplicas(APlayerController* Visitor){if(auto* PC=Cast<AJejakController>(Visitor))PC->ResetArtifacts();}

AJejakCharacter::AJejakCharacter(){
 Camera=CreateDefaultSubobject<UCameraComponent>(TEXT("DesktopCamera"));Camera->SetupAttachment(GetRootComponent());Camera->SetRelativeLocation(FVector(0,0,64));Camera->bUsePawnControlRotation=true;
 PhysicsHandle=CreateDefaultSubobject<UPhysicsHandleComponent>(TEXT("DesktopGrab"));PhysicsHandle->InterpolationSpeed=12;
 GetCharacterMovement()->MaxWalkSpeed=320;GetCharacterMovement()->JumpZVelocity=400;
}
void AJejakCharacter::SetupPlayerInputComponent(UInputComponent* In){
 Super::SetupPlayerInputComponent(In);In->BindAxis("MoveForward",this,&AJejakCharacter::Forward);In->BindAxis("MoveRight",this,&AJejakCharacter::Strafe);
 In->BindAxis("Turn",this,&AJejakCharacter::Turn);In->BindAxis("LookUp",this,&AJejakCharacter::Look);
 In->BindKey(EKeys::SpaceBar,IE_Pressed,this,&ACharacter::Jump);
}
void AJejakCharacter::Forward(float V){if(Controller)AddMovementInput(FRotationMatrix(FRotator(0,Controller->GetControlRotation().Yaw,0)).GetUnitAxis(EAxis::X),V);}
void AJejakCharacter::Strafe(float V){if(Controller)AddMovementInput(FRotationMatrix(FRotator(0,Controller->GetControlRotation().Yaw,0)).GetUnitAxis(EAxis::Y),V);}
void AJejakCharacter::Turn(float V){AddControllerYawInput(V);}
void AJejakCharacter::Look(float V){AddControllerPitchInput(-V);}

UButton* UJejakMenu::AddButton(UVerticalBox* Box,const FString& Text){
 auto* Button=WidgetTree->ConstructWidget<UButton>();Button->SetBackgroundColor(FLinearColor(.07,.20,.24));
 auto* Label=WidgetTree->ConstructWidget<UTextBlock>();Label->SetText(FText::FromString(Text));Label->SetColorAndOpacity(OffWhite);auto Font=Label->GetFont();Font.Size=17;Label->SetFont(Font);
 Button->AddChild(Label);auto* ButtonSlot=Box->AddChildToVerticalBox(Button);ButtonSlot->SetPadding(FMargin(0,4));ButtonSlot->SetHorizontalAlignment(HAlign_Fill);return Button;
}
TSharedRef<SWidget> UJejakMenu::RebuildWidget(){
 if(!WidgetTree)WidgetTree=NewObject<UWidgetTree>(this,TEXT("WidgetTree"));
 if(WidgetTree->RootWidget)return Super::RebuildWidget();
 auto* Canvas=WidgetTree->ConstructWidget<UCanvasPanel>();WidgetTree->RootWidget=Canvas;
 auto* Card=WidgetTree->ConstructWidget<UBorder>();Card->SetBrushColor(FLinearColor(.012,.035,.045,.94));Card->SetPadding(FMargin(24));
 auto* CS=Canvas->AddChildToCanvas(Card);CS->SetAnchors(FAnchors(0,0));CS->SetPosition(FVector2D(26,24));CS->SetSize(FVector2D(445,580));
 auto* Box=WidgetTree->ConstructWidget<UVerticalBox>();Card->SetContent(Box);
 auto* Brand=WidgetTree->ConstructWidget<UTextBlock>();Brand->SetText(FText::FromString(TEXT("JEJAK DUA DUNIA\nVIRTUAL MUSEUM")));Brand->SetColorAndOpacity(Teal);
 auto Font=Brand->GetFont();Font.Size=24;Brand->SetFont(Font);Box->AddChildToVerticalBox(Brand)->SetPadding(FMargin(0,0,0,15));
 Information=WidgetTree->ConstructWidget<UTextBlock>();Information->SetAutoWrapText(true);Information->SetText(FText::FromString(TEXT("Tiga ruang, tiga pengalaman.\nJelajahi galeri, hutan dan reruntuhan.\nPilih objek untuk membaca informasinya.")));Font.Size=16;Information->SetFont(Font);Information->SetColorAndOpacity(OffWhite);Box->AddChildToVerticalBox(Information)->SetPadding(FMargin(0,0,0,12));
 Menu=WidgetTree->ConstructWidget<UVerticalBox>();Box->AddChildToVerticalBox(Menu);
 AddButton(Menu,TEXT("Mulai / Lanjutkan"))->OnClicked.AddDynamic(this,&UJejakMenu::StartVisit);
 AddButton(Menu,TEXT("01  Galeri Asal"))->OnClicked.AddDynamic(this,&UJejakMenu::Gallery);
 AddButton(Menu,TEXT("02  Hutan Embun"))->OnClicked.AddDynamic(this,&UJejakMenu::Forest);
 AddButton(Menu,TEXT("03  Reruntuhan Senja"))->OnClicked.AddDynamic(this,&UJejakMenu::Ruins);
 AddButton(Menu,TEXT("Kualitas grafis"))->OnClicked.AddDynamic(this,&UJejakMenu::Quality);
 AddButton(Menu,TEXT("Audio aktif / nonaktif"))->OnClicked.AddDynamic(this,&UJejakMenu::Sound);
 AddButton(Menu,TEXT("Keluar"))->OnClicked.AddDynamic(this,&UJejakMenu::Quit);
 Status=WidgetTree->ConstructWidget<UTextBlock>();Status->SetAutoWrapText(true);Status->SetColorAndOpacity(Teal);Font.Size=13;Status->SetFont(Font);Box->AddChildToVerticalBox(Status)->SetPadding(FMargin(0,12,0,0));
 auto* Cross=WidgetTree->ConstructWidget<UTextBlock>();Cross->SetText(FText::FromString(TEXT("+")));auto* CrossSlot=Canvas->AddChildToCanvas(Cross);CrossSlot->SetAnchors(FAnchors(.5));CrossSlot->SetAlignment(FVector2D(.5));CrossSlot->SetAutoSize(true);
 return Super::RebuildWidget();
}
void UJejakMenu::ShowInformation(const FString& Title,const FString& Body){if(Information)Information->SetText(FText::FromString(Title+TEXT("\n\n")+Body));}
void UJejakMenu::SetMenuVisible(bool Value){if(Menu)Menu->SetVisibility(Value?ESlateVisibility::Visible:ESlateVisibility::Collapsed);}
void UJejakMenu::SetStatus(const FString& Value){if(Status)Status->SetText(FText::FromString(Value));}
void UJejakMenu::StartVisit(){if(auto* P=Cast<AJejakController>(GetOwningPlayer()))P->ResumeVisit();}
void UJejakMenu::Gallery(){if(auto* P=Cast<AJejakController>(GetOwningPlayer()))P->Travel(Levels[0]);}
void UJejakMenu::Forest(){if(auto* P=Cast<AJejakController>(GetOwningPlayer()))P->Travel(Levels[1]);}
void UJejakMenu::Ruins(){if(auto* P=Cast<AJejakController>(GetOwningPlayer()))P->Travel(Levels[2]);}
void UJejakMenu::Reset(){if(auto* P=Cast<AJejakController>(GetOwningPlayer()))P->ResetArtifacts();}
void UJejakMenu::Quality(){auto* S=UGameUserSettings::GetGameUserSettings();int32 Q=(S->GetOverallScalabilityLevel()+1)%4;S->SetOverallScalabilityLevel(Q);S->ApplySettings(false);SetStatus(FString::Printf(TEXT("Kualitas: %d / 3"),Q));}
void UJejakMenu::Sound(){if(auto* P=Cast<AJejakController>(GetOwningPlayer()))P->ToggleSound();}
void UJejakMenu::Quit(){UKismetSystemLibrary::QuitGame(this,GetOwningPlayer(),EQuitPreference::Quit,false);}

AJejakController::AJejakController(){PrimaryActorTick.bCanEverTick=true;}
void AJejakController::BeginPlay(){
 Super::BeginPlay();bDemo=FParse::Param(FCommandLine::Get(),TEXT("JejakDemo"));bRuntimeTest=FParse::Param(FCommandLine::Get(),TEXT("JejakTest"));
 HUD=CreateWidget<UJejakMenu>(this,UJejakMenu::StaticClass());
 if(UHeadMountedDisplayFunctionLibrary::IsHeadMountedDisplayEnabled()){
  VRPanel=NewObject<UWidgetComponent>(GetPawn(),TEXT("MuseumPanel"));VRPanel->RegisterComponent();VRPanel->SetWidgetSpace(EWidgetSpace::World);VRPanel->SetDrawSize(FVector2D(1200,800));VRPanel->SetWidget(HUD);VRPanel->SetTwoSided(true);VRPanel->SetWorldScale3D(FVector(.12));
  VRPanel->AttachToComponent(GetPawn()->GetRootComponent(),FAttachmentTransformRules::KeepWorldTransform);
  VRPointer=NewObject<UWidgetInteractionComponent>(GetPawn(),TEXT("MuseumPointer"));VRPointer->RegisterComponent();VRPointer->InteractionDistance=700;
 }else HUD->AddToViewport();
 if(auto* Sub=ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer())){
  if(auto* Context=LoadObject<UInputMappingContext>(nullptr,TEXT("/Game/UAS/Input/IMC_Museum.IMC_Museum")))Sub->AddMappingContext(Context,5);
 }
 FTimerHandle ReplicaReady;GetWorldTimerManager().SetTimer(ReplicaReady,FTimerDelegate::CreateWeakLambda(this,[this](){InitializeReplicas();}),.2f,false);
 ResumeVisit();
 if(LevelIndex(GetWorld())==0&&!bDemo&&!bRuntimeTest)ToggleMenu();
 if(bDemo){DemoStartFrame=DemoFrame;UAudioMixerBlueprintLibrary::StartRecordingOutput(this,70,nullptr);}
}
void AJejakController::SetupInputComponent(){
 Super::SetupInputComponent();InputComponent->BindKey(EKeys::F,IE_Pressed,this,&AJejakController::Interact);InputComponent->BindKey(EKeys::E,IE_Pressed,this,&AJejakController::Interact);
 InputComponent->BindKey(EKeys::G,IE_Pressed,this,&AJejakController::Grab);InputComponent->BindKey(EKeys::T,IE_Pressed,this,&AJejakController::Teleport);
 auto& Escape=InputComponent->BindKey(EKeys::Escape,IE_Pressed,this,&AJejakController::ToggleMenu);Escape.bExecuteWhenPaused=true;
 InputComponent->BindKey(EKeys::R,IE_Pressed,this,&AJejakController::ResetArtifacts);
 if(auto* EI=Cast<UEnhancedInputComponent>(InputComponent))if(auto* Action=LoadObject<UInputAction>(nullptr,TEXT("/Game/UAS/Input/IA_Select.IA_Select")))EI->BindAction(Action,ETriggerEvent::Started,this,&AJejakController::Interact);
 if(auto* EI=Cast<UEnhancedInputComponent>(InputComponent))if(auto* Action=LoadObject<UInputAction>(nullptr,TEXT("/Game/UAS/Input/IA_Menu.IA_Menu")))EI->BindAction(Action,ETriggerEvent::Started,this,&AJejakController::ToggleMenu);
}
void AJejakController::InitializeReplicas(){
 UClass* GrabClass=LoadClass<UActorComponent>(nullptr,TEXT("/Game/XRFramework/Blueprints/BP_GrabComponent.BP_GrabComponent_C"));
 for(TActorIterator<AActor> It(GetWorld());It;++It)if(GrabClass&&It->GetComponentByClass(GrabClass))for(auto* Comp:TInlineComponentArray<UStaticMeshComponent*>(*It)){
  ArtifactHomes.Add(Comp,Comp->GetComponentTransform());Comp->SetMobility(EComponentMobility::Movable);Comp->SetCollisionProfileName(TEXT("PhysicsActor"));Comp->SetSimulatePhysics(true);
 }
 UE_LOG(LogTemp,Display,TEXT("JEJAK_REPLICAS_READY count=%d"),ArtifactHomes.Num());
}
void AJejakController::Ray(FVector& O,FVector& D)const{
 FRotator R;GetPlayerViewPoint(O,R);D=R.Vector();
 if(UHeadMountedDisplayFunctionLibrary::IsHeadMountedDisplayEnabled()&&GetPawn()){
  for(auto* MC:TInlineComponentArray<UMotionControllerComponent*>(GetPawn()))if(MC->MotionSource.ToString().Contains(TEXT("Right"))){O=MC->GetComponentLocation();D=MC->GetForwardVector();break;}
 }
}
void AJejakController::Tick(float Delta){
 Super::Tick(Delta);RuntimeAge+=Delta;
 FVector O,D;Ray(O,D);FHitResult Hit;FCollisionQueryParams Params;Params.AddIgnoredActor(GetPawn());
 GetWorld()->LineTraceSingleByChannel(Hit,O,O+D*700,ECC_Visibility,Params);
 auto* Target=Cast<AJejakExhibit>(Hit.GetActor());if(Focused.Get()!=Target){if(Focused.IsValid())Focused->Focus(false);Focused=Target;if(Target)Target->Focus(true);}
 if(HUD&&!bMenuOpen)HUD->SetStatus(Target?TEXT("F / E / Trigger : ")+Target->ExhibitTitle:TEXT("WASD berjalan | Mouse melihat | F pilih | G pegang\nT teleport | R reset replika | Esc menu"));
 if(auto* C=Cast<AJejakCharacter>(GetPawn()))if(C->PhysicsHandle->GetGrabbedComponent())C->PhysicsHandle->SetTargetLocationAndRotation(O+D*140,GetControlRotation());
 if(VRPointer){VRPointer->SetWorldLocationAndRotation(O,D.Rotation());if(VRPanel){FVector V;FRotator R;GetPlayerViewPoint(V,R);VRPanel->SetWorldLocation(V+R.Vector()*170);VRPanel->SetWorldRotation((V-VRPanel->GetComponentLocation()).Rotation());}}
 if(bRuntimeTest&&!bChecked&&RuntimeAge>6&&(!UNavigationSystemV1::IsNavigationBeingBuiltOrLocked(this)||RuntimeAge>35)){bChecked=true;CheckRuntime();}
 if(bDemo)RunDemo(Delta);
}
void AJejakController::Interact(){
 if(VRPointer&&VRPointer->IsOverInteractableWidget()&&bMenuOpen){VRPointer->PressPointerKey(EKeys::LeftMouseButton);VRPointer->ReleasePointerKey(EKeys::LeftMouseButton);return;}
 if(!bMenuOpen&&Focused.IsValid())Focused->Selected(this);
}
void AJejakController::Grab(){
 auto* C=Cast<AJejakCharacter>(GetPawn());if(!C||bMenuOpen)return;
 if(C->PhysicsHandle->GetGrabbedComponent()){C->PhysicsHandle->ReleaseComponent();return;}
 FVector O,D;Ray(O,D);FHitResult H;FCollisionQueryParams P;P.AddIgnoredActor(C);
 if(GetWorld()->LineTraceSingleByChannel(H,O,O+D*230,ECC_Visibility,P)&&H.GetComponent()->IsSimulatingPhysics())C->PhysicsHandle->GrabComponentAtLocationWithRotation(H.GetComponent(),NAME_None,H.ImpactPoint,H.GetComponent()->GetComponentRotation());
}
void AJejakController::Teleport(){
 if(bMenuOpen||!GetPawn())return;FVector O,D;Ray(O,D);FHitResult H;FCollisionQueryParams P;P.AddIgnoredActor(GetPawn());FNavLocation Nav;
 auto* NS=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());
 if(NS&&GetWorld()->LineTraceSingleByChannel(H,O,O+D*2000,ECC_Visibility,P)&&H.ImpactNormal.Z>.6&&NS->ProjectPointToNavigation(H.ImpactPoint,Nav,FVector(80,80,150))){GetPawn()->SetActorLocation(Nav.Location+FVector(0,0,95));ShowInformation(TEXT("Teleport"),TEXT("Lokasi lantai valid pada NavMesh."));}
 else ShowInformation(TEXT("Tujuan tidak valid"),TEXT("Arahkan ke lantai dalam area navigasi. Dinding dan ruang di luar NavMesh ditolak."));
}
void AJejakController::ResumeVisit(){
 bMenuOpen=false;if(HUD)HUD->SetMenuVisible(false);if(VRPanel)VRPanel->SetCollisionEnabled(ECollisionEnabled::NoCollision);SetPause(false);bShowMouseCursor=false;SetInputMode(FInputModeGameOnly());
}
void AJejakController::ToggleMenu(){
 if(bMenuOpen){ResumeVisit();return;}bMenuOpen=true;if(HUD)HUD->SetMenuVisible(true);if(VRPanel)VRPanel->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
 if(!UHeadMountedDisplayFunctionLibrary::IsHeadMountedDisplayEnabled()){bShowMouseCursor=true;SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));SetPause(true);}
}
void AJejakController::Travel(FName Level){
 int32 I=Levels.IndexOfByKey(Level);if(I==INDEX_NONE){ShowInformation(TEXT("Tujuan tidak dikenal"),TEXT("Gunakan salah satu dari tiga ruang museum."));return;}
 ResumeVisit();UGameplayStatics::OpenLevel(this,FName(*MapPaths[I]));
}
void AJejakController::ResetArtifacts(){
 if(auto* C=Cast<AJejakCharacter>(GetPawn()))C->PhysicsHandle->ReleaseComponent();
 for(auto& Pair:ArtifactHomes)if(Pair.Key.IsValid()){
  auto* Comp=Pair.Key.Get();auto* ReplicaActor=Comp->GetOwner();if(ReplicaActor->GetAttachParentActor())continue;
  Comp->SetPhysicsLinearVelocity(FVector::ZeroVector);Comp->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);Comp->SetWorldTransform(Pair.Value,false,nullptr,ETeleportType::TeleportPhysics);
 }
 ShowInformation(TEXT("Replika dikembalikan"),TEXT("Objek bebas kembali ke dudukan. Lepaskan objek yang masih digenggam sebelum melakukan reset."));
}
void AJejakController::ShowInformation(const FString& Title,const FString& Body){if(HUD)HUD->ShowInformation(Title,Body);}
void AJejakController::ToggleSound(){if(auto Audio=GetWorld()->GetAudioDevice()){bMuted=Audio->GetTransientPrimaryVolume()>.01f;Audio->SetTransientPrimaryVolume(bMuted?0:1);}if(HUD)HUD->SetStatus(bMuted?TEXT("Audio nonaktif"):TEXT("Audio aktif"));}

AJejakGameMode::AJejakGameMode(){PlayerControllerClass=AJejakController::StaticClass();DefaultPawnClass=AJejakCharacter::StaticClass();}
void AJejakGameMode::StartPlay(){
 Super::StartPlay();FTimerHandle NavigationReady;
 GetWorldTimerManager().SetTimer(NavigationReady,[this](){if(auto* Nav=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld())){Nav->GetDefaultNavDataInstance(FNavigationSystem::Create);Nav->Build();}},1,false);
}
APawn* AJejakGameMode::SpawnDefaultPawnFor_Implementation(AController* Player,AActor* Start){
 if(UHeadMountedDisplayFunctionLibrary::IsHeadMountedDisplayEnabled())if(auto* Cls=LoadClass<APawn>(nullptr,TEXT("/Game/XRFramework/Blueprints/BP_XRPawn.BP_XRPawn_C")))return GetWorld()->SpawnActor<APawn>(Cls,Start->GetActorTransform());
 return Super::SpawnDefaultPawnFor_Implementation(Player,Start);
}

void AJejakController::CheckRuntime(){
 int32 Interactions=0,Particles=0,Spatial=0;bool OK=true;
 for(TActorIterator<AJejakExhibit> It(GetWorld());It;++It){
  Interactions++;if(!It->GetClass()->HasAnyClassFlags(CLASS_CompiledFromBlueprint))OK=false;
  if(It->GetClass()->GetName().Contains(TEXT("Info"))){It->Selected(this);OK &= It->bActive;It->Selected(this);OK &= It->bActive;}
  if(It->GetClass()->GetName().Contains(TEXT("Toggle"))){bool Before=It->bActive;It->Selected(this);OK &= It->bActive!=Before;It->Selected(this);OK &= It->bActive==Before;}
 }
 for(TActorIterator<AActor> It(GetWorld());It;++It){
  for(auto* P:TInlineComponentArray<UParticleSystemComponent*>(*It))if(P->Template)Particles++;
  for(auto* S:TInlineComponentArray<UAudioComponent*>(*It))if(S->Sound&&S->bAllowSpatialization)Spatial++;
 }
 FVector Original=FVector::ZeroVector;UPrimitiveComponent* Replica=nullptr;
 for(auto& Pair:ArtifactHomes)if(Pair.Key.IsValid()){Replica=Pair.Key.Get();Original=Pair.Value.GetLocation();Replica->SetWorldLocation(Original+FVector(0,0,120),false,nullptr,ETeleportType::TeleportPhysics);break;}
 ResetArtifacts();if(Replica)OK &= FVector::Dist(Replica->GetComponentLocation(),Original)<2;else OK=false;
 FNavLocation Nav;auto* NS=FNavigationSystem::GetCurrent<UNavigationSystemV1>(GetWorld());bool NavOK=NS&&NS->ProjectPointToNavigation(GetPawn()->GetActorLocation(),Nav,FVector(150,150,250));
 UE_LOG(LogTemp,Display,TEXT("JEJAK_NAV_DIAGNOSTIC system=%d pawn=%s"),NS!=nullptr,*GetPawn()->GetActorLocation().ToString());
 OK &= Interactions>=3&&Particles>=3&&Spatial>=1&&NavOK;
 FString Result=FString::Printf(TEXT("{\"map\":\"%s\",\"passed\":%s,\"interactions\":%d,\"particle_components\":%d,\"spatial_sources\":%d,\"nav_valid\":%s,\"replicas\":%d}\n"),*CurrentMap(GetWorld()),OK?TEXT("true"):TEXT("false"),Interactions,Particles,Spatial,NavOK?TEXT("true"):TEXT("false"),ArtifactHomes.Num());
 FString Dir=FPaths::ProjectSavedDir()/TEXT("Tests");IFileManager::Get().MakeDirectory(*Dir,true);FFileHelper::SaveStringToFile(Result,*(Dir/TEXT("runtime.jsonl")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append);
 UE_LOG(LogTemp,Display,TEXT("JEJAK_RUNTIME_RESULT %s"),*Result);
 int32 I=LevelIndex(GetWorld());if(I<2){Travel(Levels[I+1]);}else UKismetSystemLibrary::QuitGame(this,this,EQuitPreference::Quit,false);
}

void AJejakController::RunDemo(float Delta){
 const float Age=RuntimeAge;int32 Index=LevelIndex(GetWorld());
 // A real runtime camera tour. Selection is dispatched through the Blueprint event.
 FVector Center=Index==0?FVector(150,0,140):FVector(400,0,130);
 float Angle=Age*.023f+3.14f;FVector Pos=Center+FVector(FMath::Cos(Angle)*1100,FMath::Sin(Angle)*650,150);
 if(GetPawn()){GetPawn()->SetActorLocation(Pos);SetControlRotation((Center-Pos).Rotation());}
 int32 Phase=int32(Age/12);
 if(Phase!=DemoPhase){DemoPhase=Phase;
  TArray<AJejakExhibit*> Stations;for(TActorIterator<AJejakExhibit> It(GetWorld());It;++It)if(!It->GetClass()->GetName().Contains(TEXT("Portal")))Stations.Add(*It);
  Stations.Sort([](const AJejakExhibit& A,const AJejakExhibit& B){return A.ExhibitTitle<B.ExhibitTitle;});
  if(Stations.Num()){auto* Station=Stations[Phase%Stations.Num()];Station->Selected(this);}
 }
 DemoCapture+=Delta;if(DemoCapture>=.2f&&Age>2&&!FScreenshotRequest::IsScreenshotRequested()){DemoCapture=0;FString Dir=FPaths::ProjectSavedDir()/TEXT("Demo");IFileManager::Get().MakeDirectory(*Dir,true);FScreenshotRequest::RequestScreenshot(Dir/FString::Printf(TEXT("Frame%05d.png"),DemoFrame++),true,false);}
 if(Age>64){
  bDemo=false;
  FString Segment=FString::Printf(TEXT("{\"map\":\"%s\",\"start\":%d,\"end\":%d,\"audio\":\"Audio%d.wav\"}\n"),*CurrentMap(GetWorld()),DemoStartFrame,DemoFrame-1,Index);
  FFileHelper::SaveStringToFile(Segment,*(FPaths::ProjectSavedDir()/TEXT("Demo/segments.jsonl")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,&IFileManager::Get(),FILEWRITE_Append);
  UAudioMixerBlueprintLibrary::StopRecordingOutput(this,EAudioRecordingExportType::WavFile,FString::Printf(TEXT("Audio%d"),Index),FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Demo")),nullptr,nullptr);
  FTimerHandle Delay;GetWorldTimerManager().SetTimer(Delay,[this,Index](){if(Index<2)Travel(Levels[Index+1]);else UKismetSystemLibrary::QuitGame(this,this,EQuitPreference::Quit,false);},3,false);
 }
}
