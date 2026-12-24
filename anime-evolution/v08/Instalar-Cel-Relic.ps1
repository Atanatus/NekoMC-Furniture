param([ValidateSet('Equilibrado','Calidad')][string]$Perfil='Equilibrado',[switch]$Comprobar)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$py=Join-Path $env:USERPROFILE 'AppData\Local\Programs\Python\Python312\python.exe'
if(!(Test-Path -LiteralPath $py)){throw 'Python 3.12 local no encontrado'}
$profile=if($Perfil -eq 'Calidad'){'quality'}else{'balanced'}
& $py (Join-Path $root 'build_v08.py') --profile $profile
if($LASTEXITCODE -ne 0){throw 'No se ha podido validar CEL RELIC; el servidor sigue intacto.'}
$launch=Join-Path $env:USERPROFILE ("Downloads\NekoMC-Anime-Work\Iniciar-NekoMC-Relic-v08-"+$profile+".ps1")
$tokens=$null;$errs=$null
[Management.Automation.Language.Parser]::ParseFile($launch,[ref]$tokens,[ref]$errs)|Out-Null
if($errs.Count){throw ($errs|Out-String)}
& $launch -Comprobar
Write-Host ('Pack validado. Para iniciar manualmente: & '+$launch)
