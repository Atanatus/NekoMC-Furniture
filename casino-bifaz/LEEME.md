# NekoMC · Casino Bifaz

Un bloque sólido para muros de un bloque de grosor. Por la fachada: cerámica de grafito violáceo, estrías verticales continuas, sin dibujo de ladrillos. Por dentro: esmalte morado y una onda amarillo azafrán. En el canto, ambas mitades quedan separadas por un filete amarillo. Los dos acabados pertenecen al mismo bloque y giran juntos.

Con Paper apagado, extrae el ZIP en Descargas y ejecuta `Instalar-Casino-Bifaz.ps1`. Arranca desde tu PowerShell habitual. Se conserva el pack acumulado, incluido Acero de Feria y Mármol Eclipse. No se toca el mundo ni se instala un plugin nuevo.

Para probar desde WorldEdit, selecciona una pequeña pared de **un bloque de grosor**. Si la fachada mira al norte:

```
//set minecraft:magenta_glazed_terracotta[facing=north]
```

`facing` indica el lado exterior grafito. Para las demás fachadas cambia `north` a `south`, `east` o `west`. La cara interior morada quedará siempre en el lado opuesto. En esquinas el canto muestra las dos mitades. Puedes probar un bloque suelto con `/give @s minecraft:magenta_glazed_terracotta 64`; mira ambas caras antes de repetirlo. WorldEdit: `//undo` deshace la última prueba.

Se reutiliza un bloque de terracota vidriada que no apareció en el análisis de los chunks guardados; conserva su colisión nativa y su orientación.
