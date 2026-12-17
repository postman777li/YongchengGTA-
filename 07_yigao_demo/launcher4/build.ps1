$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    $csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
    Add-Type -AssemblyName System.Drawing
    $images = @()
    $sizes = @(16,24,32,48,64,128,256)
    foreach ($n in $sizes) {
        $b = [System.Drawing.Bitmap]::new($n,$n)
        $g = [System.Drawing.Graphics]::FromImage($b)
        $g.Clear([System.Drawing.Color]::FromArgb(14,20,22))
        $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
        $g.ScaleTransform(($n/72.0),($n/72.0))
        $g.TranslateTransform(7.5,4)
        foreach($part in @(
            @{ tint='#FFC042'; coords=@(0,53,16,11,36,11,29,29,22,29,13,53) },
            @{ tint='#FEFBF0'; coords=@(20,53,28,35,35,35,44,11,57,11,41,53) }
        )) {
            $brush = [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($part.tint))
            $xy = $part.coords
            [Drawing.PointF[]]$points = for ($i=0;$i -lt $xy.Count;$i+=2) {[Drawing.PointF]::new($xy[$i],$xy[$i+1])}
            $g.FillPolygon($brush,$points)
            $brush.Dispose()
        }
        $g.Dispose()
        $buf = [IO.MemoryStream]::new()
        $b.Save($buf,[System.Drawing.Imaging.ImageFormat]::Png)
        $images += ,$buf.ToArray()
        $buf.Dispose()
        $b.Dispose()
    }
    $writer = [IO.BinaryWriter]::new([IO.File]::Create((Join-Path $PSScriptRoot 'mark.ico')))
    try {
        $writer.Write([UInt16]0)
        $writer.Write([UInt16]1)
        $writer.Write([UInt16]$sizes.Count)
        $offset = 6 + 16 * $sizes.Count
        for ($i=0;$i -lt $sizes.Count;$i++) {
            $n=[byte]($sizes[$i]%256)
            $writer.Write($n)
            $writer.Write($n)
            $writer.Write([UInt16]0)
            $writer.Write([UInt16]1)
            $writer.Write([UInt16]32)
            $writer.Write([int]$images[$i].Length)
            $writer.Write([int]$offset)
            $offset += $images[$i].Length
        }
        foreach($png in $images) { $writer.Write([byte[]]$png) }
    } finally { $writer.Dispose() }
    & $csc /nologo /target:winexe /platform:x64 /optimize+ /codepage:65001 /win32icon:mark.ico /win32manifest:launcher.manifest /out:永城双城.exe /reference:System.Drawing.dll /reference:System.Windows.Forms.dll Launcher.cs Artwork.cs
    if ($LASTEXITCODE) {throw 'Launcher compile failed'}
} finally {Pop-Location}
