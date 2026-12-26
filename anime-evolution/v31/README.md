# CEL STADIUM v31 — original sports modules and atlas repair

Cumulative NekoMC anime pack source for Java 26.4 / resource pack format 104. This release adds 14 original furniture catalogue IDs (interior and service modules), 9 bounded modular seating models and an original football model. The ball textures are copied into the existing `block/stadium` atlas directory; original compatibility paths are kept. 26 previous complex models acquire only a `particle` texture alias. No previous model geometry or native block state is replaced in this stage.

## Build
Run the root `Construir-Anime.py` with your own legally installed Java 26.4 client JAR. The build reconstructs previous art first, applies `build_v31_particle.py`, then merges `CEL-STADIUM-v31-OriginalAssets.zip` (82 original entries; 24 item definitions, 24 models, 34 PNG entries including three byte-identical aliases). Model face and texture references are statically checked against valid atlas directories. No original native game assets are distributed by this update; no shader, client mod or installation on a running server is required by the art pack.

## Optional server components
- [Stadium source](estadio/README.md): Paper 26.4 build 66/JDK 25; field configuration, bounded ephemeral seating and display entities, local ground football demonstrator, no real-world capacity or complete rules promised. Vista option off by default. Compile locally; no server or map included.
- [Original furniture and seat row sources](mobiliario/README.md): append-only catalogue source (513 to 527 in verified fixture), original artwork generators, footprints and model contract. Apply only to the compatible catalogue with an independent preflight.
- [QA](BUILD-QA.json): stage and full reconstruction checks; client-specific visual/physics and server resource-pack delivery should still be verified after manual installation. The public source contains no private coordinates, stadium schematics, player logs or server configuration.

## Technical references
- [Minecraft Java 26.4](https://www.minecraft.net/en-us/article/minecraft-java-edition-26-4): pack format.
- [Minecraft atlas configuration](https://www.minecraft.net/en-us/article/minecraft-snapshot-22w46a): directory-based texture admission. Current 26.4 definitions verified locally from installed client.
- [Paper display entities](https://docs.papermc.io/paper/dev/display-entities/): transformations and ephemeral displays.
- [Orbitals anime rendering](https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals): clean limited value planes, deliberate linework and separation of visual motion from physical systems. Artistic inspiration only.

No existing world is changed by the builder. Do not run plugin experiments against live structures without testing and explicit operator control.
