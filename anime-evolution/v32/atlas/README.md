# Verificar atlas de modelos NekoMC
Verificador offline de sólo lectura, biblioteca estándar Python 3.10+. No arranca Minecraft, no extrae JAR/ZIP, no escribe pack ni mundo. Requiere el JAR cliente legal local; no se distribuye.
```
python -B Verificar-Atlas.py --pack <resource-pack.zip> --client <client-26.4.jar>
python -B -m unittest -v test_atlas
```
Salida JSON a stdout. Exit 0: ningún hallazgo; 1: hallazgos; 2: entrada inválida u override no evaluable. El builder debe bloquear ante cualquier código distinto de 0, no interpretar sólo el stdout. No usar el JSON como garantía de render real.

## Contrato
- Todos los modelos bajo assets/nekomc/models, incluidas rutas block, item y mesh. Todas las definiciones assets/nekomc/items (model, empty, composite, condition, select, range_dispatch); los modelos linkeados se auditan además en contexto ítem.
- Parent y texturas se resuelven desde pack primero y cliente después; se comprueban bindings efectivos, referencias de caras, alias transitivos y ciclos, particle para elementos, layer0 para builtin/generated. Particle heredado válido. No exige particle en ítem generado sin elementos.
- Atlas oficiales blocks/items leídos directamente del JAR; directory y single, paletted_permutations con insumos existentes. El contexto bloque físico usa blocks, ítem admite ambos (modelo de bloque puede mostrarse como ítem); generated admite ambos. Si existe atlas explícito se restringe. Se verifica PNG por existencia y firma, no decodificación completa.
- No se infieren nuevos atlas: cualquier JSON atlas del pack o fuente oficial desconocida detiene la auditoría. IDs inválidos, parents/aliases ausentes o ciclos son hallazgos. No se admiten ZIP duplicados. Límite recurso individual 8 MiB y profundidad 64.
- Los hallazgos se deduplican por modelo, código y referencia final, evitando multiplicar las texturas compartidas por caras/particle. Los contextos de modelo incluyen el mismo modelo como recurso y como ítem vinculado, por eso no equivalen a recuento de ficheros.

## Límites
Verificado con cliente local 26.4; otro JAR no implica compatibilidad certificada. No evalúa shaders, geometría UV, transparencia, animaciones, mips, efectos visuales, autenticidad del PNG más allá de firma, rendimiento ni reemplazos de modelos nativos no vinculados. Definiciones de ítems ajenas al namespace no se auditan. Los nuevos tipos de definición propios no soportados bloquean. Es una barrera estática contra regresiones de atlas, no reemplaza cliente.

## QA
16 pruebas sintéticas; reconstrucciones reales: R02 detecta 3 referencias únicas fuera de atlas; R03 y v31 fresco, cero hallazgos con los mismos 8316 contextos y 4253 definiciones. Ninguna modificación a pack/mundo. La corrección visual permanece pendiente de comprobación en cliente.
