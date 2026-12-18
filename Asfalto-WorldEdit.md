# NekoMC · Asfalto portuario

Asfalto gris grafito de bloque completo. Reutiliza únicamente el estado doble de la losa de roble petrificado. Las losas simples y la madera normal conservan sus modelos. No añade entidades ni reemplaza muebles. El pack es acumulativo sobre Cocina.

En WorldEdit, selecciona una sola capa para el pavimento:

```
//set minecraft:petrified_oak_slab[type=double,waterlogged=false]
```

Para transformar el material viejo sin alterar otros bloques de la selección, usa `//replace` con el bloque anterior como filtro. `//undo` deshace la última operación de WorldEdit. Los jugadores visualizan el asfalto con el pack del servidor.

Para instalar, para Paper tú mismo y ejecuta `Instalar-Asfalto.ps1`. No arranca ni para Paper, no toca el mundo ni cambia plugins, y guarda copia de `server.properties`. `-Comprobar` verifica la descarga sin cambiar la configuración.
