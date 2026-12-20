# Cindervein Scree · proposed Larvitar Level 7 habitat

[The official Larvitar family material](https://assets.pokemon.com/assets/cms2-ru-ru/pdf/trading-card-game/tcg_sun_moon_7_card_translation.pdf#page=26) describes an underground origin and consumption of surrounding earth before emergence. This is an emergent open scree, not another burrow: a pale, tilted mineral seam crosses rust-red outcrops and basalt ridgelets above a surfaced granite feeding ledge. Narrow toned-down ochre lenses are on the lee foot; they are **not ore nodes**. Shapes follow a continuous weathered strike, with an asymmetric folded ridge giving a meaningful lookout and retreat boundary. The old cliffs and road retain their existing path. No stored/material drop, behavior, aggression or resource action is configured.

The existing Kilnward approach **(-1102,133,2358)** leads to the old ledge **(-1095,139,2352)** in 13 dry edges, and the earlier Fumarole contact is connected to that ledge in 62 old dry steps. Local new alternative: the ledge reaches a safe geometric retreat decision **(-1093,140,2343)** after 11 steps; Watch **(-1106,137,2334)** lies 22 steps past it; habitat stance **(-1111,137,2327)** lies 12 further. Native sight from Watch to the roofless granite bed is clear. Five steps from Watch reach real nearby rock cover; the separately traced 22-edge way back from Watch to the retreat decision first loses line of sight at step 20 and remains screened for its remaining two dry edges. Neither claim asserts a tested combat leash.

- V2 differs only in r.-3.4.mca on the exact dc8 successor, geographically separate from Slatejaw's r.-2.4. No existing native voxels changed. New rock and soil only; not an old dungeon or profession revision.
- 1,303 affected native columns, 131 exposed traceable mineral-strike columns, 26,482 native dry solid additions in 11 retouched packets. No carved cave, floating props, boxed fight arena, lava, resource nodes, barriers or script.
- V1 made the ochre too broad and one fold looked like a generic post. V2 uses two limited streaks, and thickens/tapers the south shield into its connected basal mass. Some nearby side profiles continue to read steeper than a mature fan.
- Exact video game state, client visual appearance with animation, wildlife behavior and co-op encounter behavior are not tested. Stock eye frames are offline and use exact old native eye or candidate feet.

    python world-zero/continental/cindervein_scree.py LATE.zip AUTHORED_SUCCESSOR.zip CINDERVEIN_V2_OFF.zip
    python world-zero/qa/verify_cindervein_scree.py LATE.zip AUTHORED_SUCCESSOR.zip CINDERVEIN_V2_OFF.zip SIGNED_ROUTES.json --fixture CINDERVEIN_V2_CHANGED_PACKETS.zip
    python world-zero/qa/verify_cindervein_scree.py LATE.zip AUTHORED_SUCCESSOR.zip CINDERVEIN_V2_OFF.zip SIGNED_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py CINDERVEIN_V2_CHANGED_PACKETS.zip --server-jar MOJANG_SERVER_1_21_1.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_cindervein_scree.py -- AUTHORED_SUCCESSOR.zip CINDERVEIN_V2_OFF.zip PINNED_STOCK_CLIENT.jar Views

Candidate SHA256 f0d45d30351411f4fc07d7cab3261c2954eeb69ba343b80eca8bb48be0eaf66f. Nothing installed. See [offline evidence](../qa/evidence/Cindervein-Scree-V2-Offline.json).

**Exact V2 progression:** 4,431 dry edges Emberwell → scree; 469 Blackglass → scree; 1,910 Ashen Crown → scree. The mouthless Larvitar site is intentionally early after Lv6 (unlike the separate later Gible burrow). All 42 signed distances at 21 destinations remain unchanged. Official changed-packet reader: 11 chunks, 29 sections, 30,136 dry states. Both focused controls passed, and the native archive second build was byte-identical.

**Visual hold:** Exposed mineral seams and the natural screened elbow are visible from their native standing eyes, but some black ridges remain sharply angular against the older sparse plateau. Player/client judgment is outstanding.
