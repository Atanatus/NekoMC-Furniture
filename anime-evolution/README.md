# NekoMC Anime | fuente pública acumulativa · CEL TURBO v11.1 (arte v10)

**Proyecto de arte independiente, no oficial de Mojang ni Microsoft.** Este kit contiene únicamente la base personalizada de NekoMC, código generador, ilustraciones originales y fuentes históricas auditadas. No distribuye el cliente de Minecraft, el servidor Paper, mapas, datos de jugadores ni el ZIP generado a partir de los recursos del cliente. El juego debe estar instalado legalmente. [EULA](https://www.minecraft.net/en-us/eula) · [Directrices de uso](https://www.minecraft.net/en-us/usage-guidelines).

## Construcción completa

1. Instalar Java Edition 26.4 por el lanzador autorizado y Python 3.12.
2. En la carpeta descomprimida, instalar dependencias de Python (`python -m pip install -r requirements.txt`).
3. Ejecutar `python Construir-Anime.py --minecraft-jar "RUTA/A/26.4.jar" --profile balanced` (o `quality`). En Windows, sin `--minecraft-jar` se busca el cliente estándar local. Se crea un ZIP de recursos y QA bajo `output/`. Usa una carpeta de salida nueva para cada compilación. No se toca el juego ni los mundos.
4. Para cliente Java, activar únicamente el ZIP generado como pack de recursos. En NekoMC para servidor, configurar su SHA-1 y alojamiento según el servidor propio; los objetos personalizados requieren el plugin compatible de `foundation/`. El plugin es original del laboratorio y no contiene Paper. No mezclar con una ciudad existente sin copia y migración verificada.

## Versiones
- v02: fuentes de arte Costa y Anime Total + generador de criaturas (se ejecutan localmente).
- v03 CINE, v04 INK MASTER, v05 CEL CLEAN, v06 CEL WORLD y v07 CEL CINEMA: kits originales históricos en `history/`; v07 es base acumulativa que incluye las mejoras visuales de v05.
- v08 CEL RELIC: 36 iconos originales y corrección de atlas mipmap; fuente y checklist en `v08/`. Se construye de forma autónoma a partir de los recursos locales.

La versión de producción más avanzada siempre será la publicada en la rama `anime-art-evolution`. Los ZIP generados a partir de los recursos del cliente no se distribuyen; el generador recrea los materiales en el PC del jugador. La compilación puede tener SHA distinto por marcas de tiempo ZIP o versiones de librerías. No se promete equivalencia visual ni rendimiento en vivo sin probarlo.

## Roadmap
- Dirección visual: anime japonés contemporáneo, acabado cel y modelos 3D limpios, menos aspecto píxel dentro de límites técnicos. Inspiración por la coherencia visual de mundos estilizados como la temporada Simpsons de Fortnite, sin copiar sus recursos. GTA y Cyberpunk solo como referentes de sistemas urbanos, jamás como dirección gráfica ni nombres.
- UI futurista japonesa con navegación fija y contenido organizado; no sobrecargar información.
- Herramientas, objetos y armas ficticias de videojuego: diseño original, presentación y legibilidad; no sistemas reales de armas.
- Coches y turbo, vehículos voladores/acuáticos, colisiones y tamaños correctos, optimización, NPC, fauna y naturaleza.
- Sistemas de seguridad de fábricas y edificios del juego; simulaciones de casino de rol con fichas virtuales, sin dinero real ni premios canjeables.
- Revisiones recurrentes: comparar, registrar decisiones y descartes, probar y publicar cada mejora gráfica o sistémica útil. No introducir cambios de mundo, no eliminar bloques oficiales ni exigir instalación adicional a jugadores del servidor. Consultar `v11-1/CHECKLIST-ARTE-ANIME.md`.

## Verificación de reconstrucción
En Windows con Java 26.4 y Python 3.12, la construcción completa reprodujo los 12.198 archivos internos del pack v08 instalado, idénticos byte a byte; únicamente cambia el contenedor ZIP (marcas de tiempo). La prueba de juego de v08 sigue pendiente.

- v09 CEL INTERFACE: 90 iconos originales 64×64 para 45 rutas, sin alterar los modelos ni el plugin. Vista esquemática: v09/Vista-Menu-v09.png. Validación en juego pendiente.

Reconstrucción v09 verificada: 12.198 entradas idénticas a la versión incremental; 90 iconos y 45 rutas. Ver BUILD-QA.json.

- v10 CEL ARMORY: 24 iconos originales y 28 capas de equipamiento, alfa UV exacta, trims y tintes intactos.

Reconstrucción v10 verificada: 12.226 entradas idénticas a la versión incremental; 24 iconos y 28 capas. Ver BUILD-QA.json.

## v11: sistema turbo
El pack gráfico permanece en CEL ARMORY v10 (12.226 recursos). El plugin original NekoMCCatalog se actualiza con el módulo v11, sin modificar modelos ni catalog.tsv. Vea v11/README.md para compilación y prueba manual. Se mantiene la instalación adicional del cliente en cero.

## Corrección v11.1
Ctrl izquierdo + W (acción de esprintar). F y E conservan sus acciones nativas. Compilación y controles en v11-1/README.md.


## CEL MINERAL v27
24 original mineral/resource icons and generic selective-removal source; [guide](v27/README.md), [QA](v27/BUILD-QA.json), [art](v27/Vista-Cel-Mineral-v27.png). See latest release for full reproducible source.


## CEL ARCHITECTURE v28
24 original wood, brick, tile and stone surfaces; [guide](v28/README.md), [art](v28/Vista-Cel-Architecture-v28.png), [QA](v28/BUILD-QA.json), [Verificar Obra](v28/verificar-obra/README.md). Full v27 fresh build confirmed. See latest release for full reproducible source.

## CEL HARVEST v29
22 original agricultural item and crop-stage textures; [guide](v29/README.md), [art](v29/Vista-Cel-Harvest-v29.png), [QA](v29/BUILD-QA.json), [Verificar Circulacion](v29/circulacion/README.md). Full v28 fresh build confirmed. See latest release for reproducible source.

## CEL ARCHIVE v30
17 original stationery, books, binding and gallery item icons; [guide](v30/README.md), [art](v30/Vista-Cel-Archive-v30.png), [QA](v30/BUILD-QA.json), [Sponge circulation adapter](v30/circulacion/README.md). Full v29 fresh build confirmed. See latest release for reproducible source.


## CEL STADIUM v31
14 original sport furniture IDs, nine modular row models and one football; 26 particle aliases fixed, ball atlas paths corrected. [Guide](v31/README.md), [QA](v31/BUILD-QA.json), [Stadium source](v31/estadio/README.md), [Original furniture](v31/mobiliario/README.md). Full fresh v31 build confirmed, 12,574 entries. See latest release for full reproducible original source.


## CEL BLOOM v32
14 original flower cutouts, universal zero-error atlas verifier, wardrobe v02. [Guide](v32/README.md), [Original art](v32/Vista-Cel-Bloom-v32.png), [QA](v32/BUILD-QA.json), [Atlas](v32/atlas/README.md), [Wardrobe](v32/vestuario/README.md). Full fresh v32 build confirmed, 12,574 entries. See latest release for full reproducible original source.

## CEL PIGMENT v33
16 original atelier dyes, exact 12,574-entry full rebuild and zero atlas errors; protected output delivery guard with 16 tests. [Guide](v33/README.md), [Original art](v33/Vista-Cel-Pigment-v33.png), [QA](v33/BUILD-QA.json), [Delivery guard](v33/delivery/README.md). See the latest release for reproducible source.

## CEL LUMEN v34
8 original torch/lantern textures, two native animated atlases kept, exact 12,574-entry full rebuild and zero atlas errors; read-only seat preflight with 22 synthetic CLI tests and v31 converter integration. [Guide](v34/README.md), [Original art](v34/Vista-Lumen-v34.png), [QA](v34/BUILD-QA.json), [Seat preflight](v34/seat-preflight/README.md). See the latest release for reproducible source.

## CEL EVERYDAY v35
13 original everyday and fictional crafting icons, exact 12,574-entry full rebuild and zero atlas or effective custom dependencies, expanded read-only coverage and alpha audit. [Guide](v35/README.md), [Original art](v35/Vista-Cel-Everyday-v35.png), [QA](v35/BUILD-QA.json), [Audit](v35/audit/README.md), [Dependency guard](v35/dependencies/README.md). See the latest release for reproducible source.

## CEL CANOPY v36
14 original opaque RGB foliage mosaics, seven neutral tinted and seven intrinsic colors; exact local alpha, dark_cutout metadata intact, 12,574-entry full rebuild and zero effective custom dependencies/atlas errors. [Guide](v36/README.md), [Original art](v36/Vista-Cel-Canopy-v36.png), [QA](v36/BUILD-QA.json), [Audit](v36/audit/README.md), [Dependency guard](v36/dependencies/README.md). No native alpha is distributed. See latest release for reproducible source.
