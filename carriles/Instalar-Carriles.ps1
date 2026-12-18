param([switch]$Comprobar)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:USERPROFILE 'Downloads\NekoMC-Paper'
$jar = 'NekoMCCarriles-1.0.0.jar'
$hash = 'B5A9007C9C2ECFC591395A01C734E0A3F11156A43B7943561615C40BAB05474C'
$target = Join-Path $root 'plugins\NekoMCCarriles.jar'
$source = Join-Path (Split-Path -Parent $PSCommandPath) $jar
function CheckJar([string]$path) {
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "No encuentro $path" }
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $hash) { throw 'El JAR no coincide con la version verificada. Sin cambios.' }
}
CheckJar $source
if ($Comprobar) { Write-Output 'JAR verificado. No se ha modificado el servidor.'; return }
if (-not (Test-Path -LiteralPath (Join-Path $root 'paper.jar') -PathType Leaf)) { throw 'No encuentro el servidor Paper.' }
$props = Get-Content -LiteralPath (Join-Path $root 'server.properties')
if ($props -notcontains 'level-name=world_20261213_171300') { throw 'El mundo activo no coincide con el plano de rutas.' }
$port = ($props | Where-Object { $_ -match '^server-port=\d+$' } | Select-Object -First 1) -replace '^server-port=',''
if (-not $port) { throw 'No se pudo identificar el puerto de Paper.' }
$process = Get-CimInstance Win32_Process -Filter "Name='java.exe' OR Name='javaw.exe'" | Where-Object { $_.CommandLine -match '(?i)-jar\s+(?:"[^"]*paper\.jar"|[^\s"]*paper\.jar)(?=\s|$)' }
$listen = netstat -ano -p tcp | Select-String "\s[^\s]+:$port\s+\S+\s+(LISTENING|ESCUCHANDO)\s+"
if ($process -or $listen) { throw 'Primero escribe stop en tu consola de Paper y espera a que se apague. No se ha tocado nada.' }
if (Test-Path -LiteralPath $target) {
    if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -eq $hash) { Write-Output 'Marcadores de carril ya esta instalada.'; return }
    throw 'Ya existe otra version de Marcadores de carril. No se ha sobrescrito.'
}
$tmp = $target + '.' + [guid]::NewGuid().ToString('N') + '.tmp'
try {
    Copy-Item -LiteralPath $source -Destination $tmp
    CheckJar $tmp
    [IO.File]::Move($tmp,$target)
} finally {
    if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp }
}
Write-Output 'Marcadores de carril instalada. Arranca Paper en tu PowerShell. No se han tocado el mundo, el catalogo ni el pack de recursos.'


