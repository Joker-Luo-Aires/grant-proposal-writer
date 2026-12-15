# Only open local, checked PPTX files, read-only in a hidden window.
param([Parameter(Mandatory=$true)][string]$Deck,
      [Parameter(Mandatory=$true)][string]$Stem,
      [ValidateRange(1200,6000)][int]$Pixels=2400)
$ErrorActionPreference = 'Stop'
$src = (Get-Item -LiteralPath $Deck).FullName
if ([IO.Path]::GetExtension($src) -ine '.pptx') {throw 'Expected a PowerPoint file'}
$app = New-Object -ComObject PowerPoint.Application
$pres = $null
try {
    $pres = $app.Presentations.Open($src, -1, 0, 0)
    $h = [int][Math]::Round($Pixels * $pres.PageSetup.SlideHeight / $pres.PageSetup.SlideWidth)
    for ($i=1; $i -le $pres.Slides.Count; $i++) {
        $png = ('{0}-{1:D2}.png' -f $Stem,$i)
        if (Test-Path -LiteralPath $png) { throw "Output exists $png" }
        $slide = $pres.Slides.Item($i)
        try { $slide.Export($png, 'PNG', $Pixels, $h) }
        finally { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($slide) }
        if (!(Test-Path -LiteralPath $png)) { throw "Export failed $i" }
    }
} finally {
    if ($null -ne $pres) {
        $pres.Close()
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($pres)
    }
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)
}
