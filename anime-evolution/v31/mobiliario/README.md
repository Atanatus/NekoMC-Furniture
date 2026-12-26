# NekoMC Stadium Assets R02

An additive source module for Java 26.4 / NekoMC v30. Fourteen original interior furniture models and nine modular stadium seat-row shells (three color families, six/eight/ten seats), 28 original textures, two namespace-only overlays, catalog additions and synthetic geometry previews. No native Minecraft assets, previous catalog, compiled plugin, configuration of a real server, or world layouts are distributed.

## Rebuild locally

Python 3 with Pillow 12.3.0. Provide your own compatible resource pack zip, authorized Minecraft 26.4 client jar (read only), and the compatible 513-ID NekoMC catalog as TSV or a local JAR containing `catalog.tsv`. All filenames below are examples; outputs must be fresh directories. The scripts do not install or launch anything.

```sh
python -m pip install -r requirements.txt
python build_stadium_rows.py --out build/rows --base local/base.zip --native local/client.jar
python build_stadium_interior.py --out build/interior --base local/base.zip --native local/client.jar --catalog local/catalog.tsv
```

The `--expected-catalog-sha256` option pins your local catalog input explicitly. The interior builder produces a 527-row source TSV and the 14-row fragment, preserving the original 513 rows byte-for-byte; it does not compile or patch a plugin. Both builders generate their own overlay and a local combined test pack. Compare overlay hashes against `QA-Public.json`. These overlays are disjoint, additive (`assets/nekomc/` only) and can be merged together after checking that neither overlaps the base. Both builders guard the local base against namespace conflicts, compare every prior entry, validate geometry/model references, and check the native atlas contract. The seat generator additionally validates the native stair variants and substrate shape. The local base inputs/results generated for validation are intentionally not bundled.

## Usage and limitations

See the two contract JSONs for model IDs, bounds, orientation, transforms, and carrier. Interior models are floor-mounted catalogue furniture; `minecraft:paper` with `nekomc:furniture/<id>`. A compatible runtime catalogue must load the appended TSV. The planned rectangles are conservative access footprints, not a proof of runtime physical collision. Medical, sanitary, retail, operations and press equipment is visual-only by this module; it adds no live CCTV, plumbing, purchases or medical simulation.

Seat row shells use one display per contiguous six/eight/ten structural stair seats. Their local front is -Z, scale X=N, midpoint origin, transform NONE. They retain the original structural stair below, do not replace native states and add no collider. Optional render should remain OFF by default; only nearby bounded sectors should be rendered. The separate runtime implements lifecycle if supported. The private integration installed 651 furniture pieces and 371 lights, and a limited trial spawned 13 row displays; row display mode was subsequently OFF. These are placement and render counts, not validation of interactions or general performance. The included previews are synthetic model geometry, not client screenshots. This package alone does not provide stadium construction, plugins, gameplay or server delivery.
