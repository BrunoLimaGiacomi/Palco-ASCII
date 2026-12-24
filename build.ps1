[CmdletBinding()]
param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

function Invoke-PalcoBuild {
    param([string]$Tool, [string[]]$Parameters)
    & $Tool @Parameters
    if ($LASTEXITCODE -ne 0) { throw "Failed to run $Tool ($LASTEXITCODE)" }
}

$root = $PSScriptRoot
$dist = Join-Path $root 'dist'
$envDir = Join-Path $dist 'venv'
Invoke-PalcoBuild $Python @('-m','venv',$envDir)
$interpreter = Join-Path $envDir 'Scripts\python.exe'
Invoke-PalcoBuild $interpreter @('-m','pip','install','--only-binary=:all:','pygame-ce==2.5.6','numpy==2.2.6','pyinstaller==6.22.3')
$common = $null
foreach ($row in Get-Content -Encoding UTF8 -LiteralPath "$root\launcher\catalog.tsv") {
    $name, $key, $duration = $row.Split([char]9)
    $folder = Join-Path $root $name
    $cs = Join-Path $folder 'C#'
    $py = Join-Path $folder 'Python'
    Invoke-PalcoBuild 'powershell.exe' @('-NoProfile','-ExecutionPolicy','Bypass','-File',"$cs\build.ps1")
    if ($key -eq 'show' -and $common) {
        Copy-Item -LiteralPath $common -Destination "$py\$name.exe" -Force
        continue
    }
    $entry = 'player.py'
    $output = $name
    $extra = @()
    switch ($key) {
        'show' { $common = "$py\$name.exe" }
        'exec' { $output = 'WorldExecute'; $extra = @('--add-data',"$py\score.json;.") }
        'search' { $output = 'WorldSearch'; $extra = @('--add-data',"$py\score.tsv;.") }
        default { $entry = "$name.py"; $extra = @('--add-data',"$py\$key.tsv;.") }
    }
    $argsBuild = @('-m','PyInstaller','--onefile','--windowed','--noconfirm','--log-level','WARN','--specpath',$dist,'--workpath',"$dist\work",'--name',$output,'--distpath',$py)
    Invoke-PalcoBuild $interpreter ($argsBuild + $extra + @("$py\$entry"))
}
Invoke-PalcoBuild $interpreter @("$root\launcher\pack.py")
Write-Host "OK - $dist\Palco ASCII.exe"
