# CEL PIGMENT v33 — NekoMC

Sixteen original Java 26.4 dye illustrations, all 64×64 cutouts. A folded paper packet and ceramic pigment cup form a consistent atelier-style family. Two defined shadow planes and warm highlights emphasize the pigment color, with a large color pane on the packet and the rim band. The 16 dye identities retain their standard color semantics, including white/light gray and gray/black. No native image was used as a drawing source.

The preceding cumulative checklist and targeted asset overlays were reviewed: no previous dedicated dye icon family was found. References are the project's accepted clean anime direction (Orbitals/Tales of Arise for controlled cel shading, not source art). This change does not alter dyed block materials, leather tint masks, equipment variants, models, states, atlas, shaders or gameplay.

## Rebuild

Python 3 and Pillow 13.0.0 (the tested drawing environment). Provide your own compatible local v32 base ZIP and authorized Java 26.4 client JAR. Keep the original-only overlay beside the builder. The builder regenerates the drawing, verifies exact decoded RGBA against the overlay, and uses the canonical overlay PNG bytes so PNG encoder variance does not change installed textures. When the overlay is absent, it can also generate the textures directly.

```sh
python build_v33.py local/v32.zip local/client.jar build/v33.zip --qa build/qa.json --preview build/preview.png
```

Optional `--expected-sha` pins the base. `--overlay build/original-icons.zip` exports a separately reproducible archive. Output paths must be fresh. No files are installed, no client or Paper launched. The only ZIP intended for source distribution is the original icon overlay; client and full pack remain local inputs/output.

QA verifies exact preserved archive entries except the sixteen targeted item textures plus the pack description, all generated single-layer models, 16 unique nearest-sampled 16-pixel icons, color coverage, connected binary alpha, texture references and CRC. Preview is a synthetic illustration sheet reviewed on dark and light backgrounds. Client rendering and performance remain unverified.

Direction references: [Orbitals production rendering](https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals) and [Tales of Arise](https://www.unrealengine.com/developer-interviews/from-anime-art-to-best-rpg-award-the-making-of-bandai-namco-s-tales-of-arise). No assets from these works are included.

## Protected cumulative delivery
The full source entry point also checks the existing universal atlas verifier and calls [delivery guard](delivery/README.md), which validates QA and both hashes before exposing a pack. A successful pack has a matching QA marker, without overwriting existing files. Synthetic rollback tests and full Linux build verification do not prove Windows client rendering.
