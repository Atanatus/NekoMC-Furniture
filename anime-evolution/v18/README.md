# CEL BISTRO v18
22 nuevos iconos originales 64x64 para pescados crudos y asados, pollo, conejo, cordero, huevos de tres variantes, cuenco, cuatro guisos, miel y alga seca. Contorno, tres planos de color y siluetas legibles a 16px; no usa pixeles de Minecraft. Los modelos y definiciones originales se verifican pero no se modifican. En particular el modelo de bacalao conserva su transformacion de cabeza nativa. Junto con PANTRY v16 son 39 iconos culinarios originales.

Reconstruccion: usar Construir-Anime.py en la raiz del bundle y Java 26.4 local. Para el parche incremental, colocar v18 junto a v16 (reutiliza su clase Icon) y ejecutar build_v18.py con el pack v16, Minecraft.jar local, destino nuevo y --qa JSON; --preview optativo. No es un pack que deba instalar el jugador: el servidor sirve el ZIP compilado mediante su URL de recursos y SHA1. El pack generado no se redistribuye.

Preserva v17 colisiones, v15 Vida Urbana, CityWorks y el resto de arte. Prueba real de inventario y objetos en mano pendiente.
