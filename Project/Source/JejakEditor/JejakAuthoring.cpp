#include "JejakAuthoring.h"
#include "JejakRuntime.h"
#include "Editor.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "EdGraphSchema_K2.h"
#include "Engine/Blueprint.h"
#include "Engine/BlueprintGeneratedClass.h"
#include "K2Node_Event.h"
#include "K2Node_CallFunction.h"
#include "K2Node_IfThenElse.h"
#include "K2Node_VariableGet.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Modules/ModuleManager.h"
#include "UObject/SavePackage.h"
#include "Misc/PackageName.h"
#include "Particles/ParticleSystem.h"
#include "Particles/ParticleSpriteEmitter.h"
#include "Particles/ParticleLODLevel.h"
#include "Particles/ParticleModuleRequired.h"
#include "Particles/Spawn/ParticleModuleSpawn.h"
#include "Particles/Lifetime/ParticleModuleLifetime.h"
#include "Particles/Size/ParticleModuleSize.h"
#include "Particles/Velocity/ParticleModuleVelocity.h"
#include "Particles/Location/ParticleModuleLocation.h"
#include "Particles/Color/ParticleModuleColor.h"
#include "Distributions/DistributionFloatConstant.h"
#include "Distributions/DistributionVectorConstant.h"
#include "Distributions/DistributionVectorUniform.h"
#include "Materials/MaterialInterface.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "Sound/SoundCue.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundNodeWavePlayer.h"

IMPLEMENT_MODULE(FDefaultModuleImpl,JejakEditor);
namespace {
void Save(UObject* Object){
 Object->MarkPackageDirty();FAssetRegistryModule::AssetCreated(Object);
 FSavePackageArgs Args;Args.TopLevelFlags=RF_Public|RF_Standalone;Args.SaveFlags=SAVE_NoError;
 const FString File=FPackageName::LongPackageNameToFilename(Object->GetOutermost()->GetName(),FPackageName::GetAssetPackageExtension());
 UPackage::SavePackage(Object->GetOutermost(),Object,*File,Args);
}
template<class T>T* Node(UEdGraph* Graph,int X,int Y){auto* N=NewObject<T>(Graph);Graph->AddNode(N,false,false);N->CreateNewGuid();N->PostPlacedNewNode();N->NodePosX=X;N->NodePosY=Y;return N;}
void Link(UEdGraphPin* From,UEdGraphPin* To){check(From&&To);check(GetDefault<UEdGraphSchema_K2>()->TryCreateConnection(From,To));}
UK2Node_CallFunction* Call(UEdGraph* G,FName Function,int X,int Y){auto* N=Node<UK2Node_CallFunction>(G,X,Y);N->SetFromFunction(AJejakExhibit::StaticClass()->FindFunctionByName(Function));N->AllocateDefaultPins();return N;}
void MakeBlueprint(const FString& Name,const FString& Kind){
 FString Path=TEXT("/Game/UAS/Blueprints/")+Name;
 if(LoadObject<UBlueprint>(nullptr,*(Path+TEXT(".")+Name)))return;
 auto* Package=CreatePackage(*Path);
 auto* BP=FKismetEditorUtilities::CreateBlueprint(AJejakExhibit::StaticClass(),Package,*Name,BPTYPE_Normal,UBlueprint::StaticClass(),UBlueprintGeneratedClass::StaticClass());
 auto* G=FBlueprintEditorUtils::FindEventGraph(BP);
 auto* Event=Node<UK2Node_Event>(G,0,0);Event->EventReference.SetExternalMember(GET_FUNCTION_NAME_CHECKED(AJejakExhibit,Selected),AJejakExhibit::StaticClass());Event->bOverrideFunction=true;Event->AllocateDefaultPins();
 auto* Out=Event->FindPinChecked(UEdGraphSchema_K2::PN_Then);auto* Visitor=Event->FindPinChecked(TEXT("Visitor"));
 if(Kind==TEXT("Toggle")){
  auto* Get=Node<UK2Node_VariableGet>(G,220,200);Get->VariableReference.SetSelfMember(TEXT("bActive"));Get->AllocateDefaultPins();
  auto* Branch=Node<UK2Node_IfThenElse>(G,230,0);Branch->AllocateDefaultPins();Link(Out,Branch->GetExecPin());Link(Get->FindPinChecked(TEXT("bActive")),Branch->GetConditionPin());
  auto* Off=Call(G,GET_FUNCTION_NAME_CHECKED(AJejakExhibit,SetExhibitActive),480,-100);Off->FindPinChecked(TEXT("Active"))->DefaultValue=TEXT("false");
  auto* On=Call(G,GET_FUNCTION_NAME_CHECKED(AJejakExhibit,SetExhibitActive),480,180);On->FindPinChecked(TEXT("Active"))->DefaultValue=TEXT("true");
  Link(Branch->GetThenPin(),Off->GetExecPin());Link(Branch->GetElsePin(),On->GetExecPin());
  auto* Info=Call(G,GET_FUNCTION_NAME_CHECKED(AJejakExhibit,ShowDetails),760,0);Link(Off->GetThenPin(),Info->GetExecPin());Link(On->GetThenPin(),Info->GetExecPin());Link(Visitor,Info->FindPinChecked(TEXT("Visitor")));
 }else{
  FName F=Kind==TEXT("Info")?GET_FUNCTION_NAME_CHECKED(AJejakExhibit,ShowDetails):Kind==TEXT("Portal")?GET_FUNCTION_NAME_CHECKED(AJejakExhibit,TravelToDestination):GET_FUNCTION_NAME_CHECKED(AJejakExhibit,ResetReplicas);
  auto* Action=Call(G,F,300,0);Link(Out,Action->GetExecPin());Link(Visitor,Action->FindPinChecked(TEXT("Visitor")));
  if(Kind==TEXT("Info")){auto* On=Call(G,GET_FUNCTION_NAME_CHECKED(AJejakExhibit,SetExhibitActive),620,0);On->FindPinChecked(TEXT("Active"))->DefaultValue=TEXT("true");Link(Action->GetThenPin(),On->GetExecPin());}
 }
 FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(BP);FKismetEditorUtilities::CompileBlueprint(BP);Save(BP);
}
UDistributionFloatConstant* Scalar(UObject* Outer,float Value){auto* D=NewObject<UDistributionFloatConstant>(Outer);D->Constant=Value;return D;}
UDistributionVectorConstant* Vector(UObject* Outer,FVector Value){auto* D=NewObject<UDistributionVectorConstant>(Outer);D->Constant=Value;return D;}
void MakeParticles(const FString& Name,FLinearColor Color,float Size,FVector Velocity){
 FString Path=TEXT("/Game/UAS/Particles/")+Name;if(LoadObject<UParticleSystem>(nullptr,*(Path+TEXT(".")+Name)))return;
 auto* P=NewObject<UParticleSystem>(CreatePackage(*Path),*Name,RF_Public|RF_Standalone);
 auto* E=NewObject<UParticleSpriteEmitter>(P);P->Emitters.Add(E);E->EmitterName=*Name;E->CreateLODLevel(0);
 auto* L=E->LODLevels[0].Get();L->RequiredModule->Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Engine/EngineMaterials/DefaultParticle.DefaultParticle"));L->RequiredModule->EmitterDuration=2;L->RequiredModule->EmitterLoops=0;L->RequiredModule->bUseLocalSpace=true;
 L->SpawnModule->Rate.Distribution=Scalar(L->SpawnModule,10);
 auto* Life=NewObject<UParticleModuleLifetime>(P);Life->Lifetime.Distribution=Scalar(Life,4);L->Modules.Add(Life);
 auto* S=NewObject<UParticleModuleSize>(P);S->StartSize.Distribution=Vector(S,FVector(Size));L->Modules.Add(S);
 auto* V=NewObject<UParticleModuleVelocity>(P);auto* Vel=NewObject<UDistributionVectorUniform>(V);Vel->Min=Velocity-FVector(8,8,5);Vel->Max=Velocity+FVector(8,8,5);V->StartVelocity.Distribution=Vel;L->Modules.Add(V);
 auto* Pos=NewObject<UParticleModuleLocation>(P);auto* Spread=NewObject<UDistributionVectorUniform>(Pos);Spread->Min=FVector(-120,-120,0);Spread->Max=FVector(120,120,80);Pos->StartLocation.Distribution=Spread;L->Modules.Add(Pos);
 auto* C=NewObject<UParticleModuleColor>(P);C->StartColor.Distribution=Vector(C,FVector(Color.R,Color.G,Color.B));C->StartAlpha.Distribution=Scalar(C,.65);L->Modules.Add(C);
 for(auto& M:L->Modules)M->LODValidity=1;E->UpdateModuleLists();P->PostEditChange();Save(P);
}
}
void UJejakAuthoring::BuildBlueprints(){for(FString K:{TEXT("Info"),TEXT("Toggle"),TEXT("Portal"),TEXT("Reset")})MakeBlueprint(TEXT("BP_")+K+TEXT("Exhibit"),K);}
void UJejakAuthoring::BuildParticles(){
 MakeParticles(TEXT("PS_Fireflies"),FLinearColor(.25,1,.6),3,FVector(0,0,20));
 MakeParticles(TEXT("PS_WaterMist"),FLinearColor(.2,.7,1),9,FVector(0,0,12));
 MakeParticles(TEXT("PS_GoldDust"),FLinearColor(1,.55,.1),4,FVector(4,0,24));
}
void UJejakAuthoring::BuildInputsAndCues(){
 FString Name=TEXT("IA_Select");FString Path=TEXT("/Game/UAS/Input/")+Name;
 auto* Action=LoadObject<UInputAction>(nullptr,*(Path+TEXT(".")+Name));
 if(!Action)Action=NewObject<UInputAction>(CreatePackage(*Path),*Name,RF_Public|RF_Standalone);
 Action->ValueType=EInputActionValueType::Boolean;Save(Action);
 Name=TEXT("IMC_Museum");Path=TEXT("/Game/UAS/Input/")+Name;
 auto* Context=LoadObject<UInputMappingContext>(nullptr,*(Path+TEXT(".")+Name));
 if(!Context)Context=NewObject<UInputMappingContext>(CreatePackage(*Path),*Name,RF_Public|RF_Standalone);
 Context->UnmapAll();for(FString Key:{TEXT("OculusTouch_Right_Trigger_Click"),TEXT("ValveIndex_Right_Trigger_Click"),TEXT("MixedReality_Right_Trigger_Click")})Context->MapKey(Action,FKey(*Key));Save(Context);
 FString MenuPath=TEXT("/Game/UAS/Input/IA_Menu");auto* Menu=LoadObject<UInputAction>(nullptr,TEXT("/Game/UAS/Input/IA_Menu.IA_Menu"));if(!Menu)Menu=NewObject<UInputAction>(CreatePackage(*MenuPath),TEXT("IA_Menu"),RF_Public|RF_Standalone);Menu->ValueType=EInputActionValueType::Boolean;Context->MapKey(Menu,FKey(TEXT("OculusTouch_Right_B_Click")));Context->MapKey(Menu,FKey(TEXT("ValveIndex_Right_B_Click")));Save(Menu);Save(Context);
 for(FString WaveName:{TEXT("Forest_Music"),TEXT("Forest_Ambience"),TEXT("Desert_Music"),TEXT("Desert_Ambience")}){
  Name=TEXT("SC_")+WaveName;Path=TEXT("/Game/UAS/Audio/")+Name;
  auto* Cue=LoadObject<USoundCue>(nullptr,*(Path+TEXT(".")+Name));
  if(!Cue){Cue=NewObject<USoundCue>(CreatePackage(*Path),*Name,RF_Public|RF_Standalone);Cue->CreateGraph();}
  auto* Player=Cue->ConstructSoundNode<USoundNodeWavePlayer>();Player->SetSoundWave(LoadObject<USoundWave>(nullptr,*(TEXT("/Game/Jejak/Audio/")+WaveName+TEXT(".")+WaveName)));Player->bLooping=true;Cue->FirstNode=Player;Cue->VolumeMultiplier=.45f;Cue->LinkGraphNodesFromSoundNodes();Cue->CompileSoundNodesFromGraphNodes();Save(Cue);
 }
}
FString UJejakAuthoring::CopySelectedScene(){FString Text;GEditor->edactCopySelected(GEditor->GetEditorWorldContext().World(),&Text);return Text;}
void UJejakAuthoring::PasteScene(const FString& Text){GEditor->edactPasteSelected(GEditor->GetEditorWorldContext().World(),false,false,false,&Text);}
