# NekoMC Ascensor 1.1.0

Actualización del plugin de Paper 26.4. No añade ni cambia el paquete de recursos. Mantiene el ascensor existente y sus botones anteriores. No modifica el mundo al instalar el JAR ni al consultar el hueco.

1. Apaga Paper con `stop`. Extrae el ZIP e instala con `Instalar-Ascensor.ps1`. Arranca desde tu PowerShell habitual.
2. En Minecraft, cerca del ascensor, escribe `/ascensor ampliar casino`. Esto comprueba el espacio **sin construir ni borrar bloques**. Si aparece un obstáculo, te indica su coordenada exacta.
3. Solo si está despejado: `/ascensor ampliar casino confirmar`. Se abre la tercera parada; se añade su puerta, pero no se corta el techo automáticamente. Los suelos quedan separados por cuatro bloques.
4. Sube a la plataforma y apunta a la cara interior de una pared, cerca de ti. Escribe `/ascensor tecla casino dentro 1`. Apunta a otro bloque y repite para **2** y **3**. Los números viajan con la plataforma y cualquiera puede hacer clic derecho sobre ellos para elegir destino. También puedes pulsarlos apuntando al número visible; para mover una tecla repite el comando apuntando al nuevo sitio.
5. Para poner un llamador exterior, ve a la planta correspondiente, apunta a una pared fuera de la cabina y usa `/ascensor tecla casino fuera 1`, `fuera 2` o `fuera 3`. Elige una posición a menos de 16 bloques de esa puerta, fuera del hueco. Los llamadores exteriores permanecen fijos.
6. Alternativa mientras colocas los números: desde la plataforma, `/ascensor ir 1`, `/ascensor ir 2` o `/ascensor ir 3`.

Numeración: **1 Parking · 2 Recepción · 3 Despacho**. Los botones de pared vanilla ya vinculados conservan su vínculo previo; las nuevas teclas numeradas y `/ascensor ir <n>` usan 1–3. Para quitar una tecla usa `/ascensor tecla casino quitardentro 1` o `/ascensor tecla casino quitarfuera 1`, cambiando el número según corresponda.

