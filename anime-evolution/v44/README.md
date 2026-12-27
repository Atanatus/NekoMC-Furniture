# CEL CIRCUIT v44 · NekoMC
Original cel-shaded copper bulb surfaces, visually distinguish lamp ignition, redstone power, and all four oxidation stages. The native block IDs, waxed variants, light emission and logic remain unchanged. No shader and no new client mod. The preview shows the artwork, not a game screenshot.

Install/rebuild using the cumulative source kit root `Construir-Anime.py` and your legal local Java 26.4 client. Incremental builder:
```
python build_v44.py --base path/to/v43.zip --client path/to/26.4.jar --output candidate-v44.zip --qa QA-v44.json
```
It refuses to overwrite a pack, verifies native state dispatches and opacity, and preserves every other pack entry except description. Runtime visual QA remains pending. Official mechanic reference: [Minecraft Java Edition 1.20.3](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-20-3). Art is original; no native assets distributed.

Included: original PNGs, deterministic generator, test script, artwork contact sheet, incremental/build and atlas QA. [CityWorks architectural preflight](../tools/cityworks-preflight-v01/README.md) remains in the current cumulative source and repository.
