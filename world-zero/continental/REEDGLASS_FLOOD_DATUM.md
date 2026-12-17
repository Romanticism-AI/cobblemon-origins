# Reedglass Sluice · Flood Datum

At the old freight-road rise, the inlet branches west into the hill. A single
survey lamp faces uphill travelers from the north embankment. A low cyan
ceramic line follows the inlet-side edge rather than painting a full road.
Basalt buttresses taper up to a copper measuring mast: the durable stone is
the bank support, the copper and shared datum course belong to the disused
waterworks. The marker is not a new control, mob, resource, or navigation
barrier. The inlet opens east; the player enters toward the west.

The landmark changes only 59 blocks in 19 previously owned columns:
40 additions, 19 material replacements, and no removals. Exact region
bounds: X1545–1552, Y68–75, Z668–671, across chunks (96,41) and (97,41).
The center of the walking lane, gate, chambers, guardian/return/combine
supports and headroom, and the separate return are unchanged. The dry
shortest paths remain 27 steps to entry, 70 to the guardian, and 98 back to
the road with the encounter throat blocked. The lamp at (1551,72,670) has
clear block-space sightlines from player eye height at the old road anchor
(1568,65,672) and the nearer road contact (1553,69,672). This proves geometry
and lamp placement, not real-client brightness, artistic acceptance, or
combat. No seed, realm boundary, or gameplay gate changes.

The exact-source guards intentionally rotate to a single newly verified
pair; the old pair is not accepted as the new source.

| Canonical source | Before (c394bde) | Flood Datum |
| --- | --- | --- |
| `Reedglass-Sluice-L3-Proof.json` | `ae20220aced1673750f41c857d1654349453fcd5a4e9cf46a65f7304cac67be9` | `f84913de5014ad7353e5ac52df0128f4145d3215f817902438584b444d8a3abf` |
| `Reedglass-Sluice-L3-Sparse-Job.json` | `1d54c70e746aa436f6bd973891109defe657c0130c4100062da4a9cd787b9a8e` | `6abdbc57c1f85cb05fb67781926e1d405f042b91f54b2161c4a8d3d16357df34` |

Rebuild with `world-zero/build_dungeon_terrain.py` and
`world-zero/build_region_preview.py`; the dedicated regression is
`world-zero/continental/test_reedglass_sluice_l3.py MASK_GZ`. Do not reuse
an old guardian sidecar jar or its private source pair with this geometry.

## Dependent proof digests

Exact sources were regenerated on 2026-12-17 from the c394bde checkout and
the Flood Datum checkout, both using the same approved continental mask
`7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c`.
Fulgar and Thunderhead count previously preserved dry terrain, so each
proof has one field whose value increases by 40. Their own sparse jobs
are byte-identical, and all other proof fields, including route lengths,
anchors and return, are unchanged. Only those two proof pins rotate.

| Dependent source | Sole changed field | Before | After |
| --- | --- | --- | --- |
| Fulgar | `old_dry_voxels_preserved` | `9c506216358a032c5391eaafc4cefbad35672ebf12a025f2477f9372c82c837b` | `4e993e54ff8fe0072200daec1a1d264b01e23a77c98128b9a87f5ea5ddc914e8` |
| Thunderhead | `earlier_world_dry_voxels_preserved` | `879c0f2d8e9207c4e3b1159fc4695e1721539f6f1db028cbe3f2783eb2564932` | `c3959864b00aa8c58aa249a477f169b4beda8d3fe1a561ae3f5c2cd4252b484a` |

Fulgar preserved count: 1,201,002 → 1,201,042. Thunderhead preserved
count: 1,218,212 → 1,218,252. Each comparison decoded both JSON versions
and asserted every other field equal, then compared the sparse job bytes.
