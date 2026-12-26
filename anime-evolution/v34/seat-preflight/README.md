# NekoMC v34 · preflight offline de asientos Sponge v2

Herramienta genérica **de solo lectura** para detectar contradicciones entre un manifiesto de StadiumCore (TSV H/R/G producido por Convertir-Asientos v31) y una **captura final** de bloques en uno o varios archivos Sponge `.schem` versión 2. El caso motivador es el recálculo de la forma de una escalera por vecinos: una fila diseñada con `shape=straight` puede terminar como `outer_left` o `outer_right`. No elimina asientos, no modifica el TSV, no importa el esquema, no abre Paper ni toca un mundo.

## Uso local

Python 3.10+; solo biblioteca estándar. Los dos archivos `Verificar-Asientos-Sponge.py` y `sponge_v2.py` deben estar juntos.

```powershell
python -B .\Verificar-Asientos-Sponge.py --plan .\asientos.tsv --schematic .\captura.schem --origin -100 62 20
```

Las coordenadas de este ejemplo son sintéticas. `--origin X Y Z` es la **esquina mínima absoluta de la captura** (el bloque local `[0,0,0]`). No es el lugar donde estaba el jugador, ni el origen del clipboard, ni el NBT `Offset`. El programa jamás deduce, suma ni sustituye el origen a partir de `Offset` o `Metadata`. Si el origen del usuario es equivocado se puede obtener un diagnóstico equivocado; comprueba el origen de la captura con el flujo de exportación de WorldEdit.

Para una gran construcción, permite múltiples capturas finales disjuntas, emparejadas por orden de aparición:

```powershell
python -B .\Verificar-Asientos-Sponge.py --plan .\asientos.tsv `
  --schematic .\captura-A.schem --origin -100 62 20 `
  --schematic .\captura-B.schem --origin -60 62 20
```

Las capturas deben ser de **la misma revisión y mundo**, sin cubos delimitadores solapados; deben cubrir cada asiento y gate del plan. No se combinan fases parciales de construcción ni se simula `//paste -a`: esas operaciones son ambiguas sin un estado base. Para un estadio ya construido, exportar capturas *finales* de volúmenes disjuntos. El programa solo conoce los títulos, coordenadas y bloques proporcionados, no la identidad del mundo real ni su hora de exportación. Obtén las capturas con tu flujo de WorldEdit conocido, sin iniciar servidor ni pegar nada para realizar este preflight.

### Salida y códigos

- **0 `PASS_OFFLINE_EXACT_STATES`**: cada asiento coincide con el portador y las cuatro propiedades explícitas, todas las coordenadas del plan cubiertas, estructura H/R/G coherente; si se pidieron pruebas opcionales, también cumplen. No significa que una persona pueda sentarse, ni que todas las localidades estén accesibles.
- **1 `MISMATCH`**: uno o más asientos/gates no coinciden o no están cubiertos; salida agregada con contadores por causa. `seat_mismatches` cuenta posiciones únicas; `seat_reasons` puede contar varias causas de una misma posición. Los errores de un asiento no modifican el plan.
- **2 `REJECTED`**: formato inválido, límites superados, coordenadas/duplicados inválidos, esquema no soportado o lectura fallida. No se verifica parcialmente un plan malformado.

Salida JSON **redactada por defecto**, sin mundo, sectores, archivos, orígenes, coordenadas, estados particulares. `--redacted` es explícito y equivalente a no pasar `--details`. `--details --max-examples 25` (máximo 1.000, 0 deshabilita ejemplos) muestra ejemplos locales con coordenadas, sector, estado esperado/real y causas; **no compartir ni publicar** esa salida si contiene coordenadas privadas. El resumen agregado no expone dichas posiciones. Errores de argumentos del propio `argparse` se muestran por stderr, antes de procesar inputs.

### Pruebas opcionales de espacio

- `--check-seat-clearance`: exige dos celdas superiores AIR explícito (`air`, `cave_air`, `void_air`). Un sólido revisado se marca como `clearance_solid`; luz, bloques no completos, puertas, escaleras, custom o desconocidos como `clearance_unknown`; fuera de todas las capturas como `clearance_outside`. **No prueba el AABB real de sentado** ni el pequeño solape horizontal a nivel de los vecinos que comprueba StadiumPlugin. Incluso sin esta opción, y=318/319 produce `world_height_headroom` por no cumplir `q.y()+2 < 320` en el rango estándar de StadiumCore.
- `--check-gates`: interpreta puntualmente G como coordenadas de pies y exige dos celdas AIR y apoyo inferior de cubo completo, estacionario y en whitelist de v30. Un estado desconocido/dinámico no se interpreta ni como libre ni como colisión segura; se informa `clearance_unknown`/`support_unknown`. No certifica una puerta dinámica, anchura, acceso, ruta, señales, evacuación ni accesibilidad reglamentaria. Por defecto G solo valida identidad, pertenencia a sector, solapamiento y cobertura de coordenadas, porque el plugin lo usa como marcador de sector y no exige físicamente esa celda libre.

## Contrato de estados y datos

- Manifiesto UTF-8 sin BOM, orden H único primero, filas R y gates G. Se preserva el contrato de StadiumCore v31: cardinal perpendicular al facing, count 1–256, máximo 6.000 filas/120.000 asientos/512 G, identificadores válidos, gates exactos por todos los sectores, coordenadas no duplicadas o cruzadas, límites de mundo ±29.999.984 horizontal y Y−64..319. Comentarios de línea `#` y líneas vacías/ASCII se admiten; lectura de otros whitespace se mantiene conservadora. Todo el TSV se valida antes de verificar bloques.
- Portadores: `minecraft:red_nether_brick_stairs`, `minecraft:prismarine_brick_stairs`, `minecraft:polished_blackstone_brick_stairs`. Exactamente mismas cuatro propiedades del asiento esperado: `facing={north/south/east/west declarado}`, `half=bottom`, `shape=straight`, `waterlogged=false`. Orden indiferente; valores exactos. El portador diferente, incluso otra escalera autorizada, es `carrier`. Las propiedades omitidas se tratan como desconocidas y fallan (no hay evidencia local de defaults del exportador/runtime que permita aceptarlas); extras son `unexpected_property`, duplicadas o sintaxis malformada en cualquier paleta rechaza el input. Los recálculos inner/outer nunca se equiparan a straight.
- Sponge v2 NBT, `Version=2` y `DataVersion>0`; gzip simple o NBT sin comprimir; validación de tamaños, varints canónicos, índices, claves NBT duplicadas y paleta. Indexación `x + z*Width + y*Width*Length`. Se rechazan entidades o block entities no vacíos (no se infiere su ocupación), formatos v1/v3, estados corruptos/gzip concatenado y tiles solapados. No se usa un lector de chunks ni se interpreta un formato Anvil. Límite por archivo: 512 por eje, 2.000.000 celdas, 8 MB input, 32 MB NBT descomprimido, 65.536 PaletteMax, 200.000 tags, profundidad 24. Máximo 64 capturas, 16.000.000 celdas y 32 MB input acumulado; TSV 3 MB. Archivos regulares no simbólicos. El lector conserva la estrategia conservadora de v30 y puede rechazar determinadas variantes NBT legítimas no modeladas.
- Las coordenadas de asiento son del **bloque carrier**, no del jugador sentado. No crea entidades/ItemDisplays, no calcula aforo, visibilidad, interacción, colisión de las formas reales, luz, flujos ni ocupación. No detecta cambios desde la exportación, actualizaciones de bloques posteriores al pegado/vecinos, plugins, packs, entidades vivas o comportamiento del cliente. El control decisivo sigue siendo la revisión local de StadiumCore sobre bloques reales del mundo, con la correspondiente comprobación runtime por el coordinador. No certifica normativas ni capacidad real. Si la captura final contiene vecinos recalculados, sí detecta su estado registrado; si no, no pretende predecirlo.

## Pruebas reproducibles

```powershell
python -B .\test_preflight.py
python -B .\test_integration_converter.py --converter .\ruta\Convertir-Asientos.py
```

Pruebas sintéticas con archivos temporales, sin acceso a datos del usuario y verificando hash de inputs antes/después. La integración usa el conversor v31 real para generar un H/R/G y luego ejecuta el entrypoint v34. `QA-Redacted.json` contiene resultados sin coordenadas.

### Procedencia

Lector derivado de `v30/circulacion/Exportar-Circulacion-Sponge.py` (SHA256 `7c262230b742b503d3c846a24304565e8ba557d728397aa1ffa3902bd1fee3df`); contrato de `v31/estadio/Convertir-Asientos.py` (SHA256 `f49f39017b7f4237934ca1cabe0c7d9489e19f41df346df686e9484436d98509`) y `StadiumCore.java` (SHA256 `7fddbb105f989cd6b0174dc4be7ccda17c2ac8b76693424b58b38f816c7d2776`). Referencias para formato y semántica del exportador: [Sponge Schematic Specification v2](https://github.com/SpongePowered/Schematic-Specification/blob/master/versions/schematic-2.md) y [WorldEdit 7.4 SpongeSchematicV2Writer](https://github.com/EngineHub/WorldEdit/blob/version/7.4.x/worldedit-core/src/main/java/com/sk89q/worldedit/extent/clipboard/io/sponge/SpongeSchematicV2Writer.java). Se exige origen absoluto explícito por diseño.
