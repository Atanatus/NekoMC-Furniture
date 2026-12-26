# NekoMC Estadio 0.1.0 LAB
Fuente original del prototipo Paper 26.4 build 66 / JDK 25. No incluye mundos, configuraciones, planes de un servidor, JAR ni assets de terceros.

## Compilación local
En PowerShell, con una instalación Paper 26.4 build 66 que ya tenga sus dependencias en libraries y una instalación JDK 25:
```powershell
.\Construir-Estadio.ps1 -PaperHome <paper-home> -JdkBin <jdk-bin> -OutputDir <new-output-folder>
python -B generar_balon.py
python -B -m unittest test_convertir_asientos test_ball_assets
```
Sustituye los placeholders por rutas propias. El script compila y ejecuta la prueba Java sin iniciar Paper, y no instala nada. El contenido de las clases es reproducible con la API y JDK verificados; el contenedor JAR puede variar por timestamps. La carpeta pack-ball-overlay es una superposición de 8 archivos, no un pack completo. Contiene texturas originales, incluyendo copias idénticas en block/stadium para el atlas y un modelo que las referencia. Integrar mediante la distribución de resource pack del servidor con comprobación previa de conflictos; no sobrescribir un pack completo. La corrección de atlas está comprobada por contenido, pendiente de comprobar visualmente en cliente. Las filas opcionales demandan 9 modelos originales independientes (nekomc:stadium/seat_row_{navy,petrol,amber}_{6,8,10}), no incluidos aquí. No activar su vista sin disponer de esos recursos.

## Asientos y sectores
Cada posición designada tiene stairs bottom, straight, dry. No se crean espectadores ni se promete un aforo. El índice admite 120000 posiciones, máximo 64 monturas efímeras para jugadores; vista de filas OFF, cap 128 displays global/32 por jugador, creación 8 por segundo, sólo chunks cargados. No altera bloques.
Manifiesto UTF-8 TSV en plugins/NekoMCEstadio/plans/<name>.tsv:
- H<TAB>world
- R<TAB>sector<TAB>x<TAB>y<TAB>z<TAB>count<TAB>dx<TAB>dz<TAB>facing<TAB>carrier
- G<TAB>sector<TAB>id<TAB>x<TAB>y<TAB>z
Count 1..256 y vector cardinal perpendicular al facing nativo; carrier permitido: minecraft:red_nether_brick_stairs, minecraft:prismarine_brick_stairs, minecraft:polished_blackstone_brick_stairs. Cada sector requiere un acceso; el plugin no certifica rutas ni evacuación.
Convertir-Asientos.py recibe --world, --seats, --gates y opcional --mapping. Los TSV de entrada de asientos tienen x,y,z,facing,tier,blockdata y sector (o mapa explícito tier/facing/sector); acceso sector,id,x,y,z. Imprime plan a stdout, no escribe el mundo.
Admin: /estadio asientos cargar <name>, /estadio asientos quitar (exige desocupado), /estadio asientos vista on|off. Usuario: /estadio asientos estado, /estadio asientos revisar (hasta 32 cercanos), /estadio sector [id], /estadio soltar. Clic derecho sobre asiento verificado, Mayús para bajarse. Revisión offline no certifica pose ni rendimiento.

## Balón local, MVP
Configurar con permiso nekomc.stadium.admin en el mundo deseado: /estadio campo <x0> <y> <z0> <x1> <z1> <x|z> (rectángulo inclusivo 105x68), /estadio porteria <min> <max> (boca centrada, ancho 5..10), /estadio marcador <x> <y> <z> <yaw> (opcional). /estadio revisar exige 7/7 muestras y verificación visual independiente del suelo, obstáculos y porterías. /estadio estado. /estadio comenzar libre o equipos; /estadio equipo local|visitante|ninguno (hasta 11 por lado), clic derecho balón para tiro, Mayús+clic para pase. /estadio parar retira entidades propias. Sin reglas completas FIFA/IFAB, tiros altos, faltas ni árbitro. El balón es horizontal, con detección de gol por cruce de línea, fricción y reset de 40 ticks; comprobar obstáculos reales, chunks y soporte. Las vistas, monturas y partido son entidades no persistentes; config y plan seleccionado se guardan. No fuerza chunks ni escribe bloques.
Permisos: nekomc.stadium.use (default true), nekomc.stadium.admin (OP).

## QA
487521 aserciones Java offline, 15 casos del parser de entrada, 7 tests del conversor y 1 test de assets. Las 16 clases y plugin.yml reconstruidos son byte-idénticos a R02. Prueba real limitada: carga del plugin, 7/7 campo/portería, 27/27 muestra de asientos, 13 displays de fila, inicio y parada de partido; el cliente detectó textura del balón ausente, motivando la corrección del atlas. No se ha certificado el juego completo, la corrección visual en cliente ni rendimiento masivo. No incluye datos de esa instalación.
