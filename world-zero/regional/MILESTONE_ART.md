# Midgame landmark art: level 6

Three authored 32px transparent site icons and two native wayfinding signs per dungeon. The Iceglass Relay emblem uses interlocked ice jaws around a brass transfer node; Fulgar Runworks shows three connected insulated conduits; Blackglass Hoist shows a chain and a suspended blackglass counterweight. They depict the dungeon's role, not a new loot or gameplay item.

| Dungeon | Namespace icon key | Sign identity |
|---|---|---|
| Iceglass Relay | iceglass_relay | Spruce, white type; entrance and return to Hangingwater |
| Fulgar Runworks | fulgar_runworks | Mangrove, white type; entrance and return to Galescar |
| Blackglass Hoist | blackglass_hoist | Dark oak, amber type; entrance and return to Ashford |

The icon resource pack is strictly additive to Minecraft Java 1.21.1 and touches no previous art, items, or numeric model aliases. The sigils are intended for atlas/handbook integration. Nothing is injected into inventories; no loot or encounter conditions change.

From the repository root, with Pillow:

    python3 world-zero/regional/build_milestone_art.py --independent-lab /path/to/exact-lab-build --output build/milestone-art

The build reads exact independent lab volumes, verifies the actual entry and inward step, six dry reader feet, solid backing, route clearance and an unobstructed sightline from normal eye height to each sign face. The three manual packs are for those **independent local geometries**, not the translated continental composition. Their manifests record local source SHA-256 and intended coordinates. Sign installers use keep mode, require matching air and backing, and do not install automatically. A private-world tester can load only the matching sign pack and manually invoke its listed function after the correct geometry is present and loaded. No scheduled placement, new action mechanics or realm activation.

Visual preview is exact source pixel art, not a screenshot. No client sign legibility, lighting, installation, or position in the translated continent is certified. The return signs identify the exit-facing context; they do not teleport or hide any challenge route.
