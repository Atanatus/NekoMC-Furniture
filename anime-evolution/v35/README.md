# CEL EVERYDAY v35 — NekoMC

Thirteen newly authored 64×64 item illustrations for Java 26.4: lead, saddle, bucket, water bucket, milk bucket, flint and steel, glass bottle, experience bottle, fermented spider eye, blaze powder, glistering melon slice, slime ball and string. These replace the old generic v07 treatment; the v34 art coverage audit found no later dedicated art for them.

The everyday tools use material-specific silhouette and selective contour; the three matching steel buckets retain a common form but show empty, blue water and ivory milk distinctly, including the 16-pixel preview. The narrow open glass flask and squat corked experience flask have separate silhouettes. Craft ingredients use original color facets rather than a uniform container motif. The head-mounted lead preserves its exact previous alpha bounding box (doubled from 32 to 64 pixels), native head transform and coil silhouette; its actual in-game alignment still needs a client check. All fourteen modified ZIP entries are the thirteen icons plus pack description. Native IDs, existing item models, states, atlas, shaders, behavior, equipment transformations and all previous unrelated entries are preserved.

## Rebuild

Python 3 with Pillow >=10 (tested in 13.0.0). Provide a local compatible v34 resource pack ZIP and authorized Java 26.4 client JAR. Keep the original-only overlay alongside the builder. The builder regenerates the drawings and verifies their decoded RGBA against the canonical overlay, then uses the canonical PNG bytes. If the overlay is absent, source geometry still generates the assets directly. The optional `--expected-sha` pins your base, and `--overlay` creates a standalone original-only overlay. Outputs must be fresh.

```sh
python build_v35.py local/v34.zip local/client.jar build/v35.zip --qa build/qa.json --preview build/preview.png
```

Validation: exact generated models and item definitions, effective model reference exclusivity, binary connected alpha, distinct nearest 16-pixel icons, previous entries byte-identical except the expected changes, and CRC. Includes synthetic visual preview (dark/light backgrounds), not a screenshot. No native image was used as source art and no native asset or full pack is distributed here. No server, client, world or gameplay was changed by the builder.

Art direction references: [En Garde! production interview](https://www.unrealengine.com/tech-blog/explore-engarde-seventeenth-century-action-packed-ue4-student-game), [Pacific Drive under the hood (GDC)](https://media.gdcvault.com/gdc2026/Slides/SethRosen_PresentationGDC2026_PacificDrive_UnderTheHood_Slides_v2.pdf), [Orbitals production rendering](https://www.unrealengine.com/tech-blog/stepping-inside-a-retro-anime-inspired-game-a-look-into-the-rendering-of-orbitals). These guide silhouette consistency, material clarity and visual hierarchy only. No art, models, loot mechanics or IP from them is used here.
