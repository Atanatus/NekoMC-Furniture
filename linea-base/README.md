# NekoMC Base 01 — 19/12/2026

Punto de referencia del estado observado en el servidor: arranque completo en **10,579 s**, cinco plugins habilitados, **314 modelos anunciados por el catálogo** y **111 rutas peatonales cargadas**. No son recuentos de NPC activos ni mediciones de TPS. El contenido publicado se ancla al commit `360ac0debceeb33aad83a7df4c95753b6e797ba9`; el tag `nekomc-base-01` incluye esta documentación.

## Qué se conserva

- IDs de catálogo y modelos, comandos, colisiones y mecánicas; mundos y construcciones intactos.
- Java Microsoft OpenJDK 25.0.5.103, Paper 26.4-66, distancias observadas de vista 6 y simulación 4. No se retocan los límites sin una medida comparable.
- Un solo pack acumulativo y obligatorio. No hay que encadenar instaladores antiguos para recuperar sus texturas.
- Carriles tiene publicación propia, pero su JAR no aparece entre los cinco plugins cargados en este arranque. No se cuenta como activo ni se instala automáticamente. La noria y el tráfico autónomo no forman parte de esta base.

## Verificar sin arrancar

Descarga `Verificar-Base.ps1` y `manifiesto.json` juntos. En PowerShell:

```powershell
powershell.exe -NoProfile -File .\Verificar-Base.ps1
```

Por defecto revisa el Paper de Descargas. Se puede pasar `-Servidor` y `-Pack` para otra carpeta y ZIP. Solo lee archivos; compara las huellas SHA-256, la configuración pública relevante y los JAR extra. Comprueba también SHA-1, estructura ZIP y duplicados del pack. Un SHA distinto indica deriva, no necesariamente un fallo. El pack es un archivo aparte; si no está disponible, la comprobación queda incompleta.

## Recuperar la instalación

La copia de binarios guarda Paper, los cinco JAR y el pack original; **no** es una copia de partidas. Antes de restaurar, guarda por separado mundo, datos de plugins y configuración y detén Paper desde tu consola. No sustituyas esos datos por versiones antiguas salvo que lo hayas decidido expresamente. Verifica los binarios y usa la URL exacta del manifiesto con su SHA-1; no uses un instalador viejo encima de una combinación nueva. Los jugadores reciben el pack al conectar. Consulta el [checklist](PRUEBAS.md) antes de promover otro estado a línea base.
