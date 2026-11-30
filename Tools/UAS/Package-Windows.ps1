param([string]$EngineRoot='C:\Program Files\Epic Games\UE_5.8',[string]$Destination='D:\CodexBuilds\JejakDuaDunia\Package')
$taskRoot=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$project=Join-Path $taskRoot 'Project\JejakDuaDunia.uproject'
& (Join-Path $EngineRoot 'Engine\Build\BatchFiles\RunUAT.bat') BuildCookRun "-project=$project" -noP4 -platform=Win64 -clientconfig=Development -build -cook -iterate -stage -pak -package -archive "-archivedirectory=$Destination" -nocompileeditor -unattended -utf8output -NoUBA
if($LASTEXITCODE -ne 0){throw "UAT failed: $LASTEXITCODE"}
if(!(Test-Path (Join-Path $Destination 'Windows\JejakDuaDunia.exe'))){throw 'Packaged executable missing'}
