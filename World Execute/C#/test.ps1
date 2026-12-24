$ErrorActionPreference = 'Stop'
$project = Join-Path $PSScriptRoot 'Execute.SingAlone(Me)'
$test = Join-Path $project 'bin\Release\ScoreTest.exe'
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
& (Join-Path $PSScriptRoot 'build.ps1')
$sources = 'Stage.cs', 'Timeline.cs', 'Lyrics.cs', 'Scenes.cs', 'Illustrations.cs', 'Sprites.cs' | ForEach-Object { Join-Path $project $_ }
& $csc /nologo /optimize+ "/out:$test" $sources (Join-Path $PSScriptRoot 'tests\ScoreTest.cs')
if ($LASTEXITCODE) { throw 'Could not compile score tests.' }
& $test
if ($LASTEXITCODE) { throw 'Score tests failed.' }
