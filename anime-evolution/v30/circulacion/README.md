# Exportar Circulación Sponge — v30

Small, offline adapter for **Sponge schematic v2**. It derives schematic walkability grids from actual stored block states and exports the exact JSON schema consumed by Verificar-Circulacion v29. The v29 graph verifier previously required manually supplied grids; this adapter gives a reproducible conservative starting point. It never writes to a world, schematic, server, catalog or plan. It does not import Minecraft, WorldEdit, NBT libraries or the previous verifier. Python 3.10+ standard library only.

## Use

Supply a `.schem` in Sponge v2 format and a separate JSON manifest of the intended floor slices and route requirements. Example (fictional local coordinates only):

```json
{
  "version": 1,
  "floors": [{"id":"entry", "feet_y":1, "headroom":2}],
  "links": [],
  "routes": [{"id":"entry-route", "from":["entry",0,0], "to":["entry",2,0], "width":1, "allow":[], "doors":"open"}]
}
```

All coordinates are local to the schematic's Width/Height/Length (0-based). The Offset tag is checked for its vector shape but never used for world positioning. `feet_y` identifies the lowest occupied body block; it must have a stored support block below and `headroom` (2–8 entire blocks) within the schematic. Multiple floors use distinct IDs and Y slices. Keep actual route/entrance coordinates private.

```powershell
python -B .\Exportar-Circulacion-Sponge.py <schematic.schem> <manifest.json>
python -B .\Exportar-Circulacion-Sponge.py <schematic.schem> <manifest.json> --redacted
```

The first command prints v29 JSON to stdout; the caller can redirect it to a new **private** file, check exit code 0, and run `python -B <path-to-v29>/Verificar-Circulacion.py <generated-grid.json>`. Do not treat successful export as a route pass. `--redacted` emits only aggregate classification counts and `GRID_ONLY`; it is not a v29 plan. Strict route/link details, width, direction, mode and endpoint validation happen in v29; the adapter simply copies the caller's explicit declarations. It never infers stairs, ramps, lifts, escalators or new vertical links.

## Conservative classification

` . ` means **known** walkable: a full block selected from a finite explicit stainless/static support whitelist, no states/properties unless explicitly listed, and all required body blocks exactly `minecraft:air`, `minecraft:cave_air` or `minecraft:void_air`. The list contains only selected ordinary full blocks (stone, concrete, planks, full glass, etc.). No heuristic name matches, no assumption custom names are solid, and no inference from a texture. `#` means known obstruction or missing support. `O` means unknown/blocked: any unknown block state in the support or body column, including doors even when their saved property says open, stairs, slabs, fences, fluids, custom blocks, decorative lights or unknown materials. These are never passable in v29, including when a route requests open doors. Review the real design separately; never change unknowns to walkable merely to pass. False negatives are intentional where a material's collision behaviour is not known.

A schematic with stored Entities, BlockEntities or legacy TileEntities entries is rejected entirely, since they may affect occupancy (empty lists or absent fields are accepted). Custom NekoMC ItemDisplays and collision entities that were not saved into the schematic cannot be detected, nor can furnishings added later. Actual game checks on generated/placed structures, vehicle/door/ramp functions, headroom and collision all remain necessary. The tool does not certify accessibility, fire safety or live player passage.

## Defensive reader

Strict root NBT compound, Version=2, positive short dimensions, volume <=2,000,000, each dimension <=512, valid typed palette and PaletteMax, unique palette indices, exactly volume canonical unsigned varints, Sponge indexing `x + z*Width + y*Width*Length`. Reject malformed/duplicate NBT keys, unknown tags, negative arrays, overlong or truncated varints, invalid palette refs, trailing raw NBT, truncated/concatenated/trailing gzip, excessive compressed or decompressed input and excessive recursion/tag counts. Input cap 8 MB (also applies to raw NBT), decompressed cap 32 MB, 200,000 tag/list/array element cap (byte array uses byte cap), depth 24, 24 floor slices / 100,000 exported cells, 256 links, 64 routes. Unsupported versions/layouts are rejected; no Sponge v1/v3 or other schematic version claims. UTF-8 is strict: unsupported encodings are rejected, not repaired.

## QA

```powershell
python -B .\test_sponge_circulacion.py
python -B .\test_sponge_circulacion.py --v29 <path-to-v29>/Verificar-Circulacion.py
```

18 standalone synthetic tests plus 2 integration tests against unchanged v29 passed. The integration checks a clear grid allows a two-tile route and an unknown dynamic door spanning a passage blocks a one-tile route. Fixtures are generated in memory; integration uses temporary JSON outside any server. No prior map or building was read or reconstructed. No game runtime test or full build performed.
