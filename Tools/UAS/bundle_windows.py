from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib,json
ROOT=Path(__file__).resolve().parents[2];out=ROOT/'output/UAS'
package=Path('D:/CodexBuilds/JejakDuaDunia/Package/Windows')
(package/'Launch_Desktop.bat').write_text('@echo off\ncd /d "%~dp0"\nstart "" "JejakDuaDunia.exe" -nohmd -windowed -ResX=1280 -ResY=720\n')
(package/'Launch_VR.bat').write_text('@echo off\ncd /d "%~dp0"\nstart "" "JejakDuaDunia.exe" -vr\n')
(package/'README_FIRST.txt').write_text('JEJAK DUA DUNIA - UAS\nExtract the whole ZIP before launch.\nDesktop: Launch_Desktop.bat. VR: Launch_VR.bat with an active OpenXR headset/runtime.\nWASD/Mouse move and look; F/E select; G grab/release; T teleport; R reset; Escape menu.\nIf Windows reports missing runtime DLLs, install Engine/Extras/Redist/en-us/UEPrereqSetup_x64.exe.\nPhysical headset operation has not been tested. Windows Development build, not an Android APK.\n',encoding='utf-8')
target=out/'JejakDuaDunia-Windows.zip'
with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(package.rglob('*')):
  if p.is_file() and p.suffix.lower()!='.pdb' and p.name!='Manifest_DebugFiles_Win64.txt':z.write(p,p.relative_to(package))
with ZipFile(target) as z:
 assert z.testzip() is None
 assert 'JejakDuaDunia.exe' in z.namelist() and 'Launch_Desktop.bat' in z.namelist()
 assert any(n.endswith('.pak') for n in z.namelist())
exe=package/'JejakDuaDunia/Binaries/Win64/JejakDuaDunia.exe'
evidence={'platform':'Windows x64','configuration':'Development','packaged_exe_sha256':hashlib.file_digest(exe.open('rb'),'sha256').hexdigest(),'archive_sha256':hashlib.file_digest(target.open('rb'),'sha256').hexdigest(),'archive_bytes':target.stat().st_size,'archive_crc_check':'passed','runtime_tests':'runtime-packaged.jsonl'}
(out/'build_evidence.json').write_text(json.dumps(evidence,indent=2));print(target,evidence['archive_bytes'])
