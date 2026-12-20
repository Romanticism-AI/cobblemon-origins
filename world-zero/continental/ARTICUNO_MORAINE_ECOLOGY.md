# Whiteout Lee Ecotones

This regional cover study follows the 512 × 512 meter native Whiteout approach square, not a miniature setpiece. The immediate northwestern bowls carry shorter, wind-flagged firs and a melt-pocket stand. The main leeward apron, sheltered from the preceding ridge, carries a much longer discontinuous succession of taller and forked spruce on gently graded till. Cold ledges and sheltered drift pockets keep the snow line irregular. The most exposed steep native faces reveal discontinuous calcite/stone lenses rather than a coating at a single global height.

The generator uses exact terrain gradient, small-scale roughness, upwind shelter and concavity. Hand-positioned ecological stands weight different catchments; narrower rough weathering feathers the boundaries. Trees have no evenly spaced placement grid. Every trunk attaches to firm ground, and all canopy voxels connect by face to actual roots. Existing heights and packet contents of the authored Whiteout route are unchanged. New vegetation changes local headroom where it grows; this is not a claim that every unmarked substrate stance is unchanged.

## Native boundary

**OFF / not installed.** The exact combined habitat-fronts comparison and the exact earlier matched substrate are pinned. Only r.-3.-5.mca changes; the separately authored Rimeglass r.-4.-5.mca and Iceglass r.-4.-4.mca are unaffected and need not be merged to inspect the study. There are no new nodes, spawning rules, crafting, weather settings, water, live clients, server data or EULA use.

    python world-zero/continental/articuno_moraine_ecology.py LATE.zip FRONTS.zip MATCHED.zip WHITEOUT_LEE_OFF.zip --diagnostic Native-Fields.npz
    python world-zero/qa/verify_articuno_moraine_ecology.py LATE.zip FRONTS.zip WHITEOUT_LEE_OFF.zip SIGNED_ROUTES.json --codec-fixture CHANGED_PACKETS.zip
    python world-zero/qa/verify_articuno_moraine_ecology.py LATE.zip FRONTS.zip WHITEOUT_LEE_OFF.zip SIGNED_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py CHANGED_PACKETS.zip --server-jar PINNED_MOJANG_1_21_1.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_articuno_moraine_ecology.py -- FRONTS.zip WHITEOUT_LEE_OFF.zip PINNED_MOJANG_CLIENT_1_21_1.jar Eye-Reviews

Standing eyes use the exact native voxel archive and stock client textures, rendered offline rather than captured from a native client. A dry graph neither proves subjective aesthetics nor native gameplay.

## Review result

- 217,048 exact incoming substrate columns surveyed, with 91,056 material substitutions, 416 anchored spruce forms and 33,999 log/leaf additions. No soil column was cut or raised.
- All 150 inherited packets in the region remain exact; so do the other 54 Anvil region members. The changed packet-only fixture passed Mojang 1.21.1 offline reading: 689 chunks / 1,685 sections / 2,469,271 dry voxels.
- Byte-identical second build. The separately implemented pooled native route verifier cross-checked 500 seeded start/target queries, plus specific old-graph examples for ceilings, chunk boundaries and multiple floor heights. It stores compact native chunk mask indices to avoid dictionary OOM during full-world replay.
- Exact pooled native campaign replay: all 21 destinations, 42 signed Archive/sanctuary shortest dry distances unchanged.
- **Landcover visual hold:** stock standing views show a real higher-canopy woodland and natural drift at foot level. But the old ridge camera still shows the intentionally detached incoming substrate as an open geometry slot. Landcover cannot erase this structural issue; a distinct dry landform review must address that slit. The surrounding broad smooth plates remain unfinished.

Candidate SHA256: 818b5666fc55277ea1354937716686c1fa0e6086285e9e00c9f4d15a78383f1f.

See the [offline evidence](../qa/evidence/Whiteout-Lee-Ecotones-Offline.json).
