# Level 10 capstone wayfinding art

Three original 32px transparent site sigils: Whiteout Roost (wind-cut wings protecting a pale egg silhouette), Thunderhead Array (weather-eye between swept gantries), and Ashen Crown (split masonry shoulders around a warm recess). These are map, UI and dossier graphics, **not** loot, held items or rewards. The art resource pack uses its own namespace and changes no gameplay item aliases, prior resource files, stage or realm access.

Seven surgically placed signs use the actual thresholds and existing walls. Whiteout: one entry identifier and one inward-facing exit marker. Thunderhead: one entry identifier and one return marker in the covered opening. Ashen Crown: entry identifier plus separate return signs for the two dry split routes. They preserve passage clearance, puzzle stations, guardians, nest/egg reveal, and progression. Pictograms provide identity without imposing an extra fake gate or repeated landmark stencil.

From the repo root with Python and Pillow:

    python3 world-zero/regional/build_capstone_art.py       --independent-lab /path/to/lab       --composition /path/to/lab/district-composition.json       --composition-pack /path/to/lab/ORIGINS-District-Composition.zip       --output build/capstone-art

The two composition flags are optional. All measured local signs require an exact geometry file; proof records its SHA. For shifted districts the compiler checks the composer source hash, its translated site anchor, all bounds, and translated physical offsets. With the composition pack flag the script also replays terrain's actual fill/setblock outputs at each affected sign, solid support and reader head/foot position; this is static, not a running Minecraft test. Whiteout's assembly row is an existing identity tile with no input hash in the composition manifest: use the local verified pack with the same exact Whiteout artifact. No claimed translated Whiteout pack.

Each sign datapack carries one manual placement function, without load/tick hooks; help is in the generated verification JSON. For private testers only: run the local pack in the exact independent lab and the composed pack only in its matching verified preview coordinate frame. The function uses keep mode, expected nearby backing and air. It does not auto-install geometry, activate a realm, teleport players, or alter encounters. Repeat calls do not replace existing non-air blocks. Confirm actual legibility, return angles, signage block syntax and artwork in the Minecraft client before release.
