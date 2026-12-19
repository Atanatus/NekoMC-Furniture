[CmdletBinding()]
param([string]$Servidor=(Join-Path $env:USERPROFILE 'Downloads\NekoMC-Paper'),[switch]$Comprobar)
$ErrorActionPreference='Stop'
$root=(Resolve-Path -LiteralPath $Servidor).ProviderPath
$src=Join-Path $PSScriptRoot 'NekoMCNoria.jar'
$dst=Join-Path $root 'plugins\NekoMCNoria.jar'
$paper=Join-Path $root 'paper.jar'
$expected='E80301C498CCA6B84441B01F84E27AC3B817FC3ED7A0DE3A33F4CCB65400CF10'
$paperHash='E5FC7968D3F398C7D1A14DE363A4D10863156746DDF117740EE20B6587E5D480'
function Digest([string]$f){(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash}
if(!(Test-Path -LiteralPath $src -PathType Leaf) -or (Digest $src) -ne $expected){throw 'JAR incompleto o distinto. Nada modificado.'}
if(!(Test-Path -LiteralPath $paper -PathType Leaf) -or (Digest $paper) -ne $paperHash -or !(Test-Path -LiteralPath (Join-Path $root 'plugins') -PathType Container)){throw 'Hace falta la version Paper 26.4-66 de NekoMC Base 01. Nada modificado.'}
if(Test-Path -LiteralPath $dst){
    if((Digest $dst) -ne $expected){throw 'Ya hay otro JAR de Noria. No se sobrescribe.'}
    'Noria Sunset 1.0.0 ya instalada.';return
}
if($Comprobar){'Paper y JAR verificados. Nada modificado.';return}
$java=@(Get-CimInstance Win32_Process -Filter "Name='java.exe' OR Name='javaw.exe'")
$busy=@($java | Where-Object { $_.CommandLine -match '(?i)-jar\s+(?:"[^"]*paper\.jar"|[^\s"]*paper\.jar)(?=\s|$)' })
$port=25565
$props=Join-Path $root 'server.properties'
if(Test-Path -LiteralPath $props -PathType Leaf){
    $hit=Select-String -LiteralPath $props -Pattern '^\s*server-port\s*=\s*(\d+)\s*$' | Select-Object -Last 1
    if($hit){$port=[int]$hit.Matches[0].Groups[1].Value}
}
$listen=@(netstat -ano -p tcp | Select-String ("\s[^\s]+:{0}\s+\S+\s+(LISTENING|ESCUCHANDO)\s+" -f $port))
if($busy.Count -or $listen.Count){throw 'Paper sigue abierto. Escribe stop en su consola y repite. Nada modificado.'}
$tmp=$dst+'.'+[guid]::NewGuid().ToString('N')+'.tmp'
try {
    [IO.File]::Copy($src,$tmp)
    if((Digest $tmp) -ne $expected){throw 'La copia no coincide.'}
    [IO.File]::Move($tmp,$dst)
    if((Digest $dst) -ne $expected){throw 'No se pudo verificar el JAR instalado.'}
} finally {if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp}}
'Noria Sunset 1.0.0 instalada. Arranca Paper desde tu consola. No se ha tocado el mundo.'
