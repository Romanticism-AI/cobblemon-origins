# Whiteout Lee Escarpment

Whiteout's old approach looked across an empty native separation after the lee woodland study. This variant fills the **east/leeward side of that local slit** with a thick glacial shoulder, not lights, trees, a raised shortcut, or a curtain. Fourteen fit-control points distinguish the entry taper, upper scour, broad middle gravel, lower ice pocket and toe. For each intervening cross section, the two bank coordinates and heights come from the actual native archive. A curved scoop continues the new lee rather than imposing a flat road. Calcite lenses, packed and blue ice, snow drift and exposed tuff visually indicate the physical subsection. The other face of the ridge and remote seams are not part of this patch.

At the old lip, added caps stay at least four blocks below immediately neighboring original caps. Nothing is fitted into an already occupied native XZ column. Old support, footing and headroom remain unchanged; the patch is a solid landform connection rather than claimed new high-road traversal. No liquid water, particles, weather, creatures, profession nodes, or runtime data.

- Exact baseline: Whiteout Lee Ecotones V2, SHA256 818b5666fc55277ea1354937716686c1fa0e6086285e9e00c9f4d15a78383f1f.
- Additive candidate, SHA256 c9ef42b30b84725d6564d49d986de35dfb1f163b730fc8f91204e0a107a40eaf.
- Only r.-3.-5.mca differs. 53,044 solid voxels in 3,048 formerly empty columns, 163 consecutive sample rows and 31 touched packets. Nineteen historical partial packets gain blocks only in empty columns; no existing native voxel or column was edited. Original standing checks in those packets: 2,063. Other 54 region members are byte-exact.
- Exact all-campaign independent graph: all 21 destination positions / all 42 signed origin-to-destination distances unchanged. Deterministic second build byte-identical.
- Mojang 1.21.1 exact changed-packet fixture: 31 chunks, 102 sections and 102,144 dry voxel states read offline. No server/client session or acceptance of an EULA.
- Same old ridge camera: 11 of 32 directed native collision rays now hit real new rock/solid ice/snow first, including one previously without a native hit over the measured segment. These samples are not world renderer pixels or a claim that all distant voids are repaired.

    python world-zero/continental/whiteout_lee_escarpment.py LATE.zip WHITEOUT_LEE_V2.zip ESCARPMENT_OFF.zip
    python world-zero/qa/verify_whiteout_lee_escarpment.py LATE.zip WHITEOUT_LEE_V2.zip ESCARPMENT_OFF.zip SIGNED_LATE_ROUTES.json --fixture ESCARPMENT_CODEC.zip
    python world-zero/qa/verify_whiteout_lee_escarpment.py LATE.zip WHITEOUT_LEE_V2.zip ESCARPMENT_OFF.zip SIGNED_LATE_ROUTES.json
    python world-zero/qa/verify_anvil_with_minecraft.py ESCARPMENT_CODEC.zip --server-jar PINNED_MOJANG_1_21_1.jar
    blender -b --python-exit-code 1 --python world-zero/art/render_whiteout_lee_escarpment.py -- WHITEOUT_LEE_V2.zip ESCARPMENT_OFF.zip PINNED_MOJANG_CLIENT_1_21_1.jar Eye-Review

**Review only, not installed.** Matched stock-textured eyes show exact native geometry offline. The comparison does not qualify as native client QA or continued alpha coverage. See [offline evidence](../qa/evidence/Whiteout-Lee-Escarpment-Offline.json).

The old ridge still shows steep polygonal-looking stock faces on the inherited caps and an open view beyond the trimmed repair. The new foreground slot has real lower shoulders and directionally aligned buttresses, but this remains held for a complete terrain visual pass.
