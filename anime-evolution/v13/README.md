# NekoMC Vida Urbana 2.1.0

Complemento original y autÃ³nomo para Paper 26.4 / Java 25. Sustituye el sistema antiguo de mundo fijo por rutas explÃ­citas configuradas por administradores. No requiere mods de cliente ni paquetes adicionales. Los NPCs se representan mediante aldeanos adultos, con profesiÃ³n/variante diferente segÃºn su funciÃ³n; aprovechan las texturas anime del servidor si estÃ¡n activas. No son jugadores disfrazados ni comerciantes reales.

## Comportamiento
- Peatones y visitantes recorren tramos cardinales de 5â€“64 celdas, con giros y pausas en destino. Trabajadores, comercio y seguridad pueden tener un puesto estacionario que vuelve la cabeza hacia visitantes prÃ³ximos.
- MÃ¡ximo global 10 NPCs simultÃ¡neos, mÃ¡ximo 1 por ruta y lÃ­mites por rol: peatÃ³n 5, empleado 3, comercio 3, ocio 3, seguridad 2. Como mÃ¡ximo una apariciÃ³n cada dos segundos. Distancia de activaciÃ³n 44 bloques, retirada 54, separaciÃ³n inicial 7. El sistema se apaga al quedarse vacÃ­o.
- Comprueba todos los bloques de suelo y dos de aire antes de aparecer, y durante el recorrido. Revalida rutas completas cada cinco segundos y no fuerza chunks. Las calzadas gris/blanco, agua, losa de carretera y superficies no autorizadas se excluyen.
- No altera bloques, no comercia ni concede premios; NPCs no persistentes, protegidos del daño por eventos, no colisionan con jugadores y sin recogida de objetos. Si hay obstrucciones, se retiran. Los puestos no deambulan. No hay coches NPC en esta versiÃ³n.
- El CSV incluido es vacÃ­o deliberadamente: cada servidor define sus propias rutas y no se publican las coordenadas de otros mundos.

## Administrar
`/vidaurbana estado` muestra recuentos, incidencias y lÃ­mites; `/vidaurbana off` retira todas las entidades gestionadas; `/vidaurbana on` activa.
Para crear una ruta, sitÃºate en el inicio peatonal y ejecuta:

```
/vidaurbana ruta paseo PEATON caminar
/vidaurbana punto
/vidaurbana guardar
```

Antes de **cada** `punto`, camina recto hasta el siguiente giro o destino. No mezcles diferentes alturas, diagonales, retrocesos ni atravieses calzadas. Los puestos se crean con `/vidaurbana ruta recepcion EMPLEADO puesto`, luego `/vidaurbana guardar`. Otras funciones: listar, recargar, cancelar y borrar <id>. Permiso nekomc.vida.admin (op).

Archivo `plugins/NekoMCVida/routes.csv`: id,mundo,rol,modo,yaw,x:y:z|x:y:z... (sin espacios). Roles PEATON, EMPLEADO, COMERCIO, OCIO, SEGURIDAD; modos WALK, POST. Un puesto usa un solo punto. EdiciÃ³n en juego valida el mundo actual antes de escribir de manera atÃ³mica. No arrastres rutas entre mundos con nombres diferentes.

## IntegraciÃ³n y QA
Compilar con `Construir-Vida.ps1 -PaperRoot <ruta-al-servidor-local>`, con Paper/API y bibliotecas de 26.4 disponibles. Se ejecuta ProbeRoutes antes de empaquetar. Con el servidor parado por su operador, respaldar el JAR existente y sustituir NekoMCVida.jar por NekoMCVida-2.1.0.jar. Conservar/copiar las rutas configuradas para ese mundo; nunca sobreescribir otro servidor por error.
Si el lanzador copia el JAR original en cada arranque, seleccionar este JAR explÃ­citamente en ese paso de copia, no cambiar el servidor de origen.
Pruebas offline: parser, esquinas, geometrÃ­a, accesibilidad por bloque, lÃ­mites y exclusiÃ³n de calzadas. El movimiento real, presentaciÃ³n visual y TPS requieren prueba en el servidor por su operador. No se promete animaciÃ³n humana; se mantiene compatibilidad vanilla.

## Reacciones de personalidad 2.1
- Peatones: 60% huidizos, 30% defensivos, 10% armados. Otros roles tienen perfiles diferentes; la personalidad se asigna al aparecer. Sólo reaccionan a golpes directos de un jugador; no atacan espontáneamente.
- Huida y defensa se limitan a celdas adyacentes verificadas de la ruta original, sin atravesar calzadas. Los puestos no abandonan su punto.
- Reacciones de 10 segundos (15 como máximo si se insiste), se cancelan al alejarse o cambiar de mundo. Máximo cuatro contraataques por incidente, alcance/visibilidad y pausa. En creativo se muestran efectos sin daño; en supervivencia o aventura hay daño arcade leve.
- NPC armado muestra una espada de hierro Minecraft mediante un display temporal no persistente, sin objetos de recompensa. El display se retira al terminar, descargar chunk o apagar. No necesita otro pack.
- /vidaurbana reacciones off deshabilita y limpia las reacciones. /vidaurbana estado muestra los perfiles y reacciones activas.
- Prueba real de golpe, animación y seguimiento todavía pendiente hasta arrancar manualmente el servidor.
