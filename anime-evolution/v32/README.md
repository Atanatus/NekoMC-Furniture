# CEL BLOOM v32 — NekoMC

14 original 64x64 botanical illustrations for Java 26.4; selective contour, warm highlights and cool shadow shapes. Modern clean anime direction consistent with the project checklist (Orbitals/Tales of Arise as rendering references, not source art).

11 earlier v07 sprites are intentionally revised: dandelion, poppy, blue orchid, allium, four tulips, oxeye daisy, cornflower, lily of the valley. Prior LANCZOS resizing left 117–197 alpha levels under strict-cutout mipmapping; new authored shapes use binary alpha alone, continuous silhouettes and centered ground contact. Azure bluet, wither rose and torchflower are three further original sprites. These are authored geometry, not derived from native pixels. Torchflower retains the original orange torch-like floral identity and is static. No animation, tint, blockstate, item definition, UV, atlas or mipmap metadata changes. All 14 textures are shared by native cross, potted and generated item models, verified against local definitions. The bundle preserves native IDs, gameplay and all prior resource entries except 14 target sprites and pack description.

## Build

Use Python 3 and Pillow 12.3.0. Provide a locally available, authorized Java 26.4 client JAR and compatible v31/R03 resource pack ZIP. Example:

```sh
python build_v32.py local/base.zip local/client.jar build/v32.zip --qa build/qa.json --preview build/preview.png --overlay build/overlay.zip
```

Optional `--expected-sha` pins the base. Outputs must not already exist. The supplied original-only overlay is reproducible and is the only ZIP intended for source distribution; full packs and client are local build inputs/results, not included. `QA-Comparison-v32.json` verifies two independent base variants produce identical 12574 decoded entries (ZIP hashes differ). Synthetic preview reviewed; no client or performance testing, no map or server changes.

Direction references: [Orbitals production rendering](https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals) and [Tales of Arise](https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise). No assets or models from these works are used.


## Systems included in v32
- [Universal atlas verifier](atlas/README.md): 16 synthetic tests, read-only model parent and texture/alias resolution for all own model paths (including meshes and items), validating available PNG and effective official atlas directories. Regression fixture detects exactly the three v31 football reference failures and zero after corrected R03. The cumulative builder now fails on ANY nonzero exit from the verifier.
- [Wardrobe v02](vestuario/README.md): 18 existing original garment IDs, independently changeable into 216 combinations; plugin source rebuild exact, 312 checks, catalogue 527 fixture, preserves existing skins and foreign equipment. Optional server upgrade; no new native art or mandatory client mod. Visual, reconnect and multiplayer validation still needed.
- [Stage QA](BUILD-QA.json). For full source, run root `Construir-Anime.py` with locally installed Java 26.4 client. All previous stadium assets remain unchanged except deliberate botanical PNGs and pack description.

References: [Tales of Arise art direction](https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise), [Minecraft cutout mipmaps](https://feedback.minecraft.net/hc/en-us/articles/40503851982093-Minecraft-Java-Edition-Snapshot-25w43a), [Paper persistent data](https://docs.papermc.io/paper/dev/pdc/). Native resource format inspected locally; no copied native texture distributed in this update.
