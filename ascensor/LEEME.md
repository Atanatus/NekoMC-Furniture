# NekoMC Ascensor 1.0.0 · Paper 26.4

Ascensor de plataforma de 4 bloques de ancho por 6 de fondo, dos paradas, 4 bloques de recorrido. Mismo lado de salida. Funciona en el servidor sin instalar un mod de cliente ni cambiar el pack.

## Instalación
Con el Paper de NekoMC parado, desde la carpeta descomprimida:
```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\Instalar-Ascensor.ps1"
```
Arranca Paper en tu consola habitual.

## Colocación
- Elige la esquina de X y Z menores del rectángulo de la plataforma, con la **Y del bloque del suelo de la plataforma de abajo**, no la Y de los pies. Deja libre toda la columna desde Y hasta Y+7 inclusive. La plataforma ocupa un bloque y los huecos útiles tienen 3 de altura. La plataforma superior tiene el bloque del suelo en Y+4. **No tapes el recorrido con el techo:** solo abre el hueco; conserva el suelo de las recepciones alrededor.
- La puerta mira hacia `norte` (-Z), `sur` (+Z), `este` (+X) u `oeste` (-X). Norte/sur: planta 4 bloques de X y 6 de Z. Este/oeste: 6 de X y 4 de Z. Deja en ese lado la franja de puerta, inmediatamente fuera de la plataforma: 4 de ancho, 3 de alto y 1 de fondo en cada planta. Rodéala con paredes de tu material favorito (fuera del hueco protegido).
- Ejemplo de sintaxis, **no son las coordenadas del casino**: `/ascensor crear casino 120 62 -80 norte confirmar`. Créalo desde el juego como OP. Si el hueco o la puerta no están libres, indica el primer bloque ocupado sin tocarlo. No borra ningún techo ni pared automáticamente.
- Coloca un botón de Minecraft en la pared lateral junto a cada puerta, fuera del recorrido de la puerta, a 1–3 bloques por encima del Y de su suelo. Mirando al botón de abajo: `/ascensor boton casino 0`. Mirando al de arriba: `/ascensor boton casino 1`. No se usan radios para seleccionar el ascensor.
- Llama desde los botones; dentro, clic derecho al suelo con la mano vacía o `/ascensor ir`. La plataforma viaja aproximadamente 2,2 s a 20 TPS. Si alguien está en la puerta o estorba en el hueco, se espera a que se despeje. Suelo sólido de hierro al llegar, puertas sólidas de cristal tintado; durante el trayecto el suelo se ve animado y el servidor mueve a los pasajeros verticalmente. Puedes mirar alrededor, pero no caminar dentro durante el trayecto.

## Administración
- `/ascensor estado` muestra paradas y botones.
- `/ascensor boton casino quitar0` o `quitar1` libera un botón.
- `/ascensor revisar casino` revalida el hueco si algo lo ha alterado. No edites la caja con WorldEdit mientras el ascensor esté en uso.
- `/ascensor quitar casino confirmar` retira suelo y puertas gestionados. Hazlo con el hueco vacío y **cierra después el hueco con tu material** si no vas a instalar otra cosa.
- Plugin independiente: no modifica los otros JAR, el pack ni el mundo en la instalación. El mundo cambia al registrar y usar un ascensor, únicamente en las celdas que gestiona.
