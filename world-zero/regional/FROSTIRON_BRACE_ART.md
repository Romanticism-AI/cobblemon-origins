# Frostiron Brace — held gear art

Real existing Articuno Artisan output frostiron_brace; vanilla iron_ingot, exact CMD 423240. This upgrades the prior flat presentation to an original 17-part Minecraft RPG model with editable 64px per-face material texture and four named Blockbench groups. The open Frostiron elbow shows a tangible dark recess; bright frost seams and copper witness stamps keep its sides distinct; the stepped Frostpine socket relates back to the existing wood-and-ingot recipe. A separate 32px pixel icon remains supplied for menus and guides. No gear slot, active skill, stats, recipe, payment, unlock or delivery is changed: it is still a crafting output.

Run from repository root with Python/Pillow:

    python3 world-zero/regional/build_frostiron_brace_art.py --out build/frostiron-brace       --underlay /path/to/ORIGINS-Moraine-Field-Art-Combined.zip

The recipe ID/names/base/CMD/profession are cross-checked with profession_chains.json (can be overridden with --recipe-contract). If the existing exact prior Moraine flat model owns 423240, routing changes only that entry; an unknown exact collision is rejected. The optional complete Combined ZIP replaces the supplied underlay and preserves every other resource file byte-exact, including neighbors and vanilla fallback. Use standalone only when no lower pack customizes iron_ingot, or provide the complete underlay to the builder.

Blockbench: File > Open Model, then select frostiron_brace.bbmodel inside the editable ZIP after extraction. Texture is embedded, face UVs/bounds/display transforms exactly match the Java export. Inventory, first/third-person, item-frame, and ground poses are present. Offline projections check silhouette and held estimate only: no real Blockbench UI, Minecraft grip/swing/lighting, item grant, server start or EULA test claimed.
