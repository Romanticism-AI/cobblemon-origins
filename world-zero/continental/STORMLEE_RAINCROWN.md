# Stormlee Raincrown

The canonical Zapdos player appears at **(672,79,290), facing north (yaw 180°)**. The old roof cut across the nearest view, the small dark altar appeared unsupported against the sky, and the important rain scale could read as just a low dark rock. Raincrown sets that original cyan-and-copper altar against a real folded wind screen and grounded rain shed: a west windbreak toe anchored into earlier solid terrain, a lighter leeward shelter, sloped timber roof with a visible copper gutter edge, and a few long weathered wing inlays. The older work court is not substituted or repainted. V1 was held for too much shade; V2 shortens the new canopy and opens the center as a clerestory, with lighter stone behind the altar. No artificial lighting, water, rain emulation, entity, sound, HUD or profession mechanic changed.

Exact input native alpha successor dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818. Only r.1.0.mca changes. Existing late terrain within that region and the western neutral reserve x≤656 are preserved. All 7,413 rooted new native voxels relate to the weather building, supporting bank or its wing inlay. The compiler rejects a design that removes reachable stance addresses or changes their exact shortest distances, even when named service positions individually still work. An initial clearance mistake over two reachable altar-top feet was detected and fixed in the canopy ties.

- Same 5×5 andesite pad, four blocks of headroom, same stance and yaw. All 11,158 reachable regional stance positions and shortest distances unchanged.
- Rain Gauge 6 dry steps, Stormkeeper Bench 6, Levee Desk 17, south approach 22, South Court Gate 30, old road anchor 46. North altar and south progression remain different directions.
- Same old four copper/cyan first hits at canonical eye. Six added copper/gold storm crest witnesses now return real first hits from that coordinate. 76 visible new face centers from the pad and 64 from the gauge in the stated native witness window; these are geometric rays, not a claim that a real client can see the entire revised roof.
- 457 existing anchor contacts. Six changed packets, four newly allocated. Other 54 region members byte-exact. 9,873 dry states in changed packets.
- The stock views use the centered canonical eye (672.5,80.62,290.5), matching horizontal yaw/pitch, lens and lighting for before and after. Rain Gauge and Bench eyes are actual existing stances. No client capture, EULA or test installation.

    python world-zero/continental/stormlee_raincrown.py LATE.zip AUTHORED_SUCCESSOR.zip STORMLEE_RAINCROWN_V2_OFF.zip
    python world-zero/qa/verify_stormlee_raincrown.py LATE.zip AUTHORED_SUCCESSOR.zip STORMLEE_RAINCROWN_V2_OFF.zip SIGNED_LATE_ROUTES.json --fixture STORMLEE_RAINCROWN_V2_CHANGED_PACKETS.zip
    python world-zero/qa/verify_stormlee_raincrown.py LATE.zip AUTHORED_SUCCESSOR.zip STORMLEE_RAINCROWN_V2_OFF.zip SIGNED_LATE_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py STORMLEE_RAINCROWN_V2_CHANGED_PACKETS.zip --server-jar MOJANG_SERVER_1.21.1.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_stormlee_raincrown.py -- AUTHORED_SUCCESSOR.zip STORMLEE_RAINCROWN_V2_OFF.zip STOCK_CLIENT_1.21.1.jar Eyes

Not a live world, runtime, quest, spawn change or art approval. Same region as the previous Weather Feather and Rainshoe studies. Do not stack separately pinned regional alternatives.

Candidate SHA256 9eafb8c6e4a73593e2f8fb6739377f4fb5796d2d061954077be2a9d55925ae24. See [offline evidence](../qa/evidence/Stormlee-Raincrown-V2-Offline.json).

**Visual hold:** The roof/backdrop now reads as a working weather shelter, and the real daylight opening survives in the actual-eyes crop. The original cyan altar is still visually dark beneath its existing canopy, and the gold/copper shoulders do not yet give a strong bird silhouette. This needs an actual visual/player pass before adopting the art.

The changed-packet fixture passed stock Mojang Anvil decoding (six chunks, 11 sections, 9,873 dry states), both focused controls and duplicate build passed, and exact pooled all-realm replay preserved all 21 signed positions and 42 signed distances.
