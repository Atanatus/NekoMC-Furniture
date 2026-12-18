# NekoMC Vida Urbana 1.0.0

Complemento de Paper 26.4 para el mundo `world_20261213_171300`. 111 paseos cortos a partir de los bloques guardados del mundo. Solo carriles peatonales comprobados: las dos aceras de entrada al barrio, paseo del faro, zonas abiertas del puerto y pasillos verificados del puente. No modifica bloques, no instala texturas ni altera NekoMCCatalog/WorldEdit. NPCs visibles para todos los jugadores sin descarga adicional.

Los peatones aparecen cerca de jugadores, como máximo uno cada dos segundos. Topes: 5 puerto, 2 faro, 4 entrada al barrio y 2 puente, con máximo 10 simultáneos para todo el servidor. No abre chunks ni crea peatones persistentes ni permite comerciar con ellos. Usa atuendos vanilla variados. Si cambias el suelo, el plugin omite ese recorrido. Los coches NPC quedan fuera hasta que estén claros los sentidos.

## Instalar

Con Paper parado, coloca el JAR y el instalador en la misma carpeta y ejecuta `& .\Instalar-VidaUrbana.ps1`. Usa `-Comprobar` para verificar el JAR sin instalar. Arranca Paper como siempre. `/vidaurbana estado` indica el recuento; `/vidaurbana off` desactiva y retira los peatones al instante, `/vidaurbana on` los reactiva.

Compilado con Java 25 contra el Paper API instalado. Pruebas fuera del servidor: carga del CSV desde el JAR, límites y exclusión del asfalto. La caminata y el rendimiento en juego se comprueban tras el primer arranque.

