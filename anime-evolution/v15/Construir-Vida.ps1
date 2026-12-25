param([Parameter(Mandatory=$true)][string]$PaperRoot,[string]$JavaBin='C:\Program Files\Microsoft\jdk-25.0.5.103-hotspot\bin',[string]$PythonExe='python')
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSCommandPath
$PaperRoot=(Resolve-Path -LiteralPath $PaperRoot).Path
if(-not (Test-Path -LiteralPath (Join-Path $PaperRoot 'versions\26.4\paper-26.4.jar'))){throw 'Paper 26.4 no encontrado'}
$cp= ((Get-ChildItem -LiteralPath (Join-Path $PaperRoot 'libraries') -Filter '*.jar' -Recurse | ForEach-Object FullName) + @((Join-Path $PaperRoot 'versions\26.4\paper-26.4.jar'))) -join ';'
$out=Join-Path $root ('build-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $out | Out-Null
& (Join-Path $JavaBin 'javac.exe') -encoding UTF-8 -cp $cp -d $out (Join-Path $root 'RoutePlan.java') (Join-Path $root 'Vida.java') (Join-Path $root 'ProbeRoutes.java') (Join-Path $root 'ReactionPlan.java') (Join-Path $root 'ProbeReactions.java') (Join-Path $root 'SpawnPlan.java') (Join-Path $root 'ProbeSpawn.java')
if($LASTEXITCODE -ne 0){throw 'Compilacion fallida'}
& (Join-Path $JavaBin 'java.exe') -cp "$out;$cp" nekomc.vida.ProbeRoutes
if($LASTEXITCODE -ne 0){throw 'Pruebas fallidas'}
& (Join-Path $JavaBin 'java.exe') -cp "$out;$cp" nekomc.vida.ProbeReactions
if($LASTEXITCODE -ne 0){throw 'Pruebas de reacciones fallidas'}
& (Join-Path $JavaBin 'java.exe') -cp "$out;$cp" nekomc.vida.ProbeSpawn
if($LASTEXITCODE -ne 0){throw 'Pruebas de aparicion fallidas'}
$jar=Join-Path $root 'NekoMCVida-2.2.0.jar'
@'
from pathlib import Path
import zipfile,sys,hashlib
root,out,dest=map(Path,sys.argv[1:4])
files={p.relative_to(out).as_posix():p for p in out.rglob('*.class') if not p.name.startswith('Probe')}
files.update({n:root/n for n in ('plugin.yml','routes.csv')})
assert set(files)=={n for n in files if n.startswith('nekomc/vida/') or n in ('plugin.yml','routes.csv')}
assert 'nekomc/vida/Vida.class' in files
assert 'nekomc/vida/RoutePlan.class' in files
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name,p in sorted(files.items()):
  info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16
  z.writestr(info,p.read_bytes())
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 assert all('privado' not in n for n in z.namelist())
 print('ENTRIES',len(z.namelist()),'SHA256',hashlib.sha256(dest.read_bytes()).hexdigest())
'@ | & $PythonExe - $root $out $jar
if($LASTEXITCODE -ne 0){throw 'Empaquetado fallido'}
