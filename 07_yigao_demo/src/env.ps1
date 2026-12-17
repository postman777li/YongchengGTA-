$D=Split-Path -Parent $PSScriptRoot
$W=Join-Path $D work
$UE='E:\EpicGames\UE_5.9'
$Editor="$UE\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$Proj="$D\Yigao\Yigao.uproject"
$env:TMP="$W\temp"
$env:TEMP=$env:TMP
${env:UE-LocalDataCachePath}="$W\ddc"
${env:UE-ZenDataPath}="$W\zen"
$env:UE_DISABLE_AUTOSDK='1'
$env:DOTNET_CLI_HOME="$W\temp"
$env:DOTNET_CLI_TELEMETRY_OPTOUT='1'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
function Invoke-YigaoEditor {
param([string]$Script,[string]$Label,[string[]]$Extra=@('-nullrhi'))
& $Editor "$Proj" -unattended -nosplash -nosound -nop4 -NoLiveCoding -NoAutoSave -NoCrashDialog -NoPause -NoAssetRegistryCache -NoAnalytics -corelimit=7 -ini:Engine:[DevOptions.Shaders]:NumUnusedShaderCompilingThreads=20 -run=pythonscript "-script=$D\src\$Script.py" "-abslog=$W\logs\$Label.log" @Extra *> "$W\logs\$Label.stdout.txt"
$code=$LASTEXITCODE
Get-Content -LiteralPath "$W\logs\$Label.stdout.txt" -Tail 22 -Encoding utf8
if ($code) {exit $code}
}
