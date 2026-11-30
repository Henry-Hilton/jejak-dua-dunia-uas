param([ValidateSet('Test','Demo')][string]$Mode='Test',[string]$PackageRoot='D:\CodexBuilds\JejakDuaDunia\Package\Windows')
$root=(Split-Path (Split-Path $PSScriptRoot -Parent) -Parent).Replace('\','/')
$dataRoot="D:/CodexBuilds/JejakDuaDunia/${Mode}User/"
$info=[Diagnostics.ProcessStartInfo]::new()
$info.FileName=Join-Path $PackageRoot 'JejakDuaDunia\Binaries\Win64\JejakDuaDunia.exe'
$info.UseShellExecute=$false;$info.CreateNoWindow=$true
foreach($arg in @('-nohmd','-unattended',"-UserDir=$dataRoot","-abslog=$root/Tools/UAS/runtime-$($Mode.ToLower()).log")){$info.ArgumentList.Add($arg)}
if($Mode -eq 'Test'){foreach($arg in @('-JejakTest','-nullrhi','-nosound')){$info.ArgumentList.Add($arg)}}
else{foreach($arg in @('-JejakDemo','-windowed','-ResX=1280','-ResY=720','-RenderOffscreen','-AudioMixer','-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0')){$info.ArgumentList.Add($arg)}}
$process=[Diagnostics.Process]::Start($info);$process.WaitForExit();Write-Output "Exit code: $($process.ExitCode)";exit $process.ExitCode
