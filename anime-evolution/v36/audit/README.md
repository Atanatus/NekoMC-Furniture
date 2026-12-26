# Auditoría de cobertura artística v34/v35/v36 (sólo lectura)
Python + Pillow (dependencia ya usada por los builders). No importa ni ejecuta los generadores, no reconstruye ni modifica pack/mundo. Requiere cliente legal local 26.4 SHA1 4c2bf9e253762186ec9d85a4583ace96caa2a82e y el pack v34/v35/v36 exacto indicado en QA-vXX.json. La salida JSON va a stdout. Opcionalmente --expected-pack-sha256 permite un hash de la misma versión previamente verificado externamente; exige metadatos exactos de esa versión y etiqueta la evidencia como externa. No amplía el mapa a versiones futuras ni certifica una reconstrucción por sí solo.
```
python -B Auditar-Cobertura-Arte.py --version 36 --client <client.jar> --pack <verified-v34.zip> --source <source-root>
python -B -m unittest -v test_cobertura test_alfa_bloques
```

## Medición
Inventario por rutas PNG nativas únicas, separa equipment de entity. No cuenta aliases/custom de NekoMC, ni meta/modelos como arte. Reporta también grupos de bytes nativos idénticos (no equivalen a ítems jugables). Cada ruta oficial distinta cuenta como recurso lógico, aunque su contenido sea compartido: no se presume que su función es igual. Deduplicación de evidencia por ruta, no sumar v08 y v21 dos veces.
Cuatro estados mutuamente excluyentes: ausente (fallback), presente bytes idénticos, presente RGBA idéntico con codificación distinta, presente RGBA/dimensiones modificados. Cambio de codificación no es arte. Para el contenido modificado: arte dirigido, acabado UV dirigido, corrección orientación, v07 pipeline general sin evidencia posterior, v07 familia UV criatura y desconocido. Las dos categorías de v07 son evidencia de alcance de pipeline, no atribución de cada píxel a un artista; pueden incluir trabajos anteriores. No se afirma que toda textura de categoría desconocida carezca de arte.
- v08 y v10: matrices de constantes literales en fuente, QA de etapa, ruta exacta existente y píxel final distinto; no equivalencia de un original aislado si no existe.
- v14/v16/v18/v19/v21/v23/v24: IDs/rutas exactos de QA por etapa, ruta existente, final modificado. v14 y equipment v10 se clasifican como acabados UV; v21 es orientación/acabado, no nuevo dibujo. No equivale por sí solo a certificar todos los píxeles de la etapa.
- v27/28/29/30/32/33/34 y (sólo --version 35) v35: original overlay exacto, nombre nativo exacto e igualdad RGBA con pack final; distinto encoding no es fallo. v25/26/31: custom/aliases/bindings, no PNG nativos dedicados acreditados por estos módulos.
- v07: loops block/item/particle y lista especie/familia estática, confrontados con recursos finales. Otras modificaciones de origen no verificable quedan unknown.
- Las prioridades son hipótesis funcionales, no ranking por porcentaje. Filtro mínimo: sin evidencia dirigida, sin animación PNG, ítem native model simple, sin tints, layer0 exclusivo del nombre del recurso, parent generated. No inferir que el icono aislado sea totalmente independiente: referencias cruzadas y pruebas UV/ingame adicionales son necesarias.

## Hallazgos v34
4.010 rutas PNG (3.864 grupos por contenido binario). 3.078 RGBA modificadas, 0 idénticas, 932 ausentes/fallback. De las modificadas, 327 dirigidas, 51 acabados UV, 444 criaturas v07 (pintura/UV por familias), 2.136 en pipeline general, 120 origen no probado. 36 rutas con doble evidencia v08/v21 se cuentan una vez. Los 125 overlays de v27/28/29/30/32/33/34 coinciden RGBA (algunos bytes idénticos), no incluyen recursos nativos distribuidos aquí.
Las ausencias no son defectos automáticamente: UI nativa, colormaps, fuentes, máscaras/tintes y trim pueden estar protegidos. Los 90 iconos custom de menú v09 no son PNG GUI nativos. No hay certificación de apariencia real ni obligación de repintar el HUD.

## Próximas direcciones
1. Accesorios urbanos de uso cotidiano: cubos, correa, silla de montar, encendedor. 6 candidatos concretos del filtro, buena relación con el mundo urbano. Preferencia por cubos y correa, simplificar lectura a 16 px.
2. Materiales/taller y brebajes ficticios: botella vacía, botella de experiencia, cuerda, slime, ingredientes de fantasía. 7 candidatos, no rediseñar pociones multicapa/tinte ni presentar medicina funcional real.
3. Alimentos/menaje: cake y sugar quedan como dos candidatos conservadores del grupo propuesto, después de las 39 ilustraciones de despensa/bistro. Prioridad menor porque buena parte ya fue dirigida; comprobar referencias al bloque cake antes.
Preservar display, modelos, tintes, animaciones, huellas y UV. Probar silueta y jerarquía a escala 16 px; controlar colores por categoría, no introducir loot ni copiar arte externo. Continuar sólo con una dirección significativa, sin fabricar nuevo pack para una mera cifra.

## Control alfa de bloques (histórico intacto)

Auditar-Alfa-Bloques.py y test_alfa_bloques.py se incluyen sin modificar. El resultado previo v34 está en historical-v34 (717/717 opacos, 1322/1322 presentes, 0 cambios relación de aspecto; 35 diferencias de alfa no certifican geometría). Ejecutar con pines explícitos para cada pack:

```
python -B Auditar-Alfa-Bloques.py --client <client.jar> --pack <verified-pack.zip> --expected-client-sha1 <sha1> --expected-pack-sha256 <sha256>
```

La revisión histórica y el apéndice de checklist de 06 CET se conservan byte a byte; los nuevos resultados se guardan aparte.

## Resultado v35 incremental verificado
El inventario sigue siendo 4.010 recursos y 3.078 RGBA modificados: el aumento no es de cobertura técnica, sino de evidencia artística dirigida: 340 (+13), frente a 327 v34. Los 13 originales nuevos coinciden en bytes y RGBA; ninguna referencia del overlay sin probar. El resto del reparto es 51 acabado dirigido, 444 fauna v07, 2.123 pipeline general y 120 desconocidos. Las dos prioridades (utensilio urbano y alquimia ficticia) quedan cubiertas en el conjunto de candidatos previamente seleccionado. El filtro anterior deja sólo cake y sugar: no implica que deban ser la siguiente intervención.
La auditoría alfa v35 coincide con v34 salvo el hash del pack. 717 opacos intactos, 1322 presentes, 0 ratio cambiado. Conservar diferencia entre prueba de textura y geometría. Incluye 11 tests de cobertura (3 nuevos para overlay exacto/no nativo/alias/recodificación, overlay ausente y versión no soportada) y 6 alfa, todos PASS. El reporte v34 histórico no se ha modificado; regresiones independientes exactas. El pack fresco, si se audita, debe usar un hash externamente verificado de la misma versión. No se distribuye ningún recurso nativo ni pack de juego.

## CANOPY v36: evidencia por RGB visible y alfa nativo
El overlay original de CANOPY se compone exactamente de 14 PNG modo RGB 64×64 sin máscara de alfa nativa. Se comprueba cada ruta native block exacta, RGB de cada píxel con alfa mayor que cero (incluido alfa parcial), y máscara local nativa ampliada nearest exacta. La comparación no exige coincidencia RGB bajo píxel de alfa cero, pues no es visible; tampoco declara igualdad RGBA con overlay. Los targets incorrectos/no nativos o máscara diferente no son arte dirigido acreditado. Metadatos de pack, SHA y QA version=36 obligatorios para el modo v36; no se extiende a versiones futuras. Los informes v34 y v35 son históricos intactos.

El guard dependencies admite ahora rutas PNG nativas item y block (solo nombres exactos existentes, excluye alias custom); utiliza resolución de parents/alias y modelos vinculados del atlas v32. Importa `../../v32/atlas/Verificar-Atlas.py` en la distribución acumulada; el atlas duplicado de staging solo sirve a esta prueba aislada y no se incluye en fuente final. No sustituye una revisión de referencias de motor/modelos nativos o prueba en cliente.

## Resultado CANOPY v36 incremental
Pack verificado SHA256 1f480829a9947267865603413bbe6634918efbba3bbd75027867e479eab67e59, canonical RGB SHA256 f9e21421f66f9bdbff161a57d6575b4b183f82bc69e54d25bb46dcf181c23d24. Los 14 originales tienen igualdad RGB visible y alfa native-nearest exacta en final. 354 recursos dirigidos (+14), 51 acabados, 444 fauna, 2109 pipeline general, 120 origen no probado. Cambio técnico total 3078 RGBA, fallback 932. No se afirma identidad de PNG/RGBA con el overlay RGB. Prueba dependency de los 14, 8316 contextos, 4253 definiciones, cero atlas errors y cero deps custom; el test se ejecutó sobre base v35, no presupone render de hojas.
Alfa global v36 JSON idéntico v35 salvo pack SHA: 717 opacos intactos, 1322 entradas, 35 mask diffs históricos, cero cambio de relación de aspecto. 14 pruebas cobertura +6 alfa +8 dependency: 28/28 PASS. Regresiones v34/v35 exactas.
