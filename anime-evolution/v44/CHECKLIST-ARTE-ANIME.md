# NekoMC · checklist acumulativo de dirección artística

Revisar antes de cada ciclo. No reintroducir una idea descartada sin nueva evidencia o cambio de dirección explícito. Registrar fecha, estado, prueba, motivo y criterio de reconsideración.

## Decisiones consolidadas / descartes

| Fecha | Elemento | Estado | Motivo / evidencia | Reconsiderar solo si... |
|---|---|---|---|---|
| 22–24 dic 2026 | Mapas procedurales tipo San Andreas | DESCARTADO | la dirección del proyecto prefiere mundo 100% normal y construcción manual; reconstrucción procedural dificultó edición. | la dirección del proyecto solicita un mundo separado de nuevo. |
| 22–24 dic 2026 | Eliminar o reasignar bloques nativos a bloques propios | DESCARTADO | Preservar todos los IDs, comportamiento y construcciones. | Nunca dentro del alcance actual. |
| 24 dic | Grano, rugosidad, aberración cromática y temblor analógico | DESCARTADO | El usuario pidió anime moderno limpio. Orbitals usa imperfecciones retro, pero no encaja con la preferencia. | Se desea un perfil retro opcional y separado. |
| 24 dic | Contorno negro uniforme y saturación global exagerada | DESCARTADO | Produce ruido y confunde lectura de superficies; se escogió silueta selectiva y colores cálido/frío. | Una prueba comparativa muestra mejor claridad sin deteriorar legibilidad. |
| 24 dic | Obligar a instalar un cliente modificado | DESCARTADO | El pack debe llegar por el servidor sin instalaciones adicionales de jugadores. | la dirección del proyecto modifica explícitamente ese requisito. |
| 24 dic | Renombrar elementos con nombres GTA o de franquicias anime | DESCARTADO | Identidad original, comercial, nombres descriptivos propios. | Nunca dentro del alcance actual. |
| 24 dic | Tres planos de color anime, sombras frías y luces cálidas | ACEPTADO / v07 | Referencias GDC Guilty Gear, Orbitals, Genshin; render sintético OpenGL/Vulkan y carga real de v07 sin errores de shader. | Recalibrar por comparación real de escenas. |
| 24 dic | Fauna, flora, bloques nativos, materiales pintados | ACEPTADO / v06–v07 | 1322 bloque PNG y 444 criaturas compiladas localmente; sin cambio de ID, mundo ni modelos. | Probar cada familia en el mundo Debug y escena normal a igualdad de cámara. |
| 24 dic | 148×112 vending_shelves_2x2 limita mips de todo el atlas | VALIDADO EN PACK LOCAL v08, pendiente juego | Log cliente: atlas baja de mip 4 a 2; 1 única textura de bloque no múltiplo de 16. Resample a 160×112, modelos intactos. | Verificar log posterior y ausencia de pérdida de nitidez. |
| 24 dic | Herramientas y armas ficticias vanilla con icono anime | VALIDADO EN PACK LOCAL v08, pendiente juego | Seis ilustraciones originales; 35 herramientas de siete materiales más tijeras, sin modificar mecánicas. | Validar inventario, mano derecha/izquierda, colores y legibilidad. |

## Cola de mejoras pendientes

- [ ] UI /menu: navegación fija y contenido variable, estilo Japanese tech futurista, tipografía clara, priorizar ergonomía, no sobrecarga; no romper inventarios vanilla.
- [ ] Iconos nativos restantes: arco y estados de tensión, cañas, armaduras, alimentos, minerales, mapas, pociones, objetos, partículas; conservar animaciones y estados.
- [ ] Iconos y presentación personalizada: 95 PNG de ítems detectados; revisar familias, vehículos/mobiliario/objetos, no rediseñar mecánicas ni identidad sin comparar.
- [ ] Cielo y clima: medir resultado real de las texturas existentes, sol/luna/lluvia/nieve y nubes; no añadir planos 2D falsos al mundo.
- [ ] Agua: más lectura cristalina y reflejos ilustrados; preservar alfa y animación, distinguir shader de iluminación real.
- [ ] Fauna: verificar variantes y expresividad de ojos y siluetas; no modificar la IA ni reemplazar modelos nativos sin necesidad.
- [ ] Rendimiento: comparar FPS y mips con mismo perfil/cámara; watchdog de Paper se investigará por separado; no atribuirlo a shaders sin evidencia.
- [ ] Calidad artística global: tomar inspiración del anime clásico (Inuyasha, Yu Yu Hakusho, Slam Dunk, Naruto, coleccionismo japonés) con acabado actual, consistente, sin reproducir personajes o marcas. Referencias de dirección artística, no assets copiados.

## Reglas de QA por iteración
- [ ] Revisar el checklist y el último pack comprobado antes de editar.
- [ ] Usar ilustración original y contrastar con una escena de referencia y la versión anterior.
- [ ] Validar ZIP, IDs, modelos, referencias, dimensiones, alfa, metadatos/animación; documentar excepciones de sprites.
- [ ] Validar los shaders si cambian y comparar FPS solo cuando haya medida real.
- [ ] Conservar versión anterior y no cambiar el mundo; no reiniciar Paper/Minecraft remotamente.
- [ ] Publicar solo arte propio/código seguro, nunca mundos, credenciales ni assets nativos del juego; distinguir QA sintético de prueba real.

- 24 dic v08: QA real del ensamblado correcto: 36 iconos a 64×64, vending 160×112, modelos/IDs intactos; pack activado en archivos del laboratorio detenido, prueba de imagen y mipmaps en juego pendiente.

## Roadmap ampliado / 24 dic 2026
- [ ] Interfaz japonesa futurista, navegación fija y legible; más 3D y menos píxel dentro de las posibilidades del cliente, sin perder el dibujo anime.
- [ ] Vehículos terrestres con turbo, aeronaves variadas, navegación marina y colisiones generales de elementos del mundo; verificar escala y control.
- [ ] Seguridad de edificios y fábricas, panel de entrada y salida, registro y operaciones dentro del videojuego.
- [ ] Casino de rol: tragaperras, ruleta y póker con fichas virtuales, sin dinero real ni premios canjeables.
- [ ] GTA y Cyberpunk solo como referentes de sistemas urbanos; no estilos gráficos, nombres o assets. Fortnite temporada Simpsons como referencia técnica de coherencia visual, siempre con dirección anime propia.
- [x] Reconstrucción pública v08: 12198 entradas reproducidas byte a byte de la instalación verificada, sin distribuir el cliente Minecraft. Incluye historial de kits v03–v07 y fuente v02/v08.

## 24 dic — CEL INTERFACE v09
- VALIDADO EN PACK / v09: 45 rutas, 90 pictogramas originales (normal/activo), 64x64. Marcos tech recortados y planos duotonales, color por familia, estado activo oro y etiqueta fija de 3 letras. Contraste visual comprobado en atlas al tamaño lógico de 16 px y 64 px. Tooltip, navegación superior fija, 27 resultados y flechas conservados. Solo 90 PNG propios y descripción del pack cambiados: los 12.107 restantes permanecen idénticos. No hay modificación de plugin, modelos, shaders, GUI nativa ni mundo. Prueba real del cliente pendiente.
- Fuentes: [Orbitals, Unreal Engine](https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals), [Tales of Arise, Unreal Engine](https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise), [Fortnite, coherencia cel-shaded](https://www.fortnite.com/news/fortnite-simpsons-drop-into-springfield-in-br-and-delulu?lang=es-ES), [Paper: componentes](https://docs.papermc.io/paper/dev/data-component-api/). Referencias de técnica, no assets copiados.
- DESCARTADO: cambiar la textura de contenedores vanilla para personalizar /menu: afectaría también cofres y otros inventarios. Reconsiderar solo con una implementación de título/font específica y prueba de escala/compatibilidad. El paso actual usa los item_model namespaced existentes, no exige cliente modificado.
- PENDIENTE: título y pie de página propios, lectura en distintas escalas de GUI y estado seleccionado, previsualización 3D de objetos sin alterar inventarios nativos.
- Observación del cliente: el log de 17:20 registra cuatro errores de atlas combinado en modelos de atrezzo del pack local antiguo NekoMC-Furniture-con-Losas.zip, NO en el v08 de laboratorio. No aplicar parche sin reproducir en la base activa.

- VALIDADO: reconstrucción completa v09, 12.198 entradas idénticas byte a byte; únicamente timestamps del ZIP difieren. Navegación Java: 43 rutas funcionales, 15 familias, límites y paginación.

## 24 dic — CEL ARMORY v10
- VALIDADO EN PACK / v10: 24 iconos de armadura a 64x64 para seis familias (hierro, oro, cobre, diamante, netherita y cota de malla), con ilustración original y anillos diferenciados en la malla. 28 capas de equipamiento humanoide/adulto, bebé, piernas, caballo y nautilus con paleta cel coherente, dimensiones UV y alfa exactas. Conserva silueta lógica de iconos para soporte de trims; modelos, adornos, tintes, mecánicas, mundo y shaders intactos. Inventario y UV antes/después en vista esquemática; prueba real pendiente.
- Fuentes: [Tales of Arise, dirección de color y sombreado cel](https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise); [Minecraft Java 1.21.2, capas de equipo](https://www.minecraft.net/it-it/article/minecraft-java-edition-1-21-2), [Minecraft 1.21.11, atlas y tintes](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-11). Verificado con definiciones y PNG del cliente 26.4 instalado; no se distribuyen esos recursos nativos.
- DESCARTADO: aplicar las ilustraciones de placa sin máscara ni respetar trims; prueba muestra 20–26% del área de los adornos quedaría parcialmente fuera de silueta. Se conserva alfa lógico. Reconsiderar solo con rediseño completo de modelos/adornos y QA real.
- DESCARTADO: reutilizar icono de placa para cota de malla; se implementó motivo original de anillos.
- PENDIENTE: cuero teñible y overlays, casco de tortuga y otros accesorios, trims y apariencia equipada real; no aplicar transformaciones a tintes sin validar.
- Revisión 19:26: registros de laboratorio y cliente no muestran sesiones nuevas de v08/v09; no afirmar prueba real ni FPS/TPS.

- VALIDADO: reconstrucción completa v10, 12.226 entradas idénticas byte a byte; únicamente timestamps del ZIP difieren.

## 24 dic — CEL TURBO v11 (sistema, dirección visual anime)
- VALIDADO COMPILACIÓN Y PRUEBAS PURAS / v11: turbo arcade en Centella MX (24.8 bloques/s vs 11.8 normal), Vórtice X (23.6), Kairo RS (22.4) y Trueno GT (20.4). F con W, 3 s de impulso y 5 s de recarga; liberación de W, freno, impacto y desmontaje cancelan el impulso. Máximo 7 subdivisiones de barrido por tick, reutiliza colisiones existentes y comprobación de chunks cargados. HUD de velocidad/recarga y estela de partículas cian/blancas limitada a tres cada cuatro ticks mientras el turbo está activo. Mantiene IDs, dimensiones, catálogo y mecánicas de los vehículos no deportivos. Prueba real de montaje/teclado/colisiones pendiente; no se inició el juego.
- Fuentes: [Paper PlayerSwapHandItemsEvent 26.4](https://jd.papermc.io/paper/26.4/org/bukkit/event/player/PlayerSwapHandItemsEvent.html) (evento cancelable de cambio de mano); [Input de Paper](https://jd.papermc.io/paper/26.4/org/bukkit/class-use/Input.html); [controles de Minecraft Java](https://help.minecraft.net/hc/es-mx/articles/360059148111-Hotkeys-in-Minecraft-Java-Edition).
- DESCARTADO: interceptar la E de abrir inventario como tecla personalizada desde un servidor vanilla. F es el atajo existente de cambiar mano, interceptado únicamente cuando conduce una pieza compatible; fuera de ella se mantiene normal. Permite reasignar manualmente teclas en Minecraft, no obliga a modificar cliente. Reconsiderar E independiente solo si cambia el requisito de cliente vanilla.
- PENDIENTE: test real de motor de moto y deportivos en carretera plana, freno delante de pared, cambio manual F, subida/bajada de asiento y distancias; ajustar experiencia con pruebas reales y medir TPS, sin prometer resultado de servidor no ensayado.
- BACKLOG: modelos originales de más motos deportivas, camiones y vehículos de servicios, navegación aérea/marina, colisiones y tamaños, seguridad, iluminación, fauna y sistemas de rol; conservar identidad anime y nombres propios.

- VALIDADO: recompilación pública v11: 92 entradas JAR idénticas byte a byte; los timestamps ZIP difieren.

## 24 dic — v11.1: control Ctrl izquierdo
- CORRECCIÓN SOLICITADA: E abre inventario/menú; Mike elige Ctrl izquierdo. Se elimina el evento de intercambio de mano F y se utiliza la entrada de esprintar enviada por Minecraft. Verificado en configuración del cliente local que Ctrl izquierdo es sprint, E inventario, F cambio de mano y modo sprint de mantener. Se comprobó en la implementación local 26.4 que KeyboardInput transmite el estado de keySprint en Input y LocalPlayer envía cambios de Input al servidor. Sin modificar configuración del jugador.
- VALIDADO COMPILACIÓN Y PRUEBAS PURAS: flanco de combinación Ctrl+W (ambos órdenes), mantener no repite, soltar permite nuevo pulso con cooldown, incompatibilidad con S/freno. Dinámicas y límites v11 intactos. Pendiente prueba del nuevo input en montura real. F y E no interceptados por el módulo.
- PRUEBA REAL V11 / arte v10: Paper activó plugin 19:48:34, jugador conectó y abrió /menu 19:50:33. Cliente cargó pack SHA1 ef7d3883f1029f9b402fc7d8d76200a10ece0a32 19:49:11, Vulkan, atlas bloques 16384x8192x4 a 19:49:14; corrección de mipmaps v08 confirmada en juego. Los cuatro avisos de modelo de atrezzo se produjeron al cargar únicamente el pack local antiguo antes y después de la conexión, no durante la carga del pack del servidor. Prueba específica de turbo Ctrl y aspecto de armaduras pendiente.

- VALIDADO: recompilación pública v11.1: 92 entradas JAR idénticas byte a byte; los timestamps ZIP difieren.


## 24/12/2026 · CityWorks v12
# Checklist de evoluciÃ³n anime Â· v12

- Aceptado: urbanismo por planos, comprobaciÃ³n de bloque anterior y lÃ­mites; nunca pega encima de toda una parcela si existen cambios del jugador.
- Aceptado: escalera estructural continua, mobiliario propio colocado por el motor original, lÃ¡mparas funcionales, entrada y rutas interiores accesibles; QA de registro de bloques real.
- Aceptado: Vida Urbana 2.0 con puestos y rutas explÃ­citas, mÃ¡ximo 10 NPCs, sin carga forzada permanente de chunks; sin comercios reales.
- Descartado: inventar modelos/replicar bloques vanilla y simular muebles con entidades sin su ciclo de vida; reconsiderar Ãºnicamente si el motor real aporta prueba equivalente.
- Descartado: NPC masivos/aleatorios o rutas que cruzan calzadas; recuperar Ãºnicamente con mediciones de carga y navegaciÃ³n verificable.
- Pendiente: ejecutar plano en Minecraft, revisar que la segunda comprobaciÃ³n devuelve cero pendientes, geometrÃ­a visual y TPS; comprobar las rutas tras cambios nuevos.
- Pendiente prÃ³xima revisiÃ³n grÃ¡fica: mantener CEL ARMORY v10, revisar materiales/equipamiento aÃºn no actualizados y calidad cel japonesa limpia. No aceptar una simple capa global de rugosidad, no copiar GTA/cyberpunk visual ni distribuir archivos vanilla.


## 24/12/2026 · Vida Urbana 2.1
# Vida Urbana v2.1 — 24/12/2026
- Aceptado: personalidad diferenciada por rol, reaccion solo ante agresion directa, retorno a recorrido seguro.
- Aceptado: espada de Minecraft original del pack ya instalado, display temporal.
- Conservado: cap 10, rutas y CityWorks v12, pack de servidor automatico, Ctrl+W.
- Validado offline: 38 checks de rutas + 40 de personalidad y limites, compilacion Paper 26.4.
- Pendiente: golpe real, animaciones, huida por esquina, limpieza de display y TPS.


## 25 dic - CEL GEAR v14
- VALIDADO EN PACK: 12 iconos de equipo a 64x64, 11 capas equipadas de cuero, caballo, caparazon y alas; color multiplicativo neutral y mascara logica exacta, UV intacto. 24 entradas cambiadas; 12237 total. Overlay vacio de pechera de cuero preservado (confirmado fuente nativa 26.4).
- Fuentes: https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-11 ; https://www.minecraft.net/es-mx/article/minecraft-java-edition-1-21-2 ; https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise . Definiciones de tinte verificadas de cliente 26.4 local. No distribuir texturas derivadas del cliente; solo algoritmo original.
- DESCARTADO: modificar modelos/mascaras o rellenar overlay intencionalmente vacio; se reconsideraria con pruebas de trims y tintes reales.
- PENDIENTE: contraste de tintes en juego, capa equipada y alas; UI titulo/pie, colisiones y fauna. No cambiar shaders por defectos graficos no reproducidos. Pack servidor v10 activo; v14 preparado aparte.

- VALIDADO: reconstruccion completa 12237 entradas identicas byte a byte; solo difieren marcas de tiempo ZIP.

## 25 dic - Vida Urbana 2.2 v15
- VALIDADO OFFLINE: el punto medio exclusivo descartaba rutas cuyos extremos estaban cerca. Selector geometrico en todas las celdas de rutas autorizadas, 12 bloques preferidos, 3-44 limites, 7 de separacion, puestos fijos y mundos distintos aislados. Carga de chunks no forzada, limite global y por rol conservados. 2731 comprobaciones de seleccion y regresiones 38+40, compilacion Paper 26.4 Java 25.
- Fuentes: https://docs.papermc.io/paper/dev/entity-pathfinder/ ; https://jd.papermc.io/paper/26.4/com/destroystokyo/paper/entity/Pathfinder.html ; API local. No alterar shaders ni equipo v14.
- DESCARTADO: aumentar cap de NPC o crear rutas aleatorias para solucionar despoblacion; reconsiderar solo con perfil TPS y rutas certificadas.
- PENDIENTE: confirmar apariciones y distancias en juego, reacciones, carga v14 y TPS. En siguiente revision priorizar un salto grafico de ambiente/materiales o colisiones con evidencia.

## 25 dic - CEL PANTRY v16
- VALIDADO EN PACK: 17 ilustraciones originales a 64x64 de alimentos; contorno y dos planos de sombra, prueba visual de 16px, siluetas reconocibles, modelos item/generated nativos intactos; manzana encantada comparte manzana dorada y conserva glint. 18 entradas cambiadas, 12237 total. No se cambian shaders, modelos, atlas ni IDs.
- Fuentes: https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-11 ; https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals ; https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise . Definiciones de items verificadas del cliente local Java 26.4.
- DESCARTADO: aplicar el estilo via un filtro global de ruido; arte original por familia con detalle que sigue legible a 16px.
- PENDIENTE: inventario y extruido en mano, FPS/TPS, carga v14/v15/v16 real; restantes items y entorno, colisiones.

- VALIDADO: 12237 entradas de reconstruccion identicas byte a byte; los contenedores ZIP difieren por marcas de tiempo.

## 25 dic - Colisiones auxiliares v17
- VALIDADO OFFLINE: registro vigente independiente de entidades cargadas, retiro explicito persistente de UUID de proxy + propietario, limpieza de sobrantes cuando propietario cargado no los reconoce; epoch reset conserva muebles. Opt-in, cap original y perfiles intactos. 801 pruebas de registro, compilacion Paper 26.4, 99 entradas ajenas identicas.
- Fuentes: https://docs.papermc.io/paper/dev/pdc/ ; https://jd.papermc.io/paper/26.4/org/bukkit/event/world/EntitiesLoadEvent.html ; https://jd.papermc.io/paper/26.4/org/bukkit/Bukkit.html . API local y analisis de CollisionEngine.
- DESCARTADO: interpretar ausencia de propietario como borrado; puede estar descargado. No aplicar colision masiva ni activar automaticas sin prueba real. Tampoco tocar shaders por error sin reproducir.
- PENDIENTE: colision fisica y carga/descarga reales en laboratorio; comprobar pack y FPS/TPS, continuar arte de objetos/ambiente.

- VALIDADO: recompilacion de la fuente publica produce JAR byte a byte identico.

## 25 dic - CEL BISTRO v18
- VALIDADO EN PACK: 22 iconos originales mas (pescado, pollo, conejo, cordero, huevos en tres variantes, cuencos/guisos, miel, alga). 39 iconos culinarios junto a v16. Contorno selectivo y tres valores, prueba de silueta 16px. 23 entradas cambiadas, 12237 total; resto byte a byte intacto. Definiciones y modelos item/generated de Java 26.4 intactos, incluido display de cabeza del bacalao.
- Fuentes: https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-5 (huevos marron y azul, con variantes propias); https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals (capas de cel y contraste); inspeccion local de modelos 26.4.
- DESCARTADO: convertir huevos de tres variantes en un unico icono o modificar modelos especiales para acomodar arte; reconsiderar solo con compatibilidad demostrada.
- PENDIENTE: inventario/mano en juego, comprobar carga v18 y colisiones v17, no repetir familias culinarias; priorizar cielo/ambiente o materiales, efectos no invasivos, sin cambios de mundo. Logs sin actividad de juego nueva.

- VALIDADO: 12237 entradas de reconstruccion identicas byte a byte; los contenedores ZIP difieren por marcas de tiempo.

## 25 dic - CEL BREEZE v19
- VALIDADO EN PACK: separar las particulas ambientales de hojas del filtro inicial de v07 y redibujar 48 sprites originales (seis familias). Tamaño 30x30 multiplo de 3/5; área alfa, centro y media de color acotados; tinte multiplicativo gris neutro exacto para follaje genérico. Se verifican definiciones de partículas de Java 26.4 y se preservan intactas, incluidas las variaciones de color. Cero partículas nuevas, sin cambios de simulación, shaders ni mundo.
- Fuentes: https://feedback.minecraft.net/hc/en-us/articles/35298208390797-Minecraft-Java-Edition-1-21-5-Spring-to-Life y https://feedback.minecraft.net/hc/en-us/articles/48913133328013-Minecraft-Java-Edition-26-3 (hojas de álamos por color); https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals (arte cel de objetos y efectos). Cliente oficial 26.4 SHA1 4c2bf9e253762186ec9d85a4583ace96caa2a82e del manifiesto Mojang, solo para QA.
- DESCARTADO: cambiar frecuencia, física, opacidad extrema, tamaño de quads o shaders para forzar efecto; reconsideración solo con prueba de campo y perfil de rendimiento. Mantener separada la causa de transparencia de chunks.
- PENDIENTE: prueba real de atlas de partículas, contraste del bioma y apariencia a distancia. PC principal desconectado; lanzador acumulativo Windows pendiente de verificación local sobre su pack v18. Publicación de fuente reproducible desde nube autorizada.

- VALIDADO: 49 entradas modificadas (48 PNG y pack.mcmeta); las 12237 entradas de la reconstrucción Linux coinciden byte a byte con parche incremental Linux. Entorno y hashes registrados; no se afirma equivalencia binaria con Windows. Aumento teórico de RGBA de 156672 bytes sin padding del atlas. Sin cambios de definiciones ni mundo.

## 25 dic - PackDelivery v20
- VALIDADO OFFLINE: módulo independiente de entrega del pack para servidor, con ZIP/CRC/formato 104.0, hashes SHA256/SHA1, preparación privada reversible, actualización exclusiva de SHA1 y require-resource-pack, protección de puertos y bloqueo, rechazo de cambios externos, rollback de estado conocido, verificación GET de bytes y aviso URL loopback. 43 pruebas sintéticas Linux, sin necesitar servidor Minecraft. Preserva el generador v19 y plugins v17/v15 íntegros.
- Fuentes: https://docs.papermc.io/paper/reference/server-properties/ ; https://docs.papermc.io/adventure/resource-pack/ ; https://www.minecraft.net/en-us/article/minecraft-java-edition-26-4 (104.0) ; https://feedback.minecraft.net/hc/en-us/articles/39966147272589-Minecraft-Java-Edition-1-21-9-The-Copper-Age (min/max formato moderno).
- DESCARTADO: obligar al jugador a copiar ZIP, aceptar HEAD como prueba del archivo servido, cambiar URL a un servicio público sin permiso, o sustituir pack cuando servidor está activo. No extraer ZIP desconocidos; solo validar.
- PENDIENTE: Windows, puesta en marcha manual, descarga y aplicación real cliente; no afirmar disponibilidad remota ni FPS/TPS. Mantener el lanzamiento existente hasta QA local. Una interrupción abrupta entre sustituciones exige revisión de lock y recuperación explícita; no borrar bloqueos ni restaurar cambios ajenos automáticamente.

- VALIDADO: prueba CLI completa sobre copia desechable del pack base original (9048 entradas) y v19 reconstruido (12237 entradas, 36092906 bytes); 8 pasos, incluida negativa sin confirmación, rollback y GET exacto. Sin Paper, Minecraft ni cambios de mundo.

## v21 · CEL GRIP
- [x] 7 axes, 7 hoes corrected relative to native grip-axis blade orientation.
- [x] 36 original tool icons binary alpha; 21 unrelated weapon-state assets unchanged.
- [x] All 12,237 entries preserved; 37 changed including metadata. No model or world changes.
- [ ] Verify first-person, third-person and offhand in actual game.

## v22 - CEL ROAD
- [x] Restaurado exclusivamente el enlace de losa petrificada doble seca al modelo original de asfalto.
- [x] Seis estados auditados; cinco intactos; ninguna textura o modelo nativo modificado.
- [x] 12.238 entradas identicas al aplicar sobre ambas bases v21 reconstruidas y entrega CLI PASS.
- [ ] Verificar aspecto en cliente tras arranque manual.

## v23 - CEL CITY
- [x] 36 original urban/vegetation textures with controlled contrast, 27 native paths and 9 NekoMC paths.
- [x] All 12,238 entries preserved; 37 changed, no model/blockstate or gameplay changes. Asphalt carrier maintained, glass alpha exact, grass tint neutral.
- [x] v23 independent application to two verified v22 bases, zero differing entries. Full fresh cumulative build not rerun this cycle.
- [x] PackDelivery raw ZIP-name checks; 42 Windows tests passed, two privileged symlink tests skipped; eight actual-pack CLI fixture results.
- [ ] Verify actual client art, runtime and performance. Continue coherent anime treatment of remaining environment and characters.

## v24 - CEL ATMOS
- [x] 28 original atmospheric textures: 64 animated water frames, Sun and Moon, 14 particle sprites, rain and snow.
- [x] Corrected six moon-phase orientations relative to native semantics. Water tint neutral, overlay alpha exact. Spatial/temporal periodicity, frame cadence and definitions preserved.
- [x] 12,238 entries preserved; 29 changed; independent incremental builds identical on every entry. PackDelivery v23 local CLI fixture passed.
- [x] CEL CITY v23 loaded in actual client and visual direction approved by user; preserve it.
- [ ] Verify v24 water/sky/weather in client. No claim of dynamic reflections or global shader.

## v25 - CEL COMPLEX
- [x] 200 original namespace asset additions, 22 new catalog models, 18 equipable clothing pieces. 12,438 entries equal between independent v24 input builds, no native asset changes.
- [x] Six server modules compiled for Paper 26.4; furniture, outfits, lighting, multistop elevator, session protocol and commerce/interaction tests offline.
- [x] Eight synthetic and eight real-artifact transaction fixture results, rollback verified.
- [ ] Runtime client visuals, physical movement, interactions and installer user launch. Cinema browser and GPU surface prototype NOT operational, optional future module only. Cart inventory, escalator standing pose and actual RGB lighting remain future tasks.

## v26 — CEL ATLAS
- [x] Root cause identified from 26 actual client missing-texture warnings; 143 model references outside block atlas.
- [x] All 54 source PNGs preserved and copied byte-for-byte; only 26 model texture mappings changed, plus pack description. 3,614 direct references checked.
- [x] 12,492 entries compared across independent v26 results; no content differences. No plugin, native art, or world changes.
- [ ] Full v02-v26 rebuild, actual Minecraft client rendering, visuals, gameplay and remote pack delivery pending.


## v27 - CEL MINERAL + selective parcel removal (25 Dec)
- [x] 24 original 64 px resource/mineral icons, binary alpha, native generated model definitions preserved. Checked light/dark and 16 px. 25 modified entries including metadata, 12,467 untouched, 12,492 compared across two verified v26 bases with zero differences.
- [x] v26 actual client reload: cache SHA1 verified, no new complex missing-texture warnings after reload. v27 runtime pending.
- [x] Generic parcel removal 0.1.1: same catalogue SHA, one supervised preview/apply of 137/137 roots, structures and inventories preserved; no proxies in tested parcel. 48 new synthetic assertions and seven exact recompiled class bytes. Private plan excluded.
- [x] Sources: https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals ; https://docs.papermc.io/paper/dev/pdc/ ; https://docs.papermc.io/adventure/resource-pack/ . Native item definitions verified locally, originals never redistributed.
- [ ] Verify v27 inventory, third-person, dropped items and runtime; full cumulative rebuild in separate environment underway. Do not copy native art, alter shader/model semantics, or activate dynamic pieces without guarded placement.
- [ ] Preserve the new architectural workflow; do not make further world changes without the operator.


## v28 - CEL ARCHITECTURE + Verificar Obra (25 Dec)
- [x] 24 original 64 px tiles: 11 wood/parquet, 11 masonry/ceramic, two polished stones. 27 v23 native paths verified untouched. Opaque alpha exact, no animated/tint-index targets, 3x3 periodic tile mosaics and zoom visually checked. 25 modified entries including metadata, 12,467 untouched, 12,492 compared across two v27 bases, zero differences. No geometry, model, state, atlas or world changes.
- [x] v27 original art regeneration cross-platform: decoded RGBA of all 24 original icons identical to published original overlay; PNG encoding differs across environments. Full fresh Linux v02-v27 build PASS 12,492 entries, 1,322 native block textures, 3,614 atlas mappings admitted and zero missing; 24/24 decoded original icon RGBA verified in actual rebuilt archive. No cross-OS archive equality claimed.
- [x] Offline CityWorks plan guard pinned to exact tested catalogue SHA. 513 IDs, 321 adapter-eligible and 192 excluded before footprint checks. 17 synthetic test methods PASS; 21 prior plans read locally, 15 static PASS and six rejected (3 chunk cap, 6 dynamic ID diagnostics). No plan writes, runtime review still mandatory.
- [x] Sources: https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise ; https://www.minecraft.net/en-us/article/minecraft-java-edition-26-4 ; https://worldedit.enginehub.org/en/latest/usage/clipboard/ . Native client inspected only for compatibility.
- [ ] v28 actual client rendering and full fresh v28 cumulative rebuild; verify repeating surfaces and shading in city. No shader/physics changes without evidence. Only existing catalogue furniture or new original designs, and never force a failed CityWorks plan.

## v29 - CEL HARVEST + Verificar Circulacion (25 Dec)
- [x] 22 original 64 px textures: 11 agricultural items and 11 crop stages (eight wheat and three nether wart). Native age mappings, full UV and heights preserved; 22 intentional binary alpha silhouettes, anchoring checked, no tint or model changes. 12,492 entries compared across independent v28 bases, zero content differences; 23 entries changed including metadata, 12,469 untouched. Earlier specialised overlays preserved.
- [x] Full published v28 fresh Linux rebuild PASS, 12,492 entries, 1,322 native block textures, 3,614 admitted atlas mappings and zero missing; all 24 original architecture tiles' decoded RGBA exactly equal published original overlay. No archive byte equality asserted across OS.
- [x] Verificar Circulacion: 19 synthetic tests PASS; schematic orthogonal paths, clearance, explicit state of doors, obstacles, vertical link width and one-way movement, accessible lift requirement. Read-only JSON input and redacted aggregates. Not a real-world export or physics test; in-game walkthrough, geometry, headroom and collision verification still necessary.
- [x] Sources: https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals ; https://worldedit.enginehub.org/en/latest/usage/clipboard/ . Native crop UV and stage definitions inspected locally.
- [ ] v29 fresh cumulative build and actual client check; verify growing crops and item legibility in game. Do not copy native assets or introduce retro noise; retain current urban art direction. No server, geometry, map or gameplay changes.

## v30 - CEL ARCHIVE + Sponge circulation adapter (25 Dec)
- [x] 17 original 64 px item icons: five books, nine stationery/binding, three gallery. 17 native single-layer generated models retained, no tint, no custom model references changed. Feather head transform preserved, intentional binary alpha; 12,492 entries compared across independent v29 builds, zero content differences, 18 changed including metadata, 12,474 untouched. Dynamic maps, actual paintings and frames, glint and book GUI untouched; no earlier specialised overlap.
- [x] Full published v29 fresh Linux rebuild PASS, 12,492 entries, 1,322 native block textures, 3,614 admitted atlas mappings and zero missing; all 22 original agricultural textures' decoded RGBA exactly equal published original overlay. Cross-OS archive equality not asserted.
- [x] Sponge schematic v2 adapter: 18 synthetic and two v29 integration tests PASS; conservative exact whitelist floor support plus 2-8 blocks of clear height, unknown/dynamic states blocked, no inferred stairs/lift, malformed NBT/gzip/size/varints rejected. Redacted counts GRID_ONLY, not path or runtime certification. In-game verification still required.
- [x] Sources: https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise ; https://github.com/SpongePowered/Schematic-Specification/blob/master/versions/schematic-2.md . Native item model compatibility inspected locally.
- [ ] v30 fresh cumulative build and actual client review. Do not alter dynamic map/painting/book data merely for an inventory icon; no world or gameplay changes.


## v31 - CEL STADIUM + particle/football atlas repairs (26 Dec)
- [x] 14 original sports interior furniture IDs, 9 grouped seat models, one original football; 82 added entries, 24 item definitions, 24 models, 34 PNG entries (including three aliases), 3,144 model face refs verified. Original PNGs and aliases are byte-identical; block atlas path fixed after local client reported missing football textures.
- [x] 26 existing complex models: particle alias only, 1,734 face references resolved, all geometry and native states preserved. All 12,574 decoded entries from independent incremental build equal the corrected candidate.
- [x] Generic optional stadium plugin: 487,521 Java assertions, 15 command-parser cases and 8 Python tests; 17 compiled class/descriptor entries match tested source. Modular visuals bounded and off by default; no real-world aforo, complete football rules or client physics certification.
- [x] Original catalogue append-only: 513 historical rows unchanged +14 new IDs; independently reconstructed artwork and small synthetic fixtures. No private schematics, server configuration, logs or world in release.
- [x] References: https://www.minecraft.net/en-us/article/minecraft-java-edition-26-4 ; https://www.minecraft.net/en-us/article/minecraft-snapshot-22w46a ; https://docs.papermc.io/paper/dev/display-entities/ ; https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals .
- [ ] Corrected ball model visual validation in client, gameplay and seating pose/latency tests. Do not restart a running server or overwrite worlds.
- [x] Full fresh v02-v31 Windows rebuild PASS: 12,574 entries, all decoded entries exactly equal independent incrementally rebuilt candidate, all 82 new original assets byte-identical. No archive byte equality claimed; no actual corrected client reload yet.


## v32 - CEL BLOOM + universal atlas guard and Wardrobe v02 (26 Dec)
- [x] 14 original 64-px flower sprites (11 deliberate v07 revisions with binary connected alpha and three previously unhandled original illustrations). Cross/flower pot/generated item, UV, age/animation, native blockstates and strict_cutout mipmap strategy verified unchanged; all bottom anchors match and morphology remains readable at 16 px. 15 changes incl description; 12,559 intact, 12,574 decoded entries identical across two incremental bases.
- [x] Universal read-only atlas verifier: 16 synthetic tests, 8,316 model contexts, 4,253 item definitions. Previous R02 fails on three unique football texture refs, R03/v31/v32 pass zero errors. Parent/aliases, particle, item layers, official block/item atlas directories and PNG existence checked; unsupported atlas override fails closed. Integrated into cumulative build. This is not a render certification.
- [x] Wardrobe v02 original source: 312 offline checks, 18 garment IDs and 216 combinations, byte-reproducible plugin, catalogue compatibility 527, no changes to native skins or unrelated equipment. Optional plugin upgrade, preserve PDC and old data.
- [x] References: https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise ; https://feedback.minecraft.net/hc/en-us/articles/40503851982093-Minecraft-Java-Edition-Snapshot-25w43a ; https://docs.papermc.io/paper/dev/pdc/ . Current native definitions checked locally.
- [ ] Actual client flower display, corrected football display, wardrobe reconnect, multiplayer and inventory interactions. Do not start a live server or overwrite worlds.
- [x] Full fresh v02-v32 Windows rebuild PASS: 12,574 entries, all decoded bytes exactly equal independent v32 candidate, all 14 original PNGs byte-identical; final universal atlas verifier exit 0, 8,316 model contexts and 4,253 item definitions. No archive byte equality claimed.


## v33 - CEL PIGMENT + protected build delivery (26 Dec)
- [x] 16 original 64-px dyes: coherent folded pigment packet and ceramic cup with broad hue patches, clean contours and stepped highlights. The earlier v07 generic 32-px item treatment had no dedicated dye family. Accepted after all 16 silhouettes passed connected binary alpha, exact canonical RGBA, nearest 16-px color coverage and individual generated model checks. No native tint, model, item definition, atlas, gameplay or world changes.
- [x] Independent incremental build: 12,574 entries, 17 changes including description, 12,557 untouched; global atlas 8,316 model contexts / 4,253 item definitions / zero errors.
- [x] Cumulative delivery guard: reject optimization mode, stage output and QA until all checks pass; validate SHA256/SHA1/CRC and atlas; no-clobber hardlink commit, QA last. 16 synthetic cases including failed second link rollback and collisions preserving existing files. Not crash-atomic across two names; consumer must require matching QA. Windows NTFS validation pending; fail closed on unsupported filesystem.
- [x] References: https://media.gdcvault.com/gdc2026/Slides/Juckett_Ryan_HowWeDrawA3DSpriteWorldTheStylizedArtOfNeversEnd.pdf (linework and shading); https://www.gdcvault.com/play/1022031/ (art-directed 2D-to-3D); Java 26.4 effective local model definitions. No copied source art.
- [ ] Actual client icon appearance, hold orientation, dynamic dye use and Windows delivery. Do not change dyed equipment or add client downloads until separately validated. Reconsider only if runtime evidence identifies a defect.
- [x] Fresh Linux v02-v33 cumulative entry point PASS: all 12,574 decoded entries exactly equal independent v33 incremental; all 16 canonical pigment PNGs byte-identical; atlas zero, delivery guard active. Prior v32 original flower RGBA all 14 exact across OS; PNG encoding differs. No client FPS/TPS or visual certification claimed.


## v34 - CEL LUMEN + seat state preflight (26 Dec)
- [x] Dedicated 8 original lighting textures: four native torches including redstone lit/unlit, warm/soul lantern block atlas and inventory icon. v07 generic pass replaced only these textures. Six static 64x64 and two 64x192 (three frames, native frametime 8), exact logical alpha at 4x and unchanged UV, 38 effective model/item/blockstate definitions; metal and chain stationary, only glass-core artwork varies. No native RGB source included, no physical emission or light-level changes, no custom furniture references.
- [x] Art references: https://www.unrealengine.com/tech-blog/creating-the-illustrative-look-of-season-using-unreal-engine (separate illustrative albedo and shadow palette); https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals (cel surface vs halo). Only principles adapted into original art; no shaders touched.
- [x] Read-only exact seat-manifest preflight for final Sponge v2 snapshots. 22 synthetic CLI tests, 8/8 simulated outer corner mismatches, actual v31 converter integration and 120,000-seat synthetic bound. Explicit absolute minimum origin per disjoint tile, exact carrier and four properties, conservative absent/unknown states and optional clearance. Default redacted; no private world data or writes. It does not certify capacity, routes or runtime. References: https://github.com/SpongePowered/Schematic-Specification/blob/master/versions/schematic-2.md ; https://github.com/EngineHub/WorldEdit/blob/version/7.4.x/worldedit-core/src/main/java/com/sk89q/worldedit/extent/clipboard/io/sponge/SpongeSchematicV2Writer.java .
- [ ] Candles and full-block lamps deliberately excluded; reconsider with separate UV/emission/atlas validation. Real client appearance, animated lantern frames and wall-torch display remain pending; do not infer RGB lighting or modify maps.
- [x] Fresh Linux v02-v34 complete source entry point PASS; 12,574 decoded entries exactly identical to independent v34 incremental, 9 changes vs v33 (12,565 unchanged), 8 exact original Lumen PNGs and all 16 previous Pigment PNGs retained. Universal atlas 8,316 model contexts / 4,253 item definitions / zero errors, protected delivery guard active. Runtime appearance and Windows still pending.


## v35 - CEL EVERYDAY + art coverage and effective dependency guard (26 Dec)
- [x] Actual v34 checklist follow-up and prioritized family: audited 4,010 native PNG paths; 3,078 RGBA modified, 327 dedicated, 51 targeted finishes. 1,322 native block textures present, 717 originally opaque remain opaque and no aspect ratio changes. 35 historical alpha differences all in water/vegetation/crops; eight require visual review. See v35/audit/historical-v34 for the 06 CET addendum.
- [x] 13 original 64-px everyday and fictional crafting icons (three bucket variants, lead/saddle, flint and steel, two separate flask silhouettes, materials and string). Native single-layer generated models and effective direct model texture uniqueness verified; lead previous bbox and native head transform retained. Binary connected alpha and 16-px variants all distinct. Models, states, tints, atlas, behavior and worlds unchanged.
- [x] Incremental PASS: 12,574 total entries, 14 changes including pack description, 12,560 intact. Actual atlas 8,316 model contexts / 4,253 item definitions / zero errors. Effective dependency guard extends atlas validation to every resolved custom binding, including parent/alias, sprite objects and nested item definitions. 13 target textures, zero dependencies, six synthetic tests PASS. Final cumulative builder fails closed if a target is referenced indirectly by a custom model.
- [x] Reusable audit for v34/v35: 17 tests, historical report reproduced; 340 dedicated (+13), 51 targeted finishes, 444 creature pipeline, 2,123 general, 120 provenance unassigned. 3,078 modified RGBA, 932 fallback (including protected GUI), 13 exact overlay PNGs. Coverage is not aesthetic quality or number of catalogue items. Alpha regression exact except pack hash; no proof of geometry/collision.
- [x] References: https://www.unrealengine.com/tech-blog/explore-engarde-seventeenth-century-action-packed-ue4-student-game (coherent silhouettes and material specificity); https://media.gdcvault.com/gdc2026/Slides/SethRosen_PresentationGDC2026_PacificDrive_UnderTheHood_Slides_v2.pdf (inventory visual hierarchy). Original art only; no loot/gamification or copied models.
- [ ] Actual client inventory, lead head/hand alignment and Windows delivery. Do not iterate merely for a numeric coverage goal. Two remaining culinary candidates from this narrow audit do not justify an independent release. Evaluate fresh family on actual usefulness and references.
- [x] Fresh Linux v02-v35 cumulative entry point PASS; all 12,574 decoded entries exact against independent incremental, 13 canonical icons byte-identical; 14 changes vs v34 and no effective custom target dependencies, atlas zero, delivery guard active. Coverage fresh matches incremental metrics; runtime and Windows remain pending.


## v36 - CEL CANOPY + native block dependency and RGB/alpha audit (26 Dec)
- [x] 14 original opaque 64x64 foliage RGB mosaics for native tree/cube leaves (separate botanical silhouettes and palettes), periodically painted across tile edges and checked in 3x3 tiling. Seven grayscale neutral for native tinted species, seven intrinsic colors; visible luma within ±20% of v35. Local native 16px alpha nearest to 64 and exact previous alpha, all dark_cutout metadata bytes retained. 44 effective native definitions, no native model/state/tint/particles/shaders/light changes. Native RGB/alpha not distributed; public RGB preview only, simulated constant item tint is not gameplay. Exclude bamboo cross; do not substitute custom hedge or tree furniture.
- [x] Incremental PASS 12,574 total, 15 changes including description and 12,559 intact. Original RGB visible pixels 14/14 exact with local alpha 14/14. Dependency guard now accepts item/block native exact paths: 8 synthetic tests and prior v35 regression PASS; 14 targets, zero inherited custom references, global atlas 8,316 contexts/4,253 item definitions with zero errors.
- [x] Coverage audit v34/v35/v36 explicit: 14 coverage tests + 6 alpha + 8 dependency, previous two reports reproduced, dedicated art 354 (+14), targeted finish 51, general 2,109, creature 444, unknown 120. 3,078 modified RGBA / 932 fallback unchanged. 1,322 native blocks present, all 717 opaque intact, 605 alpha textures, 570 exact nearest, 35 historical mask differences unchanged, zero aspect changes. Canonical opaque RGB and local alpha are evaluated separately; no false full-RGBA-overlay equality claim.
- [x] Sources: https://feedback.minecraft.net/hc/en-us/articles/48913133328013-Minecraft-Java-Edition-26-3 (three poplar colors and distinct particles); https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-5 (native foliage colors and particles); https://www.unrealengine.com/blog/new-release-stylized-demo (illustrated foliage silhouettes and layering). Adapt principles only, no retro film noise or art copying.
- [ ] Actual city trees in client, biome color variants, mipmaps, performance and Windows validation. No map changes, no physics modification, no claims of live FPS or geometry. Reconsider additional plants only with new evidence and utility.
- [x] Fresh Linux v02-v36 source entry point PASS; 12,574 decoded entries exact against independent incremental, 15 changes vs v35, 14 canonical visible RGB + local alpha exact; no native alpha distributed. Effective dependencies zero, atlas zero, delivery guard active; fresh coverage metrics exact. Windows and live client appearance pending.

## v37 - CEL BARK (26 Dec)
- [x] Prior v36 normal-world actual client reload confirmed, 4 block-atlas mip levels, no associated shader/atlas errors; visual appearance remains separate from log checks.
- [x] 20 original opaque 64x64 bark and cut-grain textures, ten species. Compared repeated 3x3 bark and cut grain; variable scar, plate, fiber and scale profiles, distinct botanical palettes; neutral visual readability and existing luma within 24%. Native alpha, axis variants and 77 exact model/state/item/parent definitions maintained, including cherry UV-locked axes; no altered wood planks, stripped woods, campfire, custom objects or worlds.
- [x] Incremental 12,574 resources, 21 changed including description, 12,553 untouched; all 20 original PNGs exact. No overlap with earlier directed-art evidence, verified using v36 coverage audit. Effective custom dependency guard: 8,316 contexts / 4,253 item definitions, zero errors and zero target references.
- [x] Sources: https://www.minecraft.net/en-us/article/minecraft-java-edition-26-3 ; https://www.minecraft.net/ko-kr/article/block-week-birch-wood ; https://www.unrealengine.com/blog/new-release-stylized-demo . Adapt differentiation and broad painted planes, not source textures or rough paper noise.
- [ ] Actual client tree appearance, horizontal logs, species and read-distance. No live pack changes while the player is building.
- [x] Fresh Linux v02-v37 cumulative rebuild PASS; all 12,574 decoded entries identical to independently patched v36, 20/20 canonical PNGs exact, global dependency and atlas guard zero. Original output filename label corrected without changing ZIP bytes; actual pack metadata identifies v37.

## v38 - CEL NAVIGATOR (26 Dec)
- [x] Two new original navigation instruments: silver and slate enamel compass; graphite and cyan recovery compass. 32 directed states each, 64 unique 64-px PNGs; stable connected binary alpha and native bounding envelopes, no fake N cardinal labels. Original pointer follows native 00 down, 08 left, 16 up, 24 right. Measured visible foreground angular error max 9.03 degrees at 64px and 12.53 at 16px, at least four colored front pixels per 16px sampled frame. Contrast and eight compass directions visually reviewed, not actual in-game orientation certification.
- [x] References: https://www.minecraft.net/en-us/article/taking-inventory--compass ; https://www.minecraft.net/en-us/article/taking-inventory--recovery-compass ; https://feedback.minecraft.net/hc/en-us/articles/32385811139085-Minecraft-Java-Edition-1-21-4-The-Garden-Awakens (native range dispatch); preserve game target meaning. No native artwork distributed. Dynamic clock and map content not modified.
- [ ] Actual in-game compass and lodestone tracking, recovery compass direction, rendering at varied GUI scales. No gameplay or world changes.
- [x] Incremental PASS: 12,574 entries, 65 changes incl pack description, 12,509 untouched; 67 native definitions exact (64 generated models, two item selectors and inherited generated parent). Native measured orientation max deviation 11.25°; original foreground direction tests max 9.021° at 64px and 12.523° at 16px. 9 regression methods PASS incl opposite phase and mirror rejected, static silhouette, 64 canonical PNGs, nested selectors and alpha checks. Zero overlap with earlier directed art. Global atlas 8,316 contexts / 4,253 item definitions, zero errors and zero custom effective target dependencies.
- [x] Fresh Linux v02-v38 cumulative rebuild PASS; all 12,574 decoded entries identical to independently reconstructed public v37 source then patched, 64 canonical PNGs byte-identical; global atlas/dependency guard zero. Original v37 bark retained. New world and actual server not modified.

## v39 - CEL HOROLOGE (26 Dec)
- [x] Actual normal-world v36 server still active, latest log 12:35 CET; no live pack work. v37 and v38 remain manual pending.
- [x] One original bronze/enamel clock instrument, 64 distinct celestial states, fixed binary-alpha envelope, clean complementary sun/moon and twilight colors. Measured the native 26.4 UTC-independent day cycle locally (00 noon, 16 sunset, 32 midnight, 48 sunrise); no world-time or clock behavior changes. Distinct from v38 compass design. Native selector unchanged: Overworld daytime (64 scale and 65 wrap entries), random fallback outside Overworld. No native image data redistributed.
- [x] References: https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-4 ; https://www.minecraft.net/en-us/article/minecraft-java-edition-26-1 ; actual 26.4 local client. 256 semantic visibility/phase checks across 64px and 16px, 7 tests PASS including mirrored, inverted, stationary and missing-disc regressions. Visual preview inspected at both sizes. 66 effective native definitions exact; all 64 canonical original PNGs exact. Independent incremental 12,574 resources, 65 changed including description, remaining 12,509 identical. Global atlas 8,316 contexts/4,253 item definitions: zero errors and zero effective custom dependencies.
- [ ] Actual client clock phase/color, GUI scales and fallback behavior; actual runtime v36 not visually certified. Maps, custom furnishing geometry and building assets unchanged.
- [x] Fresh Linux v02-v39 cumulative build PASS; all 12,574 decoded ZIP entries exactly match independent v38-to-v39 incremental, 64 canonical clock PNGs byte-identical. v37 and v38 original 84 PNGs retained; no earlier original overlay contained clock frames. All prior art and model semantics preserved in incremental diff. Runtime and Windows installation pending.

## v40 - CEL TRANSIT (26 Dec)
- [x] Actual normal-world v36 server still active, latest log 13:36 CET; pack hash exact, 11 region files. User building streets/municipal area; don't change construction materials or restart remotely. v37-v39 remain pending manual installation.
- [x] Eight original 64px railway material RGB designs: steel and timber straight/curve, bronze/gold powered on/off, cyan detector on/off and magenta activator on/off. Readable state contrast at 16px, same rail heads across powered states; straight/curve boundary rail heads exact in original art. Local composited visual checked on straight/curve repeat and all state variants; public preview uses independent analytic illustrative masks, not native data. Preserve exact local native/old alpha (8/8), no native alpha distributed, UV/geometry/item models/state rotations/slope definitions unchanged. All 38 effective native definitions exact. No light, vehicle physics or mechanics change.
- [x] References: https://www.minecraft.net/en-us/article/taking-inventory--rails ; https://www.minecraft.net/en-us/article/taking-inventory--minecart ; actual local Java 26.4 models. 7 regression tests including swapped power, fixed head change, bad curve join, missing state, alpha alteration, canonical art. 12,574 resources incremental, 9 changes with metadata, 12,565 exact. Global atlas 8,316 contexts/4,253 item definitions: zero errors and zero effective custom dependencies. No previous directed rail artwork replaced.
- [ ] Actual client rails, rotations, slopes, inventory and powered states. Do not equate illustrative preview with game capture or certify performance without measurement.
- [x] Fresh Linux v02-v40 cumulative entry point PASS; all 12,574 decoded ZIP entries exactly match independent v39-to-v40 incremental. All eight original RGB + local native alpha exact; no native alpha distributed. All previous v37-v39 canonical 148 PNGs retained; effective dependency and atlas guard zero. Runtime and Windows installation pending.

## v41 - CEL FAIENCE (26 Dec)
- [x] Actual normal-world v36 server stopped manually at 16:46; last check 17:45 v36 current, same 11 region files. User asked cumulative launcher at16:45; v40 command delivered but not yet used. Do not start/stop or edit live world, retain current building palette.
- [x] Sixteen original opaque 64px decorative glazed terracotta designs: 15 modular four-rotation medallions with nine distinct shape families and individual palettes, plus original magenta upward arrow. Yellow sun and magenta wayfinding semantic identity kept. Exact matching interior and outer 2x2 edges incl rotations. No replacement of chosen quartz, diorite, wood, glass, asphalt, ordinary terracotta or custom materials. Luma 1.001–1.224 of previous v40. 50 effective native models/states/item definitions unchanged, including four rotations and template UVs. Local vanilla arrow outline spans measured, new arrow direction tested at 64/16px; no native pixels copied/distributed. Preview original art, not runtime.
- [x] References: https://www.minecraft.net/en-us/article/block-week-glazed-terracotta ; https://www.minecraft.net/en-us/article/build-with-it--terracotta- ; local exact 26.4 model definitions. Eight tests PASS (wrong arrow direction, broken seam, rotationally invariant tile, distinct canonical art), 12,574 resources incremental, 17 changes including description and 12,557 untouched, atlas 8,316 contexts/4,253 item definitions with zero errors/zero effective custom dependencies. Earlier directed artwork overlap zero.
- [ ] Actual in-game orientations, appearance and floor/wall assembly. No runtime FPS/TPS inference.
- [x] Fresh Linux v02-v41 cumulative entry point PASS; all 12,574 decoded ZIP entries exactly match independent v40-to-v41 incremental, all 16 canonical original tiles exact. 148 earlier original PNGs plus 8 canonical rail RGB/native alpha retained. Runtime and Windows installation pending.

## v42 - CEL WAX (26 Dec)
- [x] 17 candle colors: 34 block textures (lit/unlit), 17 original illustrated item icons, all 64px. Authored wax palettes, tapered highlights, graphic cel shadows and lit crown warmth. All 34 block alpha masks generated analytically from UV rectangles and verified exact against authorized local native/old textures. No native pixel data distributed; item silhouettes original.
- [x] Preserve all 243 effective native candle/cake/item/blockstate definitions, native particle flame, number of candles, lighting semantics, no world changes. Art preview is an atlas illustration, not gameplay. Six art regression tests PASS; 51 distinct canonical PNGs, 52 changed entries incl pack description, all other decoded resources unchanged. Atlas and custom dependency audit zero.
- [x] References: https://feedback.minecraft.net/hc/en-us/articles/4402626897165-Minecraft-Caves-Cliffs-Part-1-1-17-Java ; https://www.minecraft.net/tr-tr/article/taking-inventory--candle ; https://www.arcsystemworks.com/guilty-gear-xrd-revelator-available-today-on-steam/ ; locally installed native 26.4 definitions.
- [ ] Runtime Minecraft inventory, candle clusters and cake lit/unlit appearance pending.
- [x] Fresh Linux v02-v42 cumulative build PASS; all 12,574 decoded entries exactly match independent v41-to-v42 incremental. Canonical 51 candle PNGs byte-identical; previous artwork retained.

## v43 - CEL AURA (26 Dec)
- [x] Actual v42 private server reached Done and exact catalogue-compatibility module; visual QA of individual candle variants still pending. No runtime artwork certification or FPS data. Do not start/stop the live server or overwrite worlds.
- [x] Reconsider v34's deferred full-block lamps after separate native UV/emission/atlas review: eleven original 64px textures (three froglights top/side, redstone off/on, glowstone, shroomlight, five-frame sea lantern). No prior directed ZIP artwork overlaps. Graphic facets, clear silhouettes, distinct hues, preserved outer rims on lamp states and stationary sea-lantern casing. No change to existing custom luminaires, actual light levels, models or block states. Preview original art, not runtime.
- [x] Seven regression tests passed: canonical decoded RGB, shape, opacity, 16px coverage, animation, off/on casing, orientation and no overwrite. Native alpha is opaque; actual local 26.4 definitions are authoritative. References: https://www.minecraft.net/es-es/article/block-month--froglight ; https://www.minecraft.net/en-us/article/block-week-redstone-lamp ; https://www.minecraft.net/ko-kr/article/block-week-sea-lantern ; https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals .
- [ ] In-game state switching, animation and appearance under game lighting, no physical color emission claim.
- [x] Incremental PASS: 12,574 resources, 12 modified including pack description, 12,562 unchanged; all 27 effective native definitions unchanged; 11 exact opaque surfaces and native sea-lantern frametime 5 retained. Global atlas 8,316 model contexts / 4,253 item definitions: zero errors and zero effective custom dependencies.
- [x] Fresh Linux v02-v43 cumulative build PASS; all 12,574 decoded entries exactly identical to independent v42-to-v43 incremental, all 11 original PNGs byte-identical. v37-v42 canonical artwork and native alpha guard PASS. Runtime visual and Windows delivery still pending.

## CityWorks architectural preflight v01 (26 Dec; system tooling, art pack remains v43)
- [x] New standard-library Python read-only plan and declared-floor audit, 21 synthetic tests. Real saved-floor regression: 366 missing support cells and 112 straight open drop edges before, zero after the correction simulation; intentional atrium/lift voids preserved. Default output aggregates; no private snapshot or coordinates distributed.
- [x] 674 planned pane states lacked explicit cardinal connections; active CityWorks bytecode confirms setBlockData(newData,false). Require explicit cardinal state and verify reciprocal known-neighbor connections. Unknown shape or unsupported geometry returns REVIEW. References: https://jd.papermc.io/paper/26.4/org/bukkit/block/Block.html ; https://jd.papermc.io/paper/26.4/org/bukkit/block/data/MultipleFacing.html .
- [ ] Keep local preflight and in-game inspection separate; no claim of all collision shapes, jumping, accessibility, runtime movement, or actual lighting. No plugin/pack change, no server restart.

## v44 - CEL CIRCUIT (27 Dec)
- [x] Reconsider copper bulb subsystem as a distinct family after v43's full-block lighting: original 64px chamfered copper/patina housing, optical cel facets and independent red crystal indicator in 16 textures. Four oxidation stages, lit/unlit and powered/unpowered. Source: https://www.minecraft.net/en-us/article/minecraft-java-edition-1-20-3 and actual local Java 26.4 blockstate/model definitions.
- [x] Seven regression tests: state separation, frame stability, monotonic optical luminance by oxidation, canonical PNGs, opacity, 16px distinction. All eight waxed/unwaxed blockstates with four variants give 32 exact native dispatches. Native model/item/blockstate definitions unchanged (32), no mechanic or light level change. Incremental: 17 entries changed including metadata, 12,557 other resources unchanged, 12,574 total. Atlas: zero errors and zero effective custom dependencies.
- [ ] Runtime Minecraft visual and screen-space state identification under game lighting, no actual FPS/TPS inference. No changes to player constructions or worlds.
- [x] Fresh Linux v02-v44 cumulative build PASS; all 12,574 decoded entries exactly identical to independent v43-to-v44 incremental; all 16 canonical original textures exact. v37-v43 canonical artwork, native alpha and sea animation guard PASS. CityWorks preflight v01 tool retained; its 21 regression tests pass. Pending verification on Windows/live client.
