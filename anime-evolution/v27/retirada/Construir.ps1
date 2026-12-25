param(
 [Parameter(Mandatory=$true)][string]$PaperHome,
 [Parameter(Mandatory=$true)][string]$JdkBin,
 [Parameter(Mandatory=$true)][string]$OutputDir,
 [string]$ReferenceJar
)
$ErrorActionPreference='Stop'
$src=$PSScriptRoot
$paper=(Resolve-Path -LiteralPath $PaperHome).Path
$jdk=(Resolve-Path -LiteralPath $JdkBin).Path
if(Test-Path -LiteralPath $OutputDir){throw 'OutputDir must be new'}
$api=@(Get-ChildItem (Join-Path $paper 'libraries') -Recurse -Filter 'paper-api-26.4.build.66-alpha.jar')
if($api.Count -ne 1){throw 'Paper 26.4 build 66 API required'}
$version=((& (Join-Path $jdk 'javac.exe') -version 2>&1)|Out-String).Trim()
if($version -notmatch '^javac 25(\.|$)'){throw "JDK 25 required: $version"}
New-Item -ItemType Directory -Path $OutputDir|Out-Null
$out=(Resolve-Path -LiteralPath $OutputDir).Path
$classes=Join-Path $out 'classes';$test=Join-Path $out 'test-classes'
New-Item -ItemType Directory -Path $classes,$test|Out-Null
$cp=@((Get-ChildItem (Join-Path $paper 'libraries') -Recurse -Filter '*.jar').FullName) -join ';'
$quote={param($s) '"'+$s.Replace('\','/')+'"'}
$argsFile=Join-Path $out 'javac.args'
$lines=@('-encoding','UTF-8','-cp',(& $quote $cp),'-d',(& $quote $classes),(& $quote (Join-Path $src 'Plan.java')),(& $quote (Join-Path $src 'Retirada.java')))
[IO.File]::WriteAllLines($argsFile,$lines,[Text.UTF8Encoding]::new($false))
& (Join-Path $jdk 'javac.exe') "@$argsFile"
if($LASTEXITCODE -ne 0){throw 'Compile failed'}
& (Join-Path $jdk 'javac.exe') -encoding UTF-8 -cp $classes -d $test (Join-Path $src 'PlanFixture.java')
if($LASTEXITCODE -ne 0){throw 'Fixture compile failed'}
& (Join-Path $jdk 'java.exe') -cp "$classes;$test" nekomc.retirada.PlanFixture
if($LASTEXITCODE -ne 0){throw 'Fixture failed'}
$jar=Join-Path $out 'NekoMCParcelaRetirada-0.1.1.jar'
& (Join-Path $jdk 'jar.exe') --create --file $jar -C $src plugin.yml -C $classes nekomc
if($LASTEXITCODE -ne 0){throw 'JAR failed'}
if($ReferenceJar){
 Add-Type -AssemblyName System.IO.Compression.FileSystem
 $ref=[IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $ReferenceJar).Path);$built=[IO.Compression.ZipFile]::OpenRead($jar)
 try{
  $a=@($ref.Entries|Where-Object {$_.FullName.EndsWith('.class')}|ForEach-Object FullName|Sort-Object)
  $b=@($built.Entries|Where-Object {$_.FullName.EndsWith('.class')}|ForEach-Object FullName|Sort-Object)
  if(Compare-Object $a $b){throw 'Class entry sets differ'}
  $sha=[Security.Cryptography.SHA256]::Create()
  foreach($name in $a){$s1=$ref.GetEntry($name).Open();$s2=$built.GetEntry($name).Open();try{$h1=[Convert]::ToHexString($sha.ComputeHash($s1));$h2=[Convert]::ToHexString($sha.ComputeHash($s2));if($h1 -ne $h2){throw "Class bytes differ: $name"};Write-Host "$name $h1"}finally{$s1.Dispose();$s2.Dispose()}}
  Write-Host "PASS identical class bytes: $($a.Count)"
 }finally{$ref.Dispose();$built.Dispose()}
}
Get-FileHash -LiteralPath $jar -Algorithm SHA256
