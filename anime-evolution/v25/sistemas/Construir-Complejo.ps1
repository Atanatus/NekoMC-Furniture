param(
 [Parameter(Mandatory=$true)][string]$PaperLab,
 [string]$JdkBin='C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot\bin',
 [string]$OutputDir=(Join-Path $PSScriptRoot ('build-'+(Get-Date -Format 'yyyyMMdd-HHmmssfff')))
)
$ErrorActionPreference='Stop'
$lab=(Resolve-Path -LiteralPath $PaperLab).Path
$src=$PSScriptRoot
$jdk=(Resolve-Path -LiteralPath $JdkBin).Path
if(Test-Path -LiteralPath $OutputDir){throw 'Use un directorio nuevo'}
$paper=Join-Path $lab 'versions\26.4\paper-26.4.jar'
$api=(Get-ChildItem (Join-Path $lab 'libraries') -Recurse -Filter '*paper-api-26.4.build.66-alpha.jar').FullName
if(@($api).Count -ne 1 -or -not(Test-Path -LiteralPath $paper)){throw 'Paper 26.4 build66 no localizado'}
New-Item -ItemType Directory -Path $OutputDir -Force|Out-Null
$out=(Resolve-Path -LiteralPath $OutputDir).Path
$o=Join-Path $out 'classes'
New-Item -ItemType Directory -Path $o|Out-Null
$cp=(@($paper)+@((Get-ChildItem (Join-Path $lab 'libraries') -Recurse -Filter *.jar).FullName)) -join ';'
$quote={param($s) '"' + $s.Replace('\','/') + '"'}
$argfile=Join-Path $out 'javac.args'
$lines=@('-encoding','UTF-8','-cp',(& $quote $cp),'-d',(& $quote $o),(& $quote (Join-Path $src 'Complejo.java')),(& $quote (Join-Path $src 'ComplexMath.java')),(& $quote (Join-Path $src 'ComplexMathTest.java')))
[IO.File]::WriteAllLines($argfile,$lines,[Text.UTF8Encoding]::new($false))
& (Join-Path $jdk 'javac.exe') "@$argfile"
if($LASTEXITCODE -ne 0){throw 'Compilacion fallida'}
& (Join-Path $jdk 'java.exe') -cp $o 'nekomc.complejo.ComplexMathTest'
if($LASTEXITCODE -ne 0){throw 'Pruebas fallidas'}
$jar=Join-Path $out 'NekoMCComplejo-0.1.3.jar'
& (Join-Path $jdk 'jar.exe') --create --file $jar -C $src plugin.yml -C $o nekomc
if($LASTEXITCODE -ne 0){throw 'JAR fallido'}
Get-FileHash -LiteralPath $jar -Algorithm SHA256
Write-Host 'PASS | build offline | servidor y mundo sin cambios'

