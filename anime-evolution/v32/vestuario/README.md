# NekoMC Vestuario Urbano v02

Original resource-pack and Paper plugin prototype for a virtual fitting room. Six outfits / 18 garments, 216 possible combinations. The v02 plugin adds individual selection and removal; the v01 original artwork is unchanged.

## Usage

- Right-click an existing NekoMC Catalog furniture ItemDisplay via its normal Interaction, with furniture_id ropa_terminal, at <= 5 blocks. Do not sneak. No private coordinates are hard-coded.
- /vestuario opens 45-slot menu: row 1 full outfits; rows 2–4 individual jacket / trousers / shoes options, 6 per row; row 5 remove one, all or close the menu to see the appearance.
- /vestuario poner <bruma|solar|duna|violeta|noche|puerto>
- /vestuario prenda <chaqueta|pantalon|zapatillas> <outfit_id>
- /vestuario quitar [chaqueta|pantalon|zapatillas]

Each selected piece changes only its own slot. A complete outfit is refused if any of the three slots contains unrelated gear. Single-garment selection refuses only if its own slot contains unrelated gear; all other slots remain untouched. Removal only affects plugin-tagged, recognised garments. Skin/account/face unchanged: the original equipment layer remains 100% transparent on head UVs. No helmets, no defence boosts, no real currency, no trading. Client does not need an additional mod; standard resource pack only. Clothes are native ItemStack equippables occupying armor torso/legs/feet; not an independent cosmetic skin overlay. Inventory state persists normally; last_outfit PDC records the matching full set or is cleared for mixed combinations.

## Build and verification

Prerequisites: Python 3.12 and Pillow, JDK 25, local Java Edition 26.4 Paper instance with its versions/26.4/paper-26.4.jar and libraries/* including paper-api. No network downloads by these builders. No process starts and no active files are changed. Choose new outputs.

    python -B build_plugin.py --paper /path/to/paper-26.4 --jdk /path/to/jdk25 --out NekoMCVestuario-v02.jar --qa QA-Plugin-Build.json

The build invokes javac --release 25 against the supplied local API and executes WardrobeRules.main: 312 pure logic checks. Exact v02 candidate JAR SHA256: e7fd17bf333957fffc6be0261bdb27bd9768da95eacc498f3c6420ce4e89db81. JAR archive is deterministic for the same JDK/class output; compiler version differences may affect binary hashes.

    python -B build_vestuario.py --out generated-art
    python -B build_vestuario.py --out generated-art-merge --base existing-pack.zip --merged new-pack.zip

The generated original overlay (NekoMC-Vestuario-v01-Assets.zip) has 90 namespace-only entries and SHA256 6819bf8d7c2b0fdd48b3fb942402ed91f7f5623113f4e40c98a29abfd7a8c9f6. It is not a standalone resource pack (no pack.mcmeta). Use a new merged pack; reject path collisions and preserve every base entry. The v02 plugin needs no changes to the existing v01 outfit assets; the existing resource pack already containing them can remain unchanged. The generator produces semantically identical RGBA pixels on Linux/Windows, though compressed PNG/ZIP bytes can differ by platform. QA includes original art and UV checks; all equipment models and item_model references use the 26.4 namespace and format 104.

## Installation and boundaries

When the server is stopped manually by its operator, the v02 JAR can replace the existing NekoMCVestuario JAR. Do not have both v01 and v02 plugins installed simultaneously. No additional JAR/mod is required on a standard client; use the existing server-delivered resource pack with the original 18 outfit models. No world, player skin profile or external account is altered.

Current validation: compilation against Paper 26.4 Java25; 312 pure rules; original model UV/alpha and reference audit. Live Minecraft runtime visual and interaction testing for v02 is pending. No claim of tested render on classic/slim avatars until verified in game. Optional future client module could overlay fashion independent from armor, but not required for this prototype.

Official reference: https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-4 ; https://www.minecraft.net/en-us/article/minecraft-snapshot-24w45a ; https://hub.spigotmc.org/javadocs/spigot/org/bukkit/inventory/meta/components/EquippableComponent.html

## Upgrade and rollback (operator-controlled)

Verified on Microsoft JDK 25.0.5.1+2-LTS and Paper 26.4 build 66 alpha, with the 527-item NekoMCCatalog contract (ropa_terminal, root and furniture_id). Fresh extraction and rebuild matched the candidate hash byte-for-byte. Existing outfit IDs, model keys, plugin name and PDC keys garment / last_outfit are unchanged from v01.1. No config migration, data files, or player skin write is introduced. Mixed outfits leave last_outfit cleared while ordinary native inventories retain the actual garments.

Before a manually stopped server upgrade, retain the previous plugin JAR and preserve normal world/playerdata and plugin-config backups. Keep the existing resource pack with all 18 original assets. Replace only the wardrobe JAR, never load both versions. If rollback is needed, stop the server manually, replace the v02 JAR with the original v01.1 JAR (SHA256 b2eb04174435a9cdd2ca405f9391a81bc4497c406be40411caa35615bf3b0b21) and leave inventories/playerdata intact. v01.1 recognises the same individual item IDs; it lacks the mixed selection controls but its full-set replacement/removal operates on those pieces. No offline editing of any player records is necessary. A mixed set can be cleared or replaced via the old full-set menu.

Runtime checklist (pending): verify terminal right-click and /vestuario, both avatar models, 3 independent pieces, unrelated gear refusal, reconnect, removal and rollback with two players. No live server start occurred in build validation.
