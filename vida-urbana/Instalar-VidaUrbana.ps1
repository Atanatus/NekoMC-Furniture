param([switch]$Comprobar)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:USERPROFILE 'Downloads\NekoMC-Paper'
$jar = 'NekoMCVida-1.0.0.jar'
$hash = '759afb35f0d49bdc614dd5f921c271062e2ae798e2f59e8ae7610b2c18718bcd'
$target = Join-Path $root 'plugins\NekoMCVida.jar'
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
    if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -eq $hash) { Write-Output 'Vida Urbana ya esta instalada.'; return }
    throw 'Ya existe otra version de Vida Urbana. No se ha sobrescrito.'
}
$tmp = $target + '.' + [guid]::NewGuid().ToString('N') + '.tmp'
try {
    Copy-Item -LiteralPath $source -Destination $tmp
    CheckJar $tmp
    [IO.File]::Move($tmp,$target)
} finally {
    if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp }
}
Write-Output 'Vida Urbana instalada. Arranca Paper en tu PowerShell. No se han tocado el mundo, el catalogo ni el pack de recursos.'

