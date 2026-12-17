param([string]$Name='package',[string]$Where='stage4',[string]$Type='Development',[switch]$StageOnly,[switch]$Fresh)
. "$PSScriptRoot\env.ps1"
$env:UE_SDKS_ROOT = $null
$env:UE_DISABLE_AUTOSDK=$null
$archive="$W\$Where"
if ($Where -eq 'release'){$archive='E:\YC\release\Windows_4.0.0'}
$batch="$UE\Engine\Build\BatchFiles\RunUAT.bat"
$all=@('BuildCookRun',"-project=$Proj",'-platform=Win64',"-clientconfig=$Type",'-installed','-noP4','-unattended','-utf8output','-nocompile','-nocompileuat','-nocompileeditor','-skipbuild','-stage','-pak','-iostore','-archive',"-archivedirectory=$archive",'-nodebuginfo','-unversionedcookedcontent','-compressed','-map=/Game/Yigao/Yigao','-AdditionalCookerOptions=-corelimit=5 -NoAssetRegistryCache -NoLiveCoding -CookPartialGC -NoAsyncLoadingThread -NoCrashDialog -Unattended -NoAnalytics')
if($StageOnly){$all+='-skipcook'}else{$all+='-cook'}
if(!$Fresh){$all+='-iterate'}
& $batch @all *> "$W\logs\$Name.txt"
$code=$LASTEXITCODE
Get-Content "$W\logs\$Name.txt" -Tail 20 -Encoding utf8
exit $code
