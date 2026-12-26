# Guard de publicación de build
Módulo genérico de biblioteca estándar Python 3.9+. No modifica juego, servidor ni pack activos. Se integra en el builder que ya prepara y verifica un ZIP en staging. No ejecuta por sí mismo el auditor de atlas: exige su resultado PASS y el hash de la misma copia que va a entregar. Todos los checks previos del builder deben conservarse y ejecutarse antes de llamar a este guard.

## Integración
En el mismo directorio que el builder, importar `publish_validated`. Usar su `TemporaryDirectory(dir=outdir)` ya existente como staging privado. Construir el último ZIP en `tmp / out.name`, no en `out`. Pasar ese path al checker; las comprobaciones y hashes de la última etapa también deben consultar ese path. Escribir la QA en `tmp / qa.name`. Por último, dentro del contexto temporal:

```python
publish_validated(tmp / out.name, tmp / qa.name, out, qa,
                  atlas_key="atlas_v32")
```

Después de salir del contexto temporal, conservar la salida PASS habitual. La QA debe contener status PASS/PASS_OFFLINE, pack_sha256 y el objeto de auditoría con error_count entero 0 y pack_sha256 coincidente. Si pack_sha1 está presente, también coincide. Valida ZIP no vacío, sin nombres duplicados ni CRC defectuoso. Cualquier excepción impide anuncio PASS.
El archivo QA se publica último como marcador de commit. Consumidores deben exigir **ambos archivos** con hash verificado antes de consumir el pack.

También se puede usar como CLI (rutas de ensayo; los nombres definitivos no deben existir):
```
python -B delivery_guard.py --staged-pack <staging/file.zip> --staged-qa <staging/file.json> --output-pack <out/file.zip> --output-qa <out/file.json>
python -B -m unittest -v test_delivery_guard
```

El directorio staging debe ser un subdirectorio del directorio de salida, privado, con ambos archivos locales regulares, cerrados y sin cambios posteriores. El guard sincroniza los datos y crea enlaces físicos (hardlinks) no-clobber a los nombres definitivos, con el QA último. Si el primer enlace falla no se entrega nada; si falla el segundo se retira exclusivamente el enlace al pack que acaba de crear, comprobando identidad. Los nombres preexistentes y symlinks se rechazan, incluidas colisiones entre comprobación y enlace. No hay fallback a copy/replace. Requiere filesystem con hardlinks; Linux probado, Windows NTFS previsto por API os.link pero no probado en este laboratorio. FAT/exFAT o carpetas virtualizadas pueden rechazar: elegir un filesystem adecuado. El guard no borra el staging; su contexto temporal lo limpia.

## Límites
Cada enlace es atómico; no existe transacción de dos nombres a nivel sistema. Si el proceso sufre kill/crash después de publicar ZIP y antes de QA, queda un ZIP **ya validado** sin marcador: no consumirlo. No garantiza rollback ante fallo de almacenamiento, permiso revocado o autoridades concurrentes modificando los archivos durante rollback. Usar outdir controlado y sin escritores simultáneos ajenos. No se afirma durabilidad de directorio ante caída eléctrica. No es un comprobador semántico de datos no confiables ni reemplaza la auditoría de atlas y los checks de builder.
