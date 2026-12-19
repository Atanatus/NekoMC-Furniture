[CmdletBinding()]
param(
    [string]$Servidor = (Join-Path ([Environment]::GetFolderPath('UserProfile')) 'Downloads\NekoMC-Paper'),
    [string]$Pack
)
$ErrorActionPreference = 'Stop'
$m = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'manifiesto.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$errors = [Collections.Generic.List[string]]::new()
function Check([bool]$ok, [string]$label) {
    if ($ok) { Write-Host "OK $label" }
    else { $errors.Add($label); Write-Host "DIFERENCIA $label" }
}
function HashIs([string]$file,[string]$expected,[string]$algorithm='SHA256') {
    (Test-Path -LiteralPath $file -PathType Leaf) -and
        (Get-FileHash -LiteralPath $file -Algorithm $algorithm).Hash -ieq $expected
}
foreach ($j in $m.jars) {
    Check (HashIs (Join-Path $Servidor $j.archivo) $j.sha256) $j.archivo
}
$pluginDir = Join-Path $Servidor 'plugins'
if (Test-Path -LiteralPath $pluginDir -PathType Container) {
    $expected = @($m.jars | Where-Object archivo -like 'plugins/*' | ForEach-Object { Split-Path -Leaf $_.archivo })
    Get-ChildItem -LiteralPath $pluginDir -File -Filter '*.jar' | Where-Object Name -notin $expected |
        ForEach-Object { Check $false ('JAR extra: ' + $_.Name) }
}
$settings = @{}
$prop = Join-Path $Servidor 'server.properties'
if (Test-Path -LiteralPath $prop -PathType Leaf) {
    foreach ($line in (Get-Content -LiteralPath $prop -Encoding UTF8)) {
        if ($line -match '^\s*([a-z0-9-]+)\s*=\s*(.*)$') { $settings[$Matches[1]] = $Matches[2].Trim() }
    }
}
foreach ($entry in $m.config.psobject.Properties) {
    Check ($settings[$entry.Name] -ceq $entry.Value) ('server.properties: '+$entry.Name)
}
Check ($settings['resource-pack-sha1'] -ieq $m.pack.sha1) 'server.properties: resource-pack-sha1'
$url = ([string]$settings['resource-pack']).Replace('\:',':')
$legacy = $m.pack.ruta.Replace('/'+$m.commit_contenido+'/', '/main/')
Check ($url -ceq $m.pack.ruta -or $url -ceq $legacy) 'server.properties: resource-pack'
if (-not $Pack) {
    $Pack = Join-Path $PSScriptRoot $m.pack.archivo
    if (-not (Test-Path -LiteralPath $Pack -PathType Leaf)) {
        $Pack = Join-Path ([Environment]::GetFolderPath('UserProfile')) ('Downloads\NekoMC-Seto-Podado-Update\' + $m.pack.archivo)
    }
}
$packOk = HashIs $Pack $m.pack.sha256
Check $packOk 'pack SHA-256'
if ($packOk) {
    Check (HashIs $Pack $m.pack.sha1 'SHA1') 'pack SHA-1'
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $z = [IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $Pack).ProviderPath)
    try {
        $names = [Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
        $unique = $true
        foreach ($e in $z.Entries) { if (-not $names.Add($e.FullName)) { $unique = $false } }
        Check ($unique -and $z.Entries.Count -eq $m.pack.entradas -and $names.Contains('pack.mcmeta')) 'estructura ZIP del pack'
    } finally { $z.Dispose() }
}
if ($errors.Count -gt 0) { Write-Host ('NO COINCIDE: '+$errors.Count+' comprobaciones.'); exit 1 }
Write-Host 'BASE 01: COINCIDE. No se ha modificado ningun archivo.'
exit 0
