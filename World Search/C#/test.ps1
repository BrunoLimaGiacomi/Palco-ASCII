param([switch]$Device)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    . .\build.ps1
    & $csc /nologo /target:exe /optimize+ /langversion:5 /main:Checks /out:bin\Checks.exe "/reference:$naudio" @sources Checks.cs
    if ($LASTEXITCODE -ne 0) { throw 'Test build failed' }
    if ($Device) { & .\bin\Checks.exe --device } else { & .\bin\Checks.exe }
    if ($LASTEXITCODE -ne 0) { throw 'Test failed' }
} finally { Pop-Location }
