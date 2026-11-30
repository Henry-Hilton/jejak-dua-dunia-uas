# Jejak Dua Dunia VR - UAS Immersive Computing

A three-level virtual museum built with **Unreal Engine 5.8 and OpenXR**. The gallery introduces two fictional environments, Hutan Embun and Reruntuhan Senja. Each level has information, an environmental toggle, replica reset, a portal, three particle effects, foliage, non-spatial music, and spatial ambience. The gallery also contains forest and ruins dioramas.

## Download and run

Download `JejakDuaDunia-Windows.zip` from this repository's **Releases**, extract it completely, then run `Launch_Desktop.bat`. Unreal Editor is not required for the packaged application. Keep the executable with its `Engine` and `JejakDuaDunia` folders. Do not run the executable from inside a ZIP.

For PCVR, connect a compatible OpenXR headset, configure its active runtime, and run `Launch_VR.bat`. The build includes a keyboard/mouse development simulation for machines without a headset. Headset tracking, controller ergonomics, and Quest standalone performance have not been physically tested. This release targets Windows; it is not an Android APK.

| Control | Desktop development mode | OpenXR VR |
|---|---|---|
| Move | WASD; mouse to look | Template thumbstick teleport |
| Turn | Mouse | Template snap turn |
| Select exhibit | Aim at a pedestal, press F or E | Right trigger |
| Grab / release | Aim within 2.3 m, press G | Template grip |
| Teleport | Aim at floor, press T | Template teleport action |
| Reset replicas | R, or select RESET REPLIKA | Select reset pedestal |
| Menu / level selection | Escape | Right B button; aim and trigger |

The startup menu offers **Galeri Asal**, **Hutan Embun**, and **Reruntuhan Senja**. Every scene also has a **RUANG BERIKUTNYA** portal, so switching levels does not require the editor. Escape pauses the desktop session; the VR menu keeps tracking running.

## Source project

Open `Project/JejakDuaDunia.uproject` in UE 5.8. MSVC 2022 Build Tools and Windows SDK are needed to compile the C++ support modules. Rebuild when Unreal prompts. The saved Blueprint and map assets are included.

Final maps are exclusively:

- `/Game/UAS/Maps/Gallery`
- `/Game/UAS/Maps/Forest`
- `/Game/UAS/Maps/Ruins`

The original UTS maps under `/Game/Jejak/Maps` remain as source artwork. They are not the final gameplay levels. The small final levels use ordinary maps instead of World Partition, avoiding the old streaming/navigation dependency.

## Where to inspect the Blueprints

Open **Content → UAS → Blueprints**:

- `BP_InfoExhibit`: Selected → Show Details → Set Exhibit Active(true). One shared information panel is updated. A single looping AudioComponent prevents repeated selections from stacking audio.
- `BP_ToggleExhibit`: Selected → Branch(bActive) → Set Exhibit Active(false/true) → Show Details. The light, spatial source, and effect follow the same active state.
- `BP_ResetExhibit`: Selected → Reset Replicas. A held VR object is skipped until released; free objects return to their initial physics-component transforms.
- `BP_PortalExhibit`: Selected → Travel To Destination. Only Gallery, Forest and Ruins are accepted destinations.

Epic's XR pawn, grip components and teleport graphs remain in **Content → XRFramework → Blueprints**. The desktop character, UMG menu and input/physics/navigation support are C++ in `Project/Source/JejakDuaDunia`. This is a hybrid implementation: the actual exhibit interaction flow is authored in Blueprint; the UMG screen layout is constructed in C++, rather than a Widget Blueprint Designer graph.

Audio: **Content → UAS → Audio**. Each `SC_*` Sound Cue has a looping Wave Player connected to its output. `SA_Exhibit` uses a 100 cm inner radius and 1,100 cm falloff. Music is non-spatial; environmental sources use distance attenuation.

Particles: **Content → UAS → Particles**. Three authored CPU sprite systems (`PS_Fireflies`, `PS_WaterMist`, `PS_GoldDust`) are placed independently in every scene. They use Unreal's supported Cascade particle assets; they are not Niagara systems.

## Build, check, and demonstrate

```powershell
& 'C:\Program Files\Epic Games\UE_5.8\Engine\Build\BatchFiles\Build.bat' JejakDuaDuniaEditor Win64 Development "-Project=$PWD\Project\JejakDuaDunia.uproject" -WaitMutex
pwsh -File .\Tools\UAS\Package-Windows.ps1
```

The packaging script defaults to `D:\CodexBuilds\JejakDuaDunia\Package`; pass `-Destination` to choose another archive location. Packaging uses standard `.pak` files and disables Zen Store/IoStore because the local Zen cook store failed during validation. All three final maps are listed in MapsToCook. OpenXR assets and the runtime-created input context are explicitly cooked.

Run the packaged game with `-nohmd -JejakTest -nullrhi -nosound -unattended` to execute the integration scenario. Its `Saved/Tests/runtime.jsonl` records Blueprint information/toggle responses, replica reset, per-level interaction/particle/audio counts, and a valid navigation projection. Each level is loaded in turn. Review the `passed` fields; a successful process exit alone does not imply passing assertions.

`-nohmd -JejakDemo -windowed -ResX=1280 -ResY=720` performs a runtime tour, invokes the exhibit Blueprint events, captures game screenshots, and records the game's master submix to WAV. `Tools/UAS/encode_demo.py` assembles these captures into the demonstration video. The tour is a development simulation, not a recording of a headset session or manual controller operation.

Documentation, test evidence, and the presentation/demonstration guide are in `output/UAS`. The Windows package and MP4 belong in Releases rather than Git history. The generated folders Binaries, Intermediate, Saved and DerivedDataCache are excluded.

## Attribution and submission

See [ATTRIBUTION.md](ATTRIBUTION.md) for asset sources. Geometry, colors, text and four procedural audio loops were developed for this project; XR framework/engine content comes from Epic. No Megascans claim is made. The final brief allows original assets; the older UTS Megascans requirement is not represented as complete.

The course specifies groups of 2–3. Add your actual member names and student IDs to the report before submission if they are not yet supplied. The repository/release is a hand-in bundle; nothing is submitted to ULS or Google Drive automatically.
