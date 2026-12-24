# CEL TURBO v11
Sistema servidor-only para moto Centella MX y tres familias de deportivos. Mantén W y pulsa F (acción de cambio de mano que se cancela solo para el conductor de vehículos soportados). No se exige instalar un cliente modificado. E abre el inventario; es posible reasignar las teclas manualmente en las opciones del cliente, pero F es la configuración predeterminada recomendada.
- Centella MX: 11,8 → 24,8 bloques/s, aproximadamente 89 km/h de escala de juego a 20 TPS.
- Vórtice X: 16,4 → 23,6; Kairo RS: 14,4 → 22,4; Trueno GT: 12,4 → 20,4.
- Impulso 60 ticks, recarga 100 ticks, freno/S/Espacio y soltar W cancelan; no saltos ni impulso vertical. Barrido de colisión existente, máximo siete pasos. Estado no persistente, cooldown conservado al desmontar dentro de la vida del vehículo cargado.
- Pruebas Java: ProbeTransport (13 familias) y ProbeTurbo (pulso, frenado temprano, marcha atrás, límites y barrido). Compilación contra Paper 26.4. No probado aún en sesión Minecraft real.

Compilar desde este directorio con Java 25 y una instalación local de Paper 26.4: 
python Construir-Turbo.py --base ../foundation/NekoMCCatalog-CleanFoundation-LAB.jar --paper RUTA/Paper --jdk RUTA/JDK25 --output NekoMCCatalog-Turbo-v11-LAB.jar --qa QA-local.json

Usar el pack gráfico CEL ARMORY v10 generado por ../Construir-Anime.py. No se modifica mundo ni se instala automáticamente ninguna dependencia externa. En el laboratorio detenido, sustituir únicamente NekoMCCatalog.jar con copia de seguridad; reinicio manual del administrador. JAR propio, sin Paper ni Minecraft empaquetados.
