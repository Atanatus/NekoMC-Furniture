param([Parameter(Mandatory=$true)][string]$PaperHome,[Parameter(Mandatory=$true)][string]$JdkBin,[Parameter(Mandatory=$true)][string]$OutputDir)
$ErrorActionPreference='Stop'
$src=$PSScriptRoot;$paper=(Resolve-Path -LiteralPath $PaperHome).Path;$jdk=(Resolve-Path -LiteralPath $JdkBin).Path
if(Test-Path -LiteralPath $OutputDir){throw 'Use new output folder'}
$api=@(Get-ChildItem (Join-Path $paper 'libraries') -Recurse -Filter 'paper-api-26.4.build.66-alpha.jar')
if($api.Count -ne 1){throw 'Paper 26.4 build 66 API required'}
$ver=((& (Join-Path $jdk 'javac.exe') -version 2>&1)|Out-String).Trim();if($ver -notmatch '^javac 25(\.|$)'){throw 'JDK25 required'}
New-Item -ItemType Directory -Path $OutputDir|Out-Null;$out=(Resolve-Path -LiteralPath $OutputDir).Path
$classes=Join-Path $out 'classes';$test=Join-Path $out 'test-classes';New-Item -ItemType Directory -Path $classes,$test|Out-Null
$cp=@((Get-ChildItem (Join-Path $paper 'libraries') -Recurse -Filter '*.jar').FullName) -join ';';$q={param($s) '"'+$s.Replace('\','/')+'"'}
$lines=@('-encoding','UTF-8','-cp',(& $q $cp),'-d',(& $q $classes),(& $q (Join-Path $src 'StadiumCore.java')),(& $q (Join-Path $src 'StadiumPlugin.java')))
$argsFile=Join-Path $out 'javac.args';[IO.File]::WriteAllLines($argsFile,$lines,[Text.UTF8Encoding]::new($false))
& (Join-Path $jdk 'javac.exe') "@$argsFile";if($LASTEXITCODE -ne 0){throw 'Compile failed'}
& (Join-Path $jdk 'javac.exe') -encoding UTF-8 -cp $classes -d $test (Join-Path $src 'StadiumCoreTest.java');if($LASTEXITCODE -ne 0){throw 'Test compile failed'}
& (Join-Path $jdk 'java.exe') -Xmx256m -cp "$classes;$test" nekomc.stadium.StadiumCoreTest;if($LASTEXITCODE -ne 0){throw 'Tests failed'}
$jar=Join-Path $out 'NekoMCEstadio-0.1.0-LAB.jar';& (Join-Path $jdk 'jar.exe') --create --file $jar -C $src plugin.yml -C $classes nekomc;if($LASTEXITCODE -ne 0){throw 'Jar failed'}
Get-FileHash -LiteralPath $jar -Algorithm SHA256
