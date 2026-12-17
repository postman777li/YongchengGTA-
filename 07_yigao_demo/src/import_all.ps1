param([string]$Books='v4Main,v4Front,v4Trim,landmarks,traffic',[string]$Label='world',[int]$Budget=95000000,[switch]$SkipMats)
. "$PSScriptRoot\env.ps1"
$env:V4_BOOKS=$Books
$env:V4_BUDGET="$Budget"
$env:V4_STAGE='materials'
if(!$SkipMats){Invoke-YigaoEditor 'city_import' "$($Label)_surfaces" @('-AllowCommandletRendering','-RenderOffscreen','-NoSound')}
$env:V4_STAGE='model'
$env:V4_REDO=''
for($i=0;$i -lt 13;$i++){
    Invoke-YigaoEditor 'city_import' "$($Label)_$i"
    $tail=Get-Content "$W/city_import.txt" -Tail 1 -Encoding utf8
    if($tail -eq 'FINISH 0 0'){break}
}

