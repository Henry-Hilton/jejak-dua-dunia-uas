param([Parameter(Mandatory=$true)][string]$Script,[string]$EngineRoot='C:\Program Files\Epic Games\UE_5.8')
$root=(Split-Path (Split-Path $PSScriptRoot -Parent) -Parent).Replace('\','/')
$scriptPath=(Resolve-Path $Script).Path.Replace('\','/')
$info=[Diagnostics.ProcessStartInfo]::new()
$info.FileName=Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor.exe'
$info.UseShellExecute=$false
$info.CreateNoWindow=$true
$info.ArgumentList.Add("$root/Project/JejakDuaDunia.uproject")
$info.ArgumentList.Add(('-ExecCmds=py import runpy; runpy.run_path('+[char]39+$scriptPath+[char]39+')'))
foreach($flag in @('-unattended','-RenderOffscreen','-nosplash')){$info.ArgumentList.Add($flag)}
$process=[Diagnostics.Process]::Start($info)
$process.WaitForExit()
exit $process.ExitCode
