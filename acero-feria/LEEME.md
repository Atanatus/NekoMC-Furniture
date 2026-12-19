# NekoMC · Acero de Feria

Cuatro piezas para construir la base de la noria. Acero satinado, chapa remachada y bandas en esmalte rojo de caseta. Este update **no incluye la noria**. No requiere plugin ni mallas de entidades. Todos los jugadores con el pack del servidor ven el mismo material.

Con Paper apagado, extrae el ZIP en Descargas y ejecuta `Instalar-Acero-Feria.ps1`. Arranca desde tu PowerShell habitual. El pack acumulativo conserva Mármol Eclipse y Kairo RS. El instalador solo modifica el enlace y la huella del pack en `server.properties`, con copia de seguridad.

| Pieza | Comando en Minecraft |
|---|---|
| Bloque sólido | `/give @s minecraft:resin_bricks 64` |
| Escalera | `/give @s minecraft:resin_brick_stairs 64` |
| Losa | `/give @s minecraft:resin_brick_slab 64` |
| Valla | `/give @s minecraft:crimson_fence 64` |

Para la plataforma, selecciona una capa con WorldEdit y ejecuta `//set minecraft:resin_bricks`. Si quieres media altura, usa `//set minecraft:resin_brick_slab[type=bottom,waterlogged=false]`. Las escaleras conservan orientación y esquinas. Coloca la valla a mano para que se conecte con las contiguas como una valla vanilla; en tramos rectos puedes fijar las conexiones mediante los estados de bloque de WorldEdit. `//undo` deshace la prueba de WorldEdit.

Visuales del pack reservados para cuatro bloques vanilla que no aparecieron colocados en los chunks guardados analizados. Los cuatro mantienen su forma y sus propiedades de Minecraft. El acero no cambia su comportamiento físico ni altera el mundo durante la instalación.
