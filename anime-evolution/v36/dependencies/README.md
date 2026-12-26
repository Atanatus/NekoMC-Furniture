# Effective custom dependency guard

This read-only companion to the v32 atlas verifier examines every resolved custom model binding, including parent inheritance, aliases, texture objects, and nested item definitions. A native item/block texture about to be redrawn must not appear in any of those effective bindings unless explicitly reviewed in a separate version. The original-only overlay is the exact target list, not a file-name guess. It rejects duplicate or non-native target paths. The verifier is loaded from the known cumulative source sibling `v32/atlas`; no external code is downloaded or run.

```sh
python -B v36/dependencies/Verificar-Dependencias.py --pack local.zip --client client.jar --overlay v36/CEL-CANOPY-v36-Original-RGB.zip
python -B v36/dependencies/test_dependencias.py
```

Return codes: 0 if global atlas and target dependencies both pass; 1 if findings require review; 2 on rejected input. The public cumulative builder now uses this companion for final atlas QA, with the existing v33 protected delivery guard. This tests static resource references, not geometry, client rendering or gameplay. Eight synthetic cases cover direct/inherited references, aliases, sprite objects, indirect custom item definitions, malformed target lists and existing atlas failures. No worlds, server state or resource images are written.

Extensión v36: también admite block PNG exactos. La ruta de importación acumulada se mantiene ../../v32/atlas/Verificar-Atlas.py; el fallback local ../atlas solamente permite pruebas de staging aislado. No empaquetar segunda copia del atlas. Preflight de 14 hojas nativas sobre base v35: 0 dependencias custom efectivas y 0 errores (8316 contextos, 4253 definiciones).
