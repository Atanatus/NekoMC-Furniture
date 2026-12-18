param([switch]$Comprobar)
$ErrorActionPreference = 'Stop'
$d = Join-Path $env:USERPROFILE 'Downloads\NekoMC-Paper'
$props = Join-Path $d 'server.properties'
$oldHash = '89986a55c434f64e9a9055a07ce694b24f3ac5ba'
$hash = '017dd0d9d525712371f747dad53bcb82cad02de7'
$url = 'https://raw.githubusercontent.com/Atanatus/NekoMC-Furniture/main/NekoMC-Furniture-Asfalto-017dd0d9d525.zip'
$download = Join-Path $env:TEMP ('nekomc-asfalto-' + [guid]::NewGuid().ToString('N') + '.zip')
try {
  Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $download
  if ((Get-FileHash -LiteralPath $download -Algorithm SHA1).Hash.ToLowerInvariant() -ne $hash) { throw 'El pack publico no coincide. Sin cambios.' }
} finally {
  if (Test-Path -LiteralPath $download) { Remove-Item -LiteralPath $download -Force }
}
if ($Comprobar) { Write-Output 'Pack publico verificado. No se ha tocado el servidor.'; return }
if (-not (Test-Path -LiteralPath $props -PathType Leaf)) { throw 'No encuentro server.properties.' }
$java = @(Get-CimInstance Win32_Process -Filter "Name='java.exe' OR Name='javaw.exe'")
$running = @($java | Where-Object { $_.CommandLine -match '(?i)-jar\s+(?:"[^"]*paper\.jar"|[^\s"]*paper\.jar)(?=\s|$)' })
$listener = @(netstat -ano -p tcp | Select-String '\s[^\s]+:25565\s+\S+\s+LISTENING\s+')
if ($running.Count -or $listener.Count) { throw 'Primero escribe stop en la consola de Paper. No se ha modificado nada.' }
$encoding = [Text.UTF8Encoding]::new($false,$true)
$original = [IO.File]::ReadAllText($props,$encoding)
$foundHashes = [regex]::Matches($original,'(?m)^resource-pack-sha1=([0-9a-fA-F]{40})[ \t]*\r?$')
$foundURLs = [regex]::Matches($original,'(?m)^resource-pack=[^\r\n]*')
if ($foundHashes.Count -ne 1 -or $foundURLs.Count -ne 1) { throw 'Configuracion inesperada. Sin cambios.' }
$prior = $foundHashes[0].Groups[1].Value.ToLowerInvariant()
if ($prior -eq $hash -and $foundURLs[0].Value -eq "resource-pack=$url") { Write-Output 'Asfalto ya instalado.'; return }
if ($prior -ne $oldHash) { throw 'El pack activo no es Cocina. No se ha sustituido.' }
$updated = [regex]::Replace($original,'(?m)^resource-pack=[^\r\n]*',"resource-pack=$url")
$updated = [regex]::Replace($updated,'(?m)^resource-pack-sha1=[^\r\n]*',"resource-pack-sha1=$hash")
$stamp = Get-Date -Format 'yyyyMMdd-HHmmssfff'
$temp = Join-Path $d "server.properties.asfalto-$stamp.tmp"
$backup = Join-Path $d "server.properties.antes-asfalto-$stamp.bak"
[IO.File]::WriteAllText($temp,$updated,$encoding)
[IO.File]::Replace($temp,$props,$backup)
Write-Output 'Asfalto instalado. Arranca Paper desde tu PowerShell cuando quieras.'
Write-Output '//set minecraft:petrified_oak_slab[type=double,waterlogged=false]'
