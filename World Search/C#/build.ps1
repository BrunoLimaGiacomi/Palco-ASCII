[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSCommandPath
$naudio = Join-Path $root 'NAudio.dll'
if (-not (Test-Path -LiteralPath $naudio -PathType Leaf)) {
    $cache = Join-Path $root 'packages'
    New-Item -ItemType Directory -Force -Path $cache | Out-Null
    $package = Join-Path $cache 'naudio.1.10.0.nupkg'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing 'https://api.nuget.org/v3-flatcontainer/naudio/1.10.0/naudio.1.10.0.nupkg' -OutFile $package
    if ((Get-FileHash -LiteralPath $package).Hash -ne 'E4A80EED41DAD794695F9C114432DE4667D20BDFA80825AA94D159708CF29217') {
        throw 'Unexpected NAudio package hash.'
    }
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [IO.Compression.ZipFile]::OpenRead($package)
    try {
        $entry = $zip.GetEntry('lib/net35/NAudio.dll')
        [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $naudio)
    } finally { $zip.Dispose() }
}
if ((Get-FileHash -LiteralPath $naudio).Hash -ne 'BC4BACC3B8B28D898F1671B79F216CCA439F95EB60CD32D3E3ECAFBECAC42780') {
    throw 'Unexpected NAudio.dll hash.'
}
$framework = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319'
if (-not (Test-Path -LiteralPath $framework)) { $framework = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319' }
$csc = Join-Path $framework 'csc.exe'
if (-not (Test-Path -LiteralPath $csc)) { throw 'The .NET Framework csc.exe compiler was not found.' }
$sources = @('Program.cs', 'Stage.cs', 'Art.cs', 'Sprites.cs') | ForEach-Object { Join-Path $root $_ }
$missing = $sources | Where-Object { -not (Test-Path -LiteralPath $_) }
if ($missing) { throw "Missing source: $($missing -join ', ')" }
$bin = Join-Path $root 'bin'
New-Item -ItemType Directory -Force -Path $bin | Out-Null
$exe = Join-Path $bin 'WorldSearch.exe'
& $csc /nologo /target:exe /optimize+ /langversion:5 "/out:$exe" "/reference:$naudio" @sources
if ($LASTEXITCODE -ne 0) { throw "Compilation failed ($LASTEXITCODE)." }
Copy-Item -LiteralPath $naudio -Destination $bin -Force
Copy-Item -LiteralPath (Join-Path $root 'score.tsv') -Destination $bin -Force
if (Test-Path -LiteralPath (Join-Path $root 'worldsearch.mp3')) { Copy-Item -LiteralPath (Join-Path $root 'worldsearch.mp3') -Destination $bin -Force }
Write-Host "Build succeeded: $exe"
