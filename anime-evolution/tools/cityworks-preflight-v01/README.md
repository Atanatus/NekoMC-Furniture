# NekoMC CityWorks · Architectural Preflight v01

Read-only preflight for a declared structural floor contract and a proposed CityWorks TSV. It catches omitted floor cells and walk-off edges before any world edits are sent. It also checks new glass panes for fully explicit directional state and validates reciprocal neighboring pane connections where the neighbor's material is known.

**Why:** CityWorks deliberately writes block data without neighbor physics (verified against its active Java bytecode). A bare glass-pane state can therefore keep disconnected defaults. A geometry generator should not rely on subsequent physics updates to connect a guard. Paper documents the limitations of [setBlockData with applyPhysics=false](https://jd.papermc.io/paper/26.4/org/bukkit/block/Block.html) and the [MultipleFacing](https://jd.papermc.io/paper/26.4/org/bukkit/block/data/MultipleFacing.html) properties. This preflight does not recommend enabling physics globally; it checks explicit planned data.

## Usage (Python 3.10+; standard library only)

    python -B preflight.py --snapshot snapshot.json --contract contract.json --plan proposed.tsv

Omit --plan to inspect the saved snapshot. Add --local-details only when the coordinates may remain local. The default report contains aggregate counts, never coordinate lists. Exit 0 = PASS, 1 = FAIL, 2 = REVIEW (unsupported pane neighbor, unknown boundary, furniture not checked), 3 = INVALID.

### Snapshot

A bounded, complete block-state grid, exported by an authorized read-only adapter. JSON keys: schema=1, world, bounds=[xmin,ymin,zmin,xmax,ymax,zmax] inclusive, palette (unique canonical Minecraft block state strings), cells (integer palette indexes in **x-fast, then z, then y** order). A missing or truncated grid fails closed; absent chunks are not air. Include a one-cell horizontal halo and at least one layer below/two above every inspected floor. Keep the actual snapshot private.

### Contract

JSON key full_cubes contains an explicit allowlist of known full-support block material IDs, not every solid-ish object. Each floors entry contains y (surface block Y, feet stand at y+1), rect=[xmin,zmin,xmax,zmax] and optional voids=[{"kind":"atrium|lift|stair|service|other","rect":[...]}]. Intentional voids still need safe edges. Optional walk_rects defines rectangular unobstructed walking routes; the floor must support the player and have two clear cells overhead. Plan H and B records are checked against the snapshot, in-memory only. F records are counted and flagged REVIEW, because this tool cannot certify custom-model collisions.

Example contract: {"full_cubes":["minecraft:bricks","minecraft:polished_andesite"],"floors":[{"y":1,"rect":[0,0,8,8],"voids":[{"kind":"lift","rect":[3,3,4,4]}],"walk_rects":[[0,0,2,8]]}]}

For panes, explicitly specify north/east/south/west and waterlogged. A reciprocal pane and supported full-cube connection must match the predicted final state. Unknown neighbor shapes are REVIEW, not guessed. Use a user-approved local export with complete state properties.

## Scope

This is a non-destructive preflight, not a geometric proof of safe jogging, jumping, diagonal movement, dynamic elevator travel, all collision shapes, load-bearing construction, real building codes, or accessibility. Half-block and stair routes require a separate profile/check. A two-cell body model and cardinal walk-off analysis are conservative diagnostics. Never infer that a PASS authorizes a live map change. Preview in CityWorks and verify the actual game afterward.

## Evidence

21 synthetic tests and a private real saved-floor regression. The previous missing-deck plan had 366 missing support cells and 112 straight open drop edges. The independently prepared correction yields zero of both in the declared outer floor, preserving the intentional atrium and lift voids. The roof plan also contained 674 bare pane states (no explicit cardinal connections), which explains why relying on automatic connectivity is unsafe. Only these aggregated metrics are distributed, not private coordinates or the world. The actual installation is not certified by the simulation.

Run tests: python -B test_preflight.py
