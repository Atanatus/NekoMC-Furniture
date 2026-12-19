[CmdletBinding()]
param([switch]$Comprobar,[switch]$PruebaLocal)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=Join-Path $env:USERPROFILE 'Downloads\NekoMC-Paper'
$u=$PSScriptRoot
$m=Get-Content -LiteralPath "$u\hashes.json" -Raw | ConvertFrom-Json
$pack=Join-Path $u $m.packName
$jar=Join-Path $u 'NekoMCCatalog.jar'
$url='https://raw.githubusercontent.com/Atanatus/NekoMC-Furniture/main/'+$m.publicPath
function Digest([string]$p){(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash}
if ((Digest $pack) -ne $m.pack -or (Digest $jar) -ne $m.jar -or (Get-FileHash -LiteralPath $pack -Algorithm SHA1).Hash -ne $m.sha1){throw 'Archivos del instalador no coinciden. Sin cambios.'}
if(!$PruebaLocal){
  $remote=Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 30
  $digest=[BitConverter]::ToString([System.Security.Cryptography.SHA256]::Create().ComputeHash([byte[]]$remote.Content)).Replace('-','')
  if($digest -ne $m.pack){throw 'El pack publico no coincide. Sin cambios.'}
}
if($Comprobar){Write-Output 'JAR y recursos verificados. Sin cambios.';return}
$enc=[Text.UTF8Encoding]::new($false,$true)
$stage=Join-Path $u ('prueba-'+[guid]::NewGuid().ToString('N'))
if($PruebaLocal){
 $null=New-Item -ItemType Directory -Path "$stage\plugins"
 Copy-Item -LiteralPath "$root\server.properties" -Destination $stage
 Copy-Item -LiteralPath "$root\plugins\NekoMCCatalog.jar" -Destination "$stage\plugins"
 $root=$stage
}
$props=Join-Path $root 'server.properties'
$active=Join-Path $root 'plugins\NekoMCCatalog.jar'
$local=Join-Path $env:APPDATA '.minecraft\resourcepacks\NekoMC-Furniture-con-Losas.zip'
$oldJar=Digest $active
$old=[IO.File]::ReadAllText($props,$enc)
$prior=Digest $props
if($oldJar -eq $m.jar -and $old -match "(?m)^resource-pack-sha1=$($m.sha1)\r?$"){Write-Output 'Seto podado ya instalado.';return}
if($oldJar -ne $m.oldJar -or $old -notmatch "(?m)^resource-pack-sha1=$($m.oldSha1)\r?$"){throw 'El catalogo o el pack activo no es Firmamento Galaxy. No se ha modificado nada.'}
if(!$PruebaLocal){
 $java=@(Get-CimInstance Win32_Process -Filter "Name='java.exe' OR Name='javaw.exe'")
 $busy=@($java | Where-Object { $_.CommandLine -match '(?i)-jar\s+(?:"[^"]*paper\.jar"|[^\s"]*paper\.jar)(?=\s|$)|net\.minecraft\.client\.main\.Main|--gameDir' })
 $listener=@(netstat -ano -p tcp | Select-String '\s[^\s]+:25565\s+\S+\s+(LISTENING|ESCUCHANDO)\s+')
 if($busy.Count -or $listener.Count){throw 'Escribe stop en la consola de Paper y cierra Minecraft. No se ha modificado nada.'}
}
$new=$old
foreach($kv in @(@('resource-pack',$url),@('resource-pack-sha1',$m.sha1))){
  $re=[regex]::new('(?m)^'+[regex]::Escape($kv[0])+'=[^\r\n]*')
  if($re.Matches($new).Count -ne 1){throw 'Formato de propiedades inesperado.'}
  $new=$re.Replace($new,($kv[0]+'='+$kv[1]),1)
}
$stageProps=Join-Path $u ('plantas-'+[guid]::NewGuid().ToString('N')+'.properties')
[IO.File]::WriteAllText($stageProps,$new,$enc)
$plan=@(@{dst=$active;src=$jar;prior=$oldJar},@{dst=$props;src=$stageProps;prior=$prior})
if(!$PruebaLocal -and (Test-Path -LiteralPath $local -PathType Leaf)){
 $oldLocal=(Get-FileHash -LiteralPath $local -Algorithm SHA1).Hash
 if($oldLocal -in @($m.oldSha1,'89986a55c434f64e9a9055a07ce694b24f3ac5ba')){
  $plan+=@{dst=$local;src=$pack;prior=(Digest $local)}
 }
}
$bak=if($PruebaLocal){Join-Path $root 'respaldo'}else{Join-Path $env:USERPROFILE ('Downloads\NekoMC-Backups\Seto-Podado-'+(Get-Date -Format yyyyMMdd-HHmmssfff))}
$null=New-Item -ItemType Directory -Path $bak
$done=@()
try{
 foreach($op in $plan){
  if((Digest $op.dst) -ne $op.prior){throw "Archivo modificado durante la instalacion: $($op.dst)"}
  $tmp=$op.dst+'.seto.'+[guid]::NewGuid().ToString('N')+'.tmp'
  $copy=Join-Path $bak (Split-Path -Leaf $op.dst)
  try {
   [IO.File]::Copy($op.src,$tmp)
   [IO.File]::Replace($tmp,$op.dst,$copy)
   $done+=@{dst=$op.dst;bak=$copy}
   if((Digest $op.dst) -ne (Digest $op.src) -or (Digest $copy) -ne $op.prior){throw 'Fallo en la comprobacion final.'}
  }finally{if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp}}
 }
}catch{
 foreach($op in $done){[IO.File]::Copy($op.bak,$op.dst,$true)}
 throw
}finally{if(Test-Path -LiteralPath $stageProps){Remove-Item -LiteralPath $stageProps}}
if($PruebaLocal){Write-Output "PASS: instalacion en copia, sin modificar Paper. $root";return}
Write-Output "INSTALADO: 36 piezas nuevas y 20 trasladadas a /seto. Paper sigue apagado. Respaldo: $bak."
