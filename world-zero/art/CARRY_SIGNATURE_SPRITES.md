# Carry signature sprite review (native 32 px)

Four approved existing identity references, with no issued item, 3D
model edits, resource-pack activation or new gameplay. The old bytes are
reconstructed from the exact existing asset generators on demand, not
copied into the source branch. The blank and native pixel checks are made at
32 px and at 16 px with nearest-neighbor, on dark and light neutral cards.

| Existing owner | Prior flat art retired from this candidate | New reading |
| --- | --- | --- |
| F001 Geodude Guardian / Boulder Mace | The dark vertical impact-face detail and short lower cuff merge at half scale. | Squat cold quarry head with a continuous cream seam and short contrasted wrap; the outline remains wider than the handle. The current loose sprite stays loose. |
| F007 Abra Mage / Rift Ring | The narrow edge nearly disappears at 16 px. | Low diagonal bronze band, a stable empty center and a single large lilac fracture at one end; not a necklace. The existing private amethyst_shard/427007 carrier is referenced but not changed or issued. |
| F007 Abra Mage / Rift Scepter | The old fully enclosing bronze head reads as a spoon or ring on a stick. | Two asymmetric split prongs, visible background and a hanging cut violet lens; distinct long dark wood grip. |
| F002 Igglybuff Priest / Topknot Pendant | A light chain and generic pink heart competed as duplicate centers. | A roomy upper loop, broad warm edges and one distinctly lower dusty-rose curl pendant; no new equipped rendering or issuance. |

The matched before/after and blind sheets are offline art review. The
separate existing-model sheet renders the four unchanged exported
Java model geometries with their exact per-face UVs in Blender, using the
same scale. That compares the object forms to the new 32/16 px icons,
not a claim about a player's held pose or client. In particular the
canonical Rift Ring uses a private offhand diagnostic, and the pendant
still has no real wearable slot depiction.

    python world-zero/art/signature_carry_sprites.py --world world-zero --archive extracted-stage-ii.json --registry stage-ii-catalog.json --out review-only.zip
    python world-zero/art/signature_carry_comparison.py --world world-zero --archive extracted-stage-ii.json --registry stage-ii-catalog.json --out unused-comparison
    TMPDIR=/path/to/named-temp blender -b --python-exit-code 1 --python world-zero/art/render_signature_carry_refs.py -- world-zero extracted-stage-ii.json stage-ii-catalog.json unused-model-review

No vanilla assets, override JSON, metadata, executable files or model
replacement in the sprite ZIP. These icons do not change the GUI drawing of
the existing solid model in the reviewed Java 1.21.1 route.
