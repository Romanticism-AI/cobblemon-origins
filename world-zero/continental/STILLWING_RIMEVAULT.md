# Stillwing Rimevault

Articuno's first view now has a physically grounded blue-ice rime frame and stepped snow shoulders around the retained stone bird. It does **not** close the east procession: that arch genuinely leads to Threshold Archive. The warm-looking southern gallery is a braced spruce and oak roof beside the actual lookout/service-facing court, with a snow shelf and outgoing drip edge. It is sheltered architecture, not invented NPC positions or an activated shop. The opposite path remains the old descent toward Moraine.

Actual canonical arrival: **(-1176,116,-502)**, yaw **−90°** (east), eye **(-1175.5,117.62,-501.5)**. The same five-by-five polished-andesite support and four empty blocks of pad headroom remain. The original Articuno crown and snow-wing tips (three rays) and existing west Windlip ice/tail from both signed departure feet (three rays) remain first solid hits. Existing roof cuts were threaded around upward step headroom; the authoring code trims incidental new lips where they would give a previously unsigned shortcut, then insists on the exact original local dry-distance map.

- Only r.-3.-1.mca differs, against exact dc8 native successor and exact earlier region 38e6fa59… . No other/dungeon region affected; all 54 other region bytes remain exact.
- 4,767 geometrically rooted native additions, 263 contact voxels with earlier solid banks, ten changed/new packets (two newly allocated). Every original voxel is preserved.
- All **23,500** old native reachable feet and interwaypoint distances remain identical inside the changed region. Supported existing Gallery witness is 37 dry steps, South Lookout 42, original Crown 15 and East Threshold Aisle 17. West Moraine gate remains 26 and old approach witnesses stay 60/61.
- Exact native face-center grid sees 97 additions from the real arrival eye; seated audience on the preserved south deck can see 156 individual new timber face centers. These are line-of-sight samples, not claims about client shaders or first-time-player navigation.
- Both old doorways are authentic: do not place a dead-end closure in the east as was appropriate for the misleading Emberwell south runner. This pass does not change gate, marker, music, starter work, weather, resources, spawn parameters, NPCs or teleport behavior.

    python world-zero/continental/stillwing_rimevault.py LATE.zip AUTHORED_SUCCESSOR.zip STILLWING_RIMEVAULT_OFF.zip
    python world-zero/qa/verify_stillwing_rimevault.py LATE.zip AUTHORED_SUCCESSOR.zip STILLWING_RIMEVAULT_OFF.zip SIGNED_LATE_ROUTES.json --fixture STILLWING_CHANGED_PACKETS.zip
    python world-zero/qa/verify_stillwing_rimevault.py LATE.zip AUTHORED_SUCCESSOR.zip STILLWING_RIMEVAULT_OFF.zip SIGNED_LATE_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py STILLWING_CHANGED_PACKETS.zip --server-jar PINNED_MOJANG_SERVER_1_21_1.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_stillwing_rimevault.py -- AUTHORED_SUCCESSOR.zip STILLWING_RIMEVAULT_OFF.zip PINNED_STOCK_CLIENT.jar Eye-Review

**Visual hold:** The original yaw reads blue ice framing and an open east processional path, but the preexisting bird still rises above part of the first-view frame. Some inherited tall generic side masonry survives and the shelter interior can be too dark. No subjective visual sign-off or native gameplay test is claimed. Nothing was installed.

Exact candidate SHA256 5b24df9d15f2dfc98815f26eb8ee223570221df3861f6a2c38432c53f29233d1. See [offline evidence](../qa/evidence/Stillwing-Rimevault-Offline.json).

All 42 signed campaign distances / 21 positions independently replayed exactly. Mojang's changed-packet reader accepted ten chunks, 21 sections and 14,020 native dry voxels. Two shape/clearance controls passed, and full archive build replay was byte-identical.
