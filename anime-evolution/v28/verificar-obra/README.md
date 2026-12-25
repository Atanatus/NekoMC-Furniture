# Verificar Obra — v28 offline guard

This standalone Python 3.10+ standard-library tool validates CityWorks TSV plans before server review. It reads a caller-supplied catalogue JAR and local plans. It does not write any files, modify a plan, place objects, alter server settings, contact the network, or start/stop a server.

## Usage

```powershell
python -B .\Verificar-Obra.py --catalog <catalogue.jar> <plan.tsv>
python -B .\Verificar-Obra.py --catalog <catalogue.jar> --list-excluded
python -B .\Verificar-Obra.py --catalog <catalogue.jar> --redacted <plan.tsv> <another.tsv>
python -B .\test_verificar_obra.py
```

Exit 0 = all plans `PASS_STATIC_ONLY`; 1 = at least one plan fails; 2 = incompatible catalogue or unreadable catalogue. `--redacted` emits only per-plan counts and diagnostic code counts, no names, coordinates, line numbers or IDs. Default output includes local diagnostic line and details to help correct the plan manually; keep it private if it contains private construction data. Excess diagnostics are bounded; diagnostic totals after the indicated limit are truncated. The catalogue-only exclusion list contains public catalogue model IDs, not world coordinates or player data.

## Compatibility and contract

Pinned to exact NekoMCCatalog SHA256 `8b92a3dcb79615b9c3d0b544eaf10d27af5b1290a84002ef20a02f2806e1e118` with Paper 26.4 build 66. Other JARs are rejected before reading specs. Rules checked from compiled `CityWorksPlan`, `CityWorks`, `CityWorks$1`, `Furniture$2.allowed`, catalogue TSV and delegated ID predicates in the tested JAR. The 513 catalogue entries classify into 321 adapter-eligible and 192 excluded (before footprint checks).

Use a tab-separated UTF-8 plan with one H header containing world and inclusive min/max coordinates, B rows with position and expected/replacement block-state strings, and F rows with catalogue ID, anchor and turn (0–3). Filename and ID use CityWorks slug rules. Static validation checks exact allowed character classes and integer range, ordered bounds and parcel dimensions, 24-chunk cap using floor division, 3 MB file size, 18,000 B and 180 F rows, duplicate B positions/F anchors, known catalogue ID and supported mode, and actual offset-zero rectangular model footprints with the same four anchor-centered rotations as the adapter. Footprint cell cap is 128; no overlaps or cells outside parcel.

`--list-excluded` enumerates the exact catalogue entries prohibited by the pinned adapter: sliding/secure doors, bathroom doors/detector, 20 dynamic metal hatches, security terminals/panels, 21 transport profiles, vault, animated lighthouse, retractable bollard, traffic signals, roleplay props and non-floor/non-ceiling modes. Use the existing native catalog placement/interaction workflow for these as separate reviewed manual tasks. They are never automatically converted, omitted, substituted by native furniture or edited. If a separate model is not known to the pinned catalogue, the tool rejects it, rather than assuming it is safe.

B/F overlap is fine when proposed B replacement is AIR, including cave/void air. A non-air proposed replacement inside a new furniture footprint is rejected, as is explicit removal of its bottom/top support. These are deliberately conservative checks for new placements: an already existing correctly matched piece can bypass the furniture placement test in current CityWorks runtime, so the static guard may reject an idempotent plan where that piece already exists. Review the real world instead of treating such a failure as a reason to force placement. B property syntax rejects malformed or duplicated key/value fields even if the Java parser regex alone accepts them. This is intentionally stricter than the lexical parser. The tool does not know the entire native block registry or legal property/value combinations; no semantic claim about a material or its solidity is made beyond known AIR IDs.

## Still required in Minecraft

Every static pass requires `/menu obra revisar <plan>` before any `/menu obra aplicar <plan>`. Runtime checks determine actual world name, generated/loaded chunks (including supports), Bukkit block-state validity, existing block expected/replacement match, actual AIR/occupancy and support solidity, whether each model/anchor is present already, player/other entity interference, placement/ownership/safety and concurrent changes. A static pass cannot verify those conditions or prove successful execution. CityWorks may retain changes already made when a later runtime operation fails; this tool is not a transaction or rollback mechanism. Back up or review the affected parcel as appropriate, and never force a failed plan. For a dynamic item, place it separately through its existing system rather than trying to bypass the adapter.

## QA

17 synthetic test methods pass, including exclusions, four rotations, negative chunk division, both row caps, duplicates, malformed states, AIR overlap allowed and non-AIR overlap blocked, support removal, and hash mismatch. Read-only local validation across 21 existing plans: 15 static passes and 6 failures, composed of 3 chunk-cap and 6 excluded-ID diagnostics. This is evidence of detection, not an instruction to rewrite or apply old plans. No runtime change or new build was made.
