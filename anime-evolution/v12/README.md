# NekoMC v12 Â· CityWorks + Vida Urbana 2.0

ActualizaciÃ³n sistÃ©mica del laboratorio Paper 26.4, Java 25. El arte sigue siendo CEL ARMORY v10. Se mantiene Ctrl izquierdo + W, el catÃ¡logo v11.1, todos los modelos y los bloques vanilla.

## ConstrucciÃ³n
1. Descargue el JAR original v11.1 de la release anterior.
2. Ejecute `python Construir-CityWorks.py --base RUTA_JAR_V11_1 --paper RUTA_PAPER_LOCAL --jdk RUTA_JDK25 --output NekoMCCatalog-v12.jar --qa QA-local.json`.
3. Construya Vida Urbana por separado con `vida/Construir-Vida.ps1`. No requiere instalaciÃ³n del cliente.
4. Respaldar el mundo; con Paper detenido por su operador, sustituir Ãºnicamente los JARs del laboratorio. No usar mapas ajenos.

## Planes locales
El administrador (OP) puede escribir archivos TSV UTF-8 en `plugins/NekoMCCatalog/cityworks`. LÃ­neas:
- `H<TAB>mundo<TAB>minX<TAB>minY<TAB>minZ<TAB>maxX<TAB>maxY<TAB>maxZ`
- `B<TAB>x<TAB>y<TAB>z<TAB>bloque_esperado<TAB>bloque_nuevo`
- `F<TAB>id_catalogo<TAB>x<TAB>y<TAB>z<TAB>rotacion_0_3`

`/menu obra revisar [nombre|todo]` prepara sin editar bloques; `/menu obra aplicar [nombre|todo]` aplica por grupos, con 72 bloques y tres objetos mÃ¡ximo por tick, sÃ³lo en chunks generados; libera sus tickets temporales. La colocaciÃ³n usa el motor existente, no modelos falsos: metadata, orientaciÃ³n, luz y colisiÃ³n nativas. Si hay modificaciÃ³n manual incompatible, el plano se omite o detiene; los cambios aplicados se pueden revisar y repetir de forma idempotente. No admite dispositivos de seguridad, vehÃ­culos, bÃ³vedas con coste, ni otras piezas especiales por lote. Los planos y rutas de un mundo son datos privados locales, no se distribuyen.

## QA
CompilaciÃ³n Java25 con el Paper real, parser y registro nativo: PASS. Se verificaron diez planos privados de una ciudad normal (2.968 ediciones de bloques, 234 objetos del catÃ¡logo, 32 estados nativos), acceso a plantas, anchos de circulaciÃ³n, soporte y huella de cada objeto. Se verificaron 20 rutas de NPC tras resolver tres obstrucciones; mÃ¡ximo 10 NPCs simultÃ¡neos. Prueba real de ejecuciÃ³n y revisiÃ³n visual aÃºn pendiente de inicio manual del operador. No se arrancÃ³ Paper para los tests, no se modificÃ³ ningÃºn mundo y no se cambiÃ³ el pack grÃ¡fico.
