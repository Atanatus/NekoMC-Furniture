# Verificar Circulación v29 — schematic circulation guard

This standalone Python 3.10+ standard-library tool complements Verificar-Obra v28. That tool validates CityWorks syntax, catalogue and model footprints; this one checks whether an explicitly supplied schematic actually connects intended entrances, rooms and floors. It does not read Minecraft worlds, CityWorks TSVs, schematics or plugin data, and it does not modify any files or start any server. A grid can be exported by a future architectural generator; no such exporter is included or claimed.

## Run

```powershell
python -B .\Verificar-Circulacion.py <schematic-grid.json>
python -B .\Verificar-Circulacion.py <schematic-grid.json> --redacted
python -B .\test_circulacion.py
```

Exit 0 = `PASS_SCHEMATIC_ONLY`; 1 = at least one route or declared link endpoint failed; 2 = invalid input. `--redacted` emits aggregate counts only (no labels or local coordinates). Default output identifies named routes, failure reason, visited node count and graph steps; vertical transition counts as one abstract step, not a travel distance or duration.

## Schema version 1

Each floor is a rectangular row-major grid in local schematic coordinates `x` and `z`, zero-based. Symbols: `.` clear walkable tile; `#` wall, furniture, hole or other obstruction; `D` conditional door tile considered walkable only for a route with `doors: open`; `O` inaccessible door/obstacle (never traversable). Mark the footprint of furnishings, barriers, or unsupported/headroom-deficient tiles as blocked. No diagonal traversal, no inference of vertical paths, and no inferred access through walls.

Points are `[floor-id, x, z]`. For width 1 a point is a 1x1 tile; width 2 is the north-west anchor of a 2x2 square clearance footprint. The entire footprint must fit at every step, a conservative model for wider traffic, including corners. It is not a two-player motion or collision simulation. Door cells have no independently checked hinge, facing or axis; the supplied grid must encode adjacent structural obstructions accurately.

Example (invented local geometry only):

```json
{
  "version": 1,
  "floors": [
    {"id":"entry", "grid":["..DD..","..DD.."]},
    {"id":"upper", "grid":["......","......"]}
  ],
  "links": [
    {"from":["entry",4,0], "to":["upper",0,0], "mode":"lift", "direction":"both", "width":2}
  ],
  "routes": [
    {"id":"wide-public-route", "from":["entry",0,0], "to":["upper",4,0], "width":2, "allow":["lift"], "doors":"open"}
  ]
}
```

A cross-floor link is an explicit design assertion with a mode (`stairs`, `lift`, `escalator`, `ramp`), maximum square width (1 or 2), and direction (`forward` for one-way, `both` for two-way). Every declared link is checked for clear start/end footprints under the open-door scenario; an invalid link prevents a global pass even if unused. The interiors of stairs, lift mechanisms, slopes, railings, headroom and dynamic door states are not inferred by this verifier. A route traverses only permitted link modes and only in the declared direction. The caller chooses required routes, including separate open/closed-door scenarios or lift-only routes; omitted destinations are not tested. Requiring a lift-only route is an intentional design convention, not a certification of accessibility or life safety.

Validation rejects duplicate JSON keys, unknown fields, malformed grid geometry, duplicate directed links and invalid endpoints. Work is bounded to 2 MB input, 24 floors / 100,000 grid tiles, 256 links, 64 routes and 512 tiles per floor dimension. Standard library only, BFS over cardinal neighbors and explicitly declared vertical edges.

## Limits and next step

A static pass means the supplied abstraction has the declared connections, not that any actual world is safe or playable. The layout must be independently checked against the real generated structure, including supports, actual stairs/escalators/lifts, ceiling height, placed furniture collisions, dynamic security doors and player motion. Continue to run Verificar-Obra and `/menu obra revisar` for actual catalog placement. This tool does not replace either, and must not be used to claim legal building/fire/accessible-egress compliance.

19 synthetic tests passed: connected/disconnected, no diagonal shortcuts, open vs closed vs inaccessible doors, 1/2-tile bottleneck clearance, invalid endpoints, explicit vertical links, allowed modes, one-way escalator, declared link width, blocked/duplicate links, malformed grids/points/JSON and privacy redaction. No existing plans or worlds were read or changed; no server or full build executed.
