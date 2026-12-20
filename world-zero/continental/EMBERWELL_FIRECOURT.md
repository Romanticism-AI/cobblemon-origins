# Emberwell Firecourt

This is a sanctuary art candidate using the exact native Emberwell arrival, not an alternate spawn. The original horizontal first view looks straight along a red runner and through what appears to be a doorway below Firecrest. The real Ashford Gate is behind the new player, 33 dry steps north. This art pass turns the southern visual axis into an intentional altar: a stepped lower plinth, a recessed pale masonry setting behind the untouched bird, asymmetric retaining wings, and real embankment footing. The well, existing Firecrest geometry, north passage, Cistern Outwash and both lateral service routes still have their original native positions and approach lengths.

The original spawn remains **(-896,104,673)**, yaw **0°**, with the same five-by-five polished-tuff pad and four blocks of headroom. Exact standing eye height is **(-895.5,105.62,673.5)**. For comparable heading the matched render fixes yaw, pitch, lens and lighting, but Blender is not Minecraft. The long horizontal original eye ray had no first solid hit beyond the south runner; the candidate first hits the altar at **(-896,105,692)**. Head and both wing-tip voxels remain first hits from the pad, forecourt, and signed lookout. The northern camera represents turning back toward the existing route, not changing where a new player looks.

- Version 1 was discarded because a low altar row displaced five unmarked previously walkable stances. Version 2 starts the plinth one row farther away. The independently decoded full native region now preserves all **19,354** old reachable stances and shortest distances, gains none, and modifies no existing voxel.
- Exactly **10,726** rooted additive cells, 87 new grounded voxel contacts with earlier fabric, eight affected native packets, six newly allocated packets. Only r.-2.1.mca differs and all 54 other native regions are exact.
- Signed local distances: true north gate 33, dry well 17, side lookout 21, West Cistern shoulder 18, East Cistern shoulder 17.
- Geometry-only study. No fire, fluids, live resource, sign/quest, AI, lighting change, gameplay behavior, server settings, profile changes, data pack, or altered spawn parameters. It must not be stacked with historical plinth or earlier backdrop comparisons targeting this same region.

    python world-zero/continental/emberwell_firecourt.py LATE.zip AUTHORED_SUCCESSOR.zip EMBERWELL_FIRECOURT_V2_OFF.zip
    python world-zero/qa/verify_emberwell_firecourt.py LATE.zip AUTHORED_SUCCESSOR.zip EMBERWELL_FIRECOURT_V2_OFF.zip SIGNED_LATE_ROUTES.json --fixture EMBERWELL_V2_CHANGED_PACKETS.zip
    python world-zero/qa/verify_emberwell_firecourt.py LATE.zip AUTHORED_SUCCESSOR.zip EMBERWELL_FIRECOURT_V2_OFF.zip SIGNED_LATE_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py EMBERWELL_V2_CHANGED_PACKETS.zip --server-jar PINNED_MOJANG_SERVER.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_emberwell_firecourt.py -- AUTHORED_SUCCESSOR.zip EMBERWELL_FIRECOURT_V2_OFF.zip STOCK_CLIENT_1_21_1.jar Eye-Review

**Visual hold:** Correcting the false door and seating the sculpture gives the southern view a credible destination but does not, by itself, teach a new player where to turn. The unchanged first north view confirms the older gate still needs surrounding terrain and the appearance of a road before the game hands the camera back. Exact matched stock views are evidence from canonical native voxels, not player approval or an installation. Keep narrative wayfinding and real first-client visual verification as follow-ups.

Candidate SHA256: 89b6e9a4b8f1269ef3a7da8882e9e9d71bb57624c06d2129f147fd1efcc55a78. See [offline evidence](../qa/evidence/Emberwell-Firecourt-V2-Offline.json).

The changed-packet fixture passed Mojang 1.21.1 decoding: eight chunks, 18 sections, 11,228 dry voxels. The second candidate build was byte-for-byte identical. Exact pooled campaign replay preserves all 21 signed positions and all 42 signed short-route distances.
