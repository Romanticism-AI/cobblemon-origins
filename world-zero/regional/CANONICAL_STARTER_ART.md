# Exact canonical starter appearance

The three exact tools currently issued by the canonical issuer all already have original volumetric held models. This deliverable closes the client resource-pack handoff gap without creating an item, overwriting an approved model, recompiling issuance, or changing a signature.

| Issued tool | Java carrier / exact CMD | Existing editable held source |
|---|---|---|
| Stillwing Hand Axe | wooden_axe / 423210 | Frost slate, copper collar and waxed Frostpine grip; 11 named meshes |
| Stormkeeper Shears | shears / 423230 | Open verdigris jaws, two grip apertures and brass center; 14 named meshes |
| Ashford Pick | wooden_pickaxe / 423232 | Broad ashglass crown, copper collar and soot-dark grip; 10 named meshes |

Run from repo root using Python/Pillow:

    python3 world-zero/regional/build_canonical_starter_art.py       --issuer /path/to/ORIGINS-Canonical-Tools-Private.zip       --out build/canonical-starter-art

Audits the actual three issuer function files: all 36 slot-route lines per realm must agree on the exact vanilla carrier, CMD, display name and tool marker, and every slot must retain its existing protection against overwrite. No server or client data is changed. Art pack is Java 1.21.1. The editable archive contains each realm's exact grouped Blockbench model, embedded atlas, 32px original icon and existing display transforms; use File > Open Model after extraction. The standalone tool pack is for fresh installation, not a replacement for the current full artwork pack. If an existing full pack already covers all three tools, don't stack this over it. Give that complete pack to --underlay to check and produce a separate combined copy instead. Unknown exact alias ownership and unexpected model/texture byte differences are refused. The completed full existing underlay was byte-identical after composition.

The verification report captures the exact issuer ZIP digest, command-file digests, model IDs, atlases and asset ZIP digest. Official edition and pack format target only; no claim of actual game rendering, inventory synchronization, resource loading from server or native editor UI. The optional review sheet shows rendered estimates from the exact approved Java model shapes.
