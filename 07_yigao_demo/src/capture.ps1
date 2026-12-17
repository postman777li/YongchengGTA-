param([String]$Name='gate',[int]$Delay=130,[int]$Width=1600,[int]$Height=900,[String]$Extra='',[String]$Map='/Game/Yigao/Yigao',[String]$Launch='')
. "$PSScriptRoot\env.ps1"
$log="$W\logs\Shot_$Name.log"
$dest=("$W\renders\$Name.png").Replace('\','/')
$game="$UE\Engine\Binaries\Win64\UnrealEditor.exe"
$cmds="r.HighResScreenshotDelay $Delay,r.ScreenPercentage 100,t.MaxFPS 0,DisableAllScreenMessages,$Extra,HighResShot filename=$dest $($Width)x$Height"
$opts=@($Proj,$Map,'-game','-RenderOffscreen','-windowed',"-resx=$Width","-resy=$Height",'-NoSound','-corelimit=8','-NoSplash','-nop4','-NoLiveCoding','-noanalytics','-NoScreenMessages','-unattended','-NoCrashDialog','-NoSteam','-nothreadtimeout','-benchmark',"-benchmarkseconds=$([Math]::Ceiling($Delay/30)+8)",'-fps=30',"-ExecCmds=$cmds","-abslog=$log")
if($Launch){$game=$Launch;$opts=$opts[1..($opts.Length-1)]}
if($game -eq "$UE\Engine\Binaries\Win64\UnrealEditor.exe"){$game="$UE\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"}
if($Launch){
    $argsLine=($opts | ForEach-Object {if($_.Contains(' ')){$_ -replace '^-ExecCmds=(.*)$','-ExecCmds="$1"'}else{$_}}) -join ' '
    $job=Start-Process -FilePath $game -ArgumentList $argsLine -WorkingDirectory (Split-Path $game) -WindowStyle Hidden -Wait -PassThru
    $code=$job.ExitCode
} else {
    & $game @opts *> "$W\logs\Shot_$Name.stdout.txt"
    $code=$LASTEXITCODE
}
Get-Content -LiteralPath $log -Tail 220 |Select-String 'Screenshot|Error:|Took |display: Saving|exit requested'| Select-Object -Last 9 -ExpandProperty Line
if(Test-Path -LiteralPath $dest){Get-Item -LiteralPath $dest|Select-Object Name,Length}
exit $code
