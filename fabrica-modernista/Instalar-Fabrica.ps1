[CmdletBinding()]
param([switch]$Comprobar,[switch]$PruebaLocal)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$root=Join-Path $env:USERPROFILE 'Downloads\NekoMC-Paper'
$u=$PSScriptRoot
$m=Get-Content -LiteralPath "$u\hashes.json" -Raw | ConvertFrom-Json
$pack=Join-Path $u $m.packName
$url='https://raw.githubusercontent.com/Atanatus/NekoMC-Furniture/main/fabrica-modernista/'+$m.packName
if((Get-FileHash -LiteralPath $pack -Algorithm SHA256).Hash -ne $m.sha256 -or (Get-FileHash -LiteralPath $pack -Algorithm SHA1).Hash -ne $m.sha1){throw 'El pack local no coincide. Sin cambios.'}
if(!$PruebaLocal){
 $web=Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 30
 $sha=[Security.Cryptography.SHA256]::Create()
 try {$digest=[BitConverter]::ToString($sha.ComputeHash([byte[]]$web.Content)).Replace('-','')}finally{$sha.Dispose()}
 if($digest -ne $m.sha256){throw 'El pack publico no coincide. Sin cambios.'}
}
if($Comprobar){Write-Output 'Pack verificado. Sin cambios.';return}
if($PruebaLocal){
 $mock=Join-Path $u ('prueba-'+[guid]::NewGuid().ToString('N'))
 New-Item -ItemType Directory -Path $mock | Out-Null
 Copy-Item -LiteralPath "$root\server.properties" -Destination $mock
 $root=$mock
}
$p=Join-Path $root 'server.properties'
$enc=[Text.UTF8Encoding]::new($false,$true)
$prior=(Get-FileHash -LiteralPath $p).Hash
$before=[IO.File]::ReadAllText($p,$enc)
$uRE=[regex]::new('(?m)^resource-pack=[^\r\n]*')
$hRE=[regex]::new('(?m)^resource-pack-sha1=([0-9a-fA-F]{40})[ \t]*(?=\r?$)')
if($uRE.Matches($before).Count -ne 1 -or $hRE.Matches($before).Count -ne 1){throw 'Configuracion inesperada. Sin cambios.'}
$active=$hRE.Match($before).Groups[1].Value
if($active -eq $m.sha1 -and ($uRE.Match($before).Value.Replace("\:",":") -eq "resource-pack=$url")){Write-Output 'Factory Modernist ya instalado.';return}
if($active -notin @($m.oldSha1)){throw 'El pack activo no es compatible. No se ha modificado nada.'}
if(!$PruebaLocal){
 $java=@(Get-CimInstance Win32_Process -Filter "Name='java.exe' OR Name='javaw.exe'")
 $busy=@($java | Where-Object { $_.CommandLine -match '(?i)-jar\s+(?:"[^"]*paper\.jar"|[^\s"]*paper\.jar)(?=\s|$)' })
 $portRE=[regex]::Match($before,'(?m)^server-port=(\d+)\r?$')
 if(!$portRE.Success){throw 'No se pudo identificar el puerto de Paper. Sin cambios.'}
 $port=$portRE.Groups[1].Value
 $listener=@(netstat -ano -p tcp | Select-String ('\s[^\s]+:'+ $port + '\s+\S+\s+(LISTENING|ESCUCHANDO)\s+'))
 if($busy.Count -or $listener.Count){throw 'Primero escribe stop en tu consola de Paper. Sin cambios.'}
}
if(!$PruebaLocal){
  python "$u\build.py" --check-world
  if($LASTEXITCODE -ne 0){throw 'Se detectaron bloques reservados en el mundo. Sin cambios.'}
}
$new=$hRE.Replace($uRE.Replace($before,"resource-pack=$url"),"resource-pack-sha1=$($m.sha1)")
$stamp=Get-Date -Format yyyyMMdd-HHmmssfff
$tmp="$p.feria-$stamp.tmp"
$bak="$p.antes-fabrica-modernista-$stamp.bak"
try{
 [IO.File]::WriteAllText($tmp,$new,$enc)
 if((Get-FileHash -LiteralPath $p).Hash -ne $prior){throw 'El archivo cambio mientras se preparaba la actualizacion.'}
 [IO.File]::Replace($tmp,$p,$bak)
 if((Get-FileHash -LiteralPath $bak).Hash -ne $prior -or [IO.File]::ReadAllText($p,$enc) -cne $new){
  [IO.File]::Copy($bak,$p,$true)
  throw 'La comprobacion final fallo. Configuracion restaurada.'
 }
}finally{if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp}}
if($PruebaLocal){Write-Output "PASS: configuracion en copia, respaldo verificado. $root";return}
Write-Output 'INSTALADO: Factory Modernist. Arranca Paper desde tu PowerShell.'
Write-Output 'Consulta LEEME.md para los 21 comandos de WorldEdit.'




