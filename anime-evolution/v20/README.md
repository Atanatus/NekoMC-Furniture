# PackDelivery v20 — entrega automática, verificación y recuperación

Mantiene CEL BREEZE v19 y los módulos de catálogo v17 / Vida Urbana v2.2. No cambia gráficos ni mundos. Minecraft Java descarga el pack del servidor mediante `resource-pack` y `resource-pack-sha1`; `require-resource-pack=true` exige su aceptación para conectar. No se instala ningún ZIP en el cliente a mano.

La herramienta Python 3.12 (solo biblioteca estándar) añade una preparación reversible para reemplazar un pack **ya alojado**. Comprueba SHA256 esperado, ZIP/CRC, límites y rutas de archivo, compatibilidad del formato 104.0 y hash del pack existente. Conserva URL, UUID, mensajes, puertos y el resto de propiedades; solo modifica SHA1 y `require-resource-pack`. No inicia ni detiene Paper ni el servidor HTTP. El lanzamiento del laboratorio sigue bajo control del usuario. La herramienta es optativa hasta la validación en Windows; no sustituir el lanzador anterior automáticamente.

## Uso por el administrador o por el lanzador

Cada ejemplo usa rutas de marcador que deben sustituirse por el servidor y archivos autorizados. No ejecutar en servidores activos; `--server-stopped` es una confirmación explícita de que Paper y el servicio local del pack están detenidos. El comando `stage` es seguro con un servidor activo: solo escribe en una carpeta nueva *fuera* del servidor y no modifica sus archivos. Conserva copias completas de ida y vuelta; la carpeta privada **contiene server.properties** y no debe publicarse ni compartirse.

```
python PackDelivery.py audit --server RUTA_SERVIDOR --pack-rel pack/nekomc-clean.zip
python PackDelivery.py stage --server RUTA_SERVIDOR --pack-rel pack/nekomc-clean.zip --candidate PACK_NUEVO.zip --stage CARPETA_NUEVA_PRIVADA --sha256 HASH_SHA256_VERIFICADO
python PackDelivery.py apply --server RUTA_SERVIDOR --stage CARPETA_NUEVA_PRIVADA --server-stopped
python PackDelivery.py audit --server RUTA_SERVIDOR
```

La aplicación exige que los hashes de los archivos del servidor sigan siendo los de la preparación, comprueba los puertos de Paper y del servicio HTTP de loopback, bloquea otras ejecuciones de PackDelivery y usa sustituciones atómicas por archivo. Si falla una sustitución se restaura la copia conocida, sin sobreescribir cambios ajenos. Es idempotente si ya está instalado. **No es una transacción atómica entre dos archivos**: tras una interrupción brusca, no inicies Paper hasta auditar y restaurar el estado. Ejecuta `rollback` con el servidor detenido solamente si el estado pertenece al plan. Si quedó `.nekomc-pack-delivery.lock`, inspecciona el proceso y los archivos antes de retirar ese indicador; no se elimina automáticamente. Ante cambios externos no reconocidos, la reversión se niega a escribir. Conserva el plan y las copias hasta confirmar funcionamiento real.

```
python PackDelivery.py rollback --server RUTA_SERVIDOR --stage CARPETA_NUEVA_PRIVADA --server-stopped
```

Cuando el administrador inicie su alojamiento HTTP, `probe-http` descarga los bytes del ZIP configurado (sin seguir redirecciones), compara longitud y SHA1 con el ZIP de disco y avisa si la URL es local. Un `HEAD` correcto no basta para saber si se sirve el archivo nuevo. El probe se debe ejecutar desde el lanzador **antes** del arranque manual de Paper, una vez el alojamiento está operativo.

```
python PackDelivery.py probe-http --server RUTA_SERVIDOR
```

Una URL `127.0.0.1`/localhost solo funciona en el mismo ordenador. El probe desde el servidor no demuestra acceso desde otros jugadores; necesitarán una URL alcanzable desde sus clientes, sin publicar sus archivos ni cambiar el túnel sin autorización. Tampoco garantiza que Minecraft haya aplicado el pack (eso requiere confirmación del cliente). La revisión estructural no sustituye QA de texturas, shaders, modelos o licencias.

## QA

`python -B test_pack_delivery.py`: pruebas con servidor y ZIP de ficción creados en carpetas temporales, puertos locales y HTTP local. Pruebas de corrupción, formatos, duplicados, rutas, hash desactualizado, conflictos de puerto, archivo cambiado después de preparar, reintento, rollback e HTTP equivocado. Nunca se inicia un servidor Minecraft ni se toca un mundo real. El módulo y el arte v19 se mantienen separados; fuentes y pruebas únicamente, sin packs derivados del cliente en el release.

Prueba CLI adicional: `python -B probe_delivery.py --baseline RUTA_PACK_BASE --candidate RUTA_PACK_V19_RECONSTRUIDO`, con 9.048 entradas originales de foundation y 12.237 del pack v19 recreado localmente; ocho pasos (uno debe fallar por falta de confirmación), reemplazo, restauración, instalación repetida y HTTP exacto. Los packs de la prueba no se incluyen en el módulo público.
