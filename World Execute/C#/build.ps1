[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSCommandPath
$projectDirectory = Join-Path $repoRoot 'Execute.SingAlone(Me)'
$packagesConfig = Join-Path $projectDirectory 'packages.config'
$packagesDirectory = Join-Path $repoRoot 'packages'
$outputDirectory = Join-Path $projectDirectory 'bin\Release'

if (-not (Test-Path -LiteralPath $packagesConfig -PathType Leaf)) {
    throw "Missing NuGet manifest: $packagesConfig"
}

# NuGet is fetched only from NuGet's official HTTPS distribution endpoint.
$nugetExe = Join-Path ([System.IO.Path]::GetTempPath()) 'Execute.SingAlone-Me-nuget.exe'
if (-not (Test-Path -LiteralPath $nugetExe -PathType Leaf)) {
    Write-Host 'Downloading NuGet command-line client from dist.nuget.org...'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing `
        -Uri 'https://dist.nuget.org/win-x86-commandline/latest/nuget.exe' `
        -OutFile $nugetExe
}
$nugetSignature = Get-AuthenticodeSignature -LiteralPath $nugetExe
if ($nugetSignature.Status -ne 'Valid' -or
    $nugetSignature.SignerCertificate.Subject -ne 'CN=Microsoft Corporation, O=Microsoft Corporation, L=Redmond, S=Washington, C=US') {
    throw "NuGet client signature validation failed: $($nugetSignature.Status)"
}

Write-Host 'Restoring packages from api.nuget.org...'
& $nugetExe restore $packagesConfig `
    -PackagesDirectory $packagesDirectory `
    -Source 'https://api.nuget.org/v3/index.json' `
    -NonInteractive
if ($LASTEXITCODE -ne 0) {
    throw "NuGet restore failed with exit code $LASTEXITCODE."
}

$frameworkDirectory = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319'
if (-not (Test-Path -LiteralPath $frameworkDirectory -PathType Container)) {
    $frameworkDirectory = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319'
}
$csc = Join-Path $frameworkDirectory 'csc.exe'
if (-not (Test-Path -LiteralPath $csc -PathType Leaf)) {
    throw 'The .NET Framework 4 C# compiler (csc.exe) was not found.'
}

$packageReferences = @(
    (Join-Path $packagesDirectory 'Microsoft.Win32.Registry.4.7.0\lib\net461\Microsoft.Win32.Registry.dll'),
    (Join-Path $packagesDirectory 'NAudio.2.2.1\lib\net472\NAudio.dll'),
    (Join-Path $packagesDirectory 'NAudio.Asio.2.2.1\lib\netstandard2.0\NAudio.Asio.dll'),
    (Join-Path $packagesDirectory 'NAudio.Core.2.2.1\lib\netstandard2.0\NAudio.Core.dll'),
    (Join-Path $packagesDirectory 'NAudio.Midi.2.2.1\lib\netstandard2.0\NAudio.Midi.dll'),
    (Join-Path $packagesDirectory 'NAudio.Wasapi.2.2.1\lib\netstandard2.0\NAudio.Wasapi.dll'),
    (Join-Path $packagesDirectory 'NAudio.WinForms.2.2.1\lib\net472\NAudio.WinForms.dll'),
    (Join-Path $packagesDirectory 'NAudio.WinMM.2.2.1\lib\netstandard2.0\NAudio.WinMM.dll'),
    (Join-Path $packagesDirectory 'System.Security.AccessControl.4.7.0\lib\net461\System.Security.AccessControl.dll'),
    (Join-Path $packagesDirectory 'System.Security.Principal.Windows.4.7.0\lib\net461\System.Security.Principal.Windows.dll')
)
$missingReferences = $packageReferences | Where-Object { -not (Test-Path -LiteralPath $_ -PathType Leaf) }
if ($missingReferences) {
    throw "Restored assembly is missing: $($missingReferences -join ', ')"
}

New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null
[xml]$project = Get-Content -LiteralPath (Join-Path $projectDirectory 'Execute.SingAlone(Me).csproj') -Raw
$sources = @($project.Project.ItemGroup | ForEach-Object { $_.SelectNodes("*[local-name()='Compile']") } |
    ForEach-Object { Join-Path $projectDirectory $_.Include })
if ($sources.Count -eq 0) {
    throw "No C# source files found in $projectDirectory"
}

$exePath = Join-Path $outputDirectory 'Execute.SingAlone(Me).exe'
$references = @(
    (Join-Path $frameworkDirectory 'System.dll'),
    (Join-Path $frameworkDirectory 'System.Core.dll'),
    (Join-Path $frameworkDirectory 'System.Data.dll'),
    (Join-Path $frameworkDirectory 'System.Data.DataSetExtensions.dll'),
    (Join-Path $frameworkDirectory 'System.Net.Http.dll'),
    (Join-Path $frameworkDirectory 'System.Xml.dll'),
    (Join-Path $frameworkDirectory 'System.Xml.Linq.dll'),
    (Join-Path $frameworkDirectory 'Microsoft.CSharp.dll'),
    (Join-Path $frameworkDirectory 'netstandard.dll')
)
$references += $packageReferences
$compilerArguments = @('/nologo', '/target:exe', '/optimize+', '/debug:pdbonly', '/langversion:5', "/out:$exePath")
$compilerArguments += $references | ForEach-Object { "/reference:$_" }
$compilerArguments += $sources

Write-Host "Compiling with $csc..."
& $csc @compilerArguments
if ($LASTEXITCODE -ne 0) {
    throw "C# compilation failed with exit code $LASTEXITCODE."
}

$packageReferences | ForEach-Object {
    Copy-Item -LiteralPath $_ -Destination $outputDirectory -Force
}
Copy-Item -LiteralPath (Join-Path $projectDirectory 'App.config') -Destination "$exePath.config" -Force
$textFilesSource = Join-Path $projectDirectory 'textFiles'
$textFilesDestination = Join-Path $outputDirectory 'textFiles'
New-Item -ItemType Directory -Force -Path $textFilesDestination | Out-Null
Get-ChildItem -LiteralPath $textFilesSource -Filter '*.txt' -File | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $textFilesDestination -Force
}

Write-Host "Build succeeded: $exePath"
