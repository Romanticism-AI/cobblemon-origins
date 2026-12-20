# ORIGINS broad landscape review (not a playable save)

The standard authored baseline used for this comparison has 642,139
columns. This is separate from the historical Twelve Fields candidate
(835,406 columns); the broad comparison does not replace that historical
review. The two archives have not yet been joined.

The current standard sparse terrain reserves are much larger than the
actually authored area. The separate exact footprint report is the
relevant baseline, not the total number of reserved columns. Articuno
is furthest behind. The following candidates create a substantially
broader landscape without claiming finished regional content:

- Rimecross Valley (Articuno): 72,659 new columns, sheltered woods,
  glacial valley and two physical loop routes.
- Lower Articuno Saddle: 37,814 new columns generated from the reviewed
  continental relief scaffold, blended against old terrain rather than
  replacing its roads. The wooded patches and far slope still need more
  hand refinement.
- Fulgar Floodplain Reach (Zapdos): 46,225 columns beyond the distinct
  14,588-column dry Fulgar draft; rooted flora, a low basin and two
  contained water blueprints. No actual water activation.
- Ashford Low Runout (Moltres): 7,080 new columns, two existing throats
  and a broader ash runout. The near material sculpt changes only exact
  nonroad cells. The direct Numel-to-Cinderline distance stays unchanged.

The separate compose_landscape_review.py builds an exact 42-region
comparison from those four candidates, checks all old voxels in additive
regions, reconstructs the Ashford local difference inside the complete
original region without rewriting an unchanged neighbor, and reads
the final output with the original Java 1.21.1 region codec. A native
byte-perfect read is not visual approval. All five changed whole regions
are candidate terrain; the other 37 retain their original bytes.
The comparison has no level metadata, resource packs, gameplay,
activation or existing-world modification. It is not the alpha or an
installable server.

Use the dedicated Broad Landscape Comparison GitHub workflow to rebuild
the exact candidates, proofs and native readback. Its limited-retention
artifact contains the isolated geometry and evidence, plus a separate
optional creative inspection save with no MMO runtime, game binaries or
EULA acceptance.

The independent combined route audit decodes all 42 regions a second
time into passable surfaces and reproduces the old one-block dry walking
graph before comparing all 21 current signed waypoints. Short grass and
fern are treated as passable, never floor. The revised geometry retains
all sanctuary connections and the same increasing Lv3/6/10 route order.
The only signed home-route changes are 20 fewer dry steps to Fulgar
Runworks, Thunderhead Array and Galespine Pasture. This is a graph audit,
not a native player's travel, terrain quality, or gate override proof.

A separate *new* Creative inspection save can be produced only after
checking that exact route proof and rereading regions with the original
native codec. It includes no MMO runtime and never overwrites an
existing world. The dedicated workflow may expose this optional review
artifact alongside (not in place of) the raw region comparison.

## Preserving the historical world

The exact historical zero-client receipt identifies one definite shared
changed region (the Rimecross region). Two other historical before-region
hashes differ from the standard base. The region list alone does not
establish that the other regions are compatible.

Run `reconcile_landscape_history.py` with the two current exact archives
and the sealed historical receipt to reproduce the preflight. Supplying
the exact Twelve Fields geometry archive and a fresh output path performs
a full three-way review. If both histories changed the same X/Z column
differently, the whole merge is withheld; no archive is written. The archive-level test also
checks no overwrite of an existing output. Otherwise
the historical voxels outside the requested columns and unaffected chunk
packets are preserved. Historical metadata not covered by the generator
is rejected before rewriting any affected chunk. No default save, signed
stage, runtime or previously reviewed terrain is modified.

Seven offline synthetic region and archive tests passed (including plants, disjoint
same-chunk edits, retained untouched packets, exact overlap and conflict
refusal). The exact historic ZIP is not present locally, so only the
sealed-receipt preflight is presently verified. The merged world, routes
and native client appearance remain unverified.

See [the exact Twelve Fields recovery chain](TWELVE_FIELDS_RECOVERY.md)
for the archived inputs that still need recovering.

## Extended comparison: Scoria Runoff Basin

This separately authored Moltres candidate adds 92,616 native columns
across two regions. 92,276 new surfaces are reachable from the basin
origin; 1,428 existing checked stances and their headroom are unchanged.
Two actual dry routes share only their origin: 826 edges to the existing
Scoria Shelf, and 366 to the Cinderline-bound Ashford Road (another 1,224
existing authored edges to the quarry apron). No resource nodes, water,
spawns or dungeon authority are activated. Stock-material eye renders
show recognizable incised wash but excessive uniform terracotta/grey
faces. It is on visual hold.

The separate extension archive includes **913,121** actual columns;
official Java 1.21.1 decoded 5,287 chunks / 10,559 sections / 7,677,128
dry blocks. All 21 original broad waypoints retain their exact shortest
distances: none of the three Lv3/6/10 routes became shorter. Measured
coverage by realm is 292,466 Articuno (4.19%), 271,313 Zapdos (4.22%),
331,396 Moltres (4.65%) of the reserved cells, excluding the neutral
17,946. The ratio of largest to smallest authored kingdom is 1.22145.
These are columns, not completed-player coverage. Most of the reserves
are visibly not built.

The extended comparison overlaps two definite changed regions of the
historical Twelve Fields receipt, not one. Both composition profiles
stay unmounted and separate. The strict three-way merger refuses any
unapproved candidate digest or incompatible shared column. Neither
historical runtime nor main is modified.

## Scoria material review V2 and reserve layer

V2 is an alternative with identical solid and plant positions, preserving
the V1 source and exact output. The weathered ochre top coverage drops
from 41,638 terracotta cells to 4,003 terracotta and 338 yellow terracotta
cells. Volcanic caps and erosion channels are more apparent in three
paired stock-texture views; the fan still reads as a broad flat plane.
No visual sign-off. The independently composed exact full V2 terrain
passed the same official region decoder (5,287 chunks, 10,559 sections,
7,677,128 dry blocks); all 21 waypoint route records match V1 exactly.
The historical reconciliation remains blocked.

The separate extended atlas allows a toggleable approximate reserve
overlay (16-block grid, clearly distinct from opaque native blocks),
category controls, realm percentages, nine OFF resource stand witnesses
and a distinct unapproved basin
marker. It is generated from the exact V2 native terrain and verified
footprint plus realm mask, not an artistic image. A separate Canvas/PNG
test exercises its controls through a simulated DOM, not a real browser.

## Three later fronts: one native comparison

The current unmounted late-front comparison contains the separated
Scoria V2 parent, Calving Basin (Articuno, 67,809 new columns), Thunderhead
Lee Catchment (Zapdos, 88,385 new columns), and Ashfall Gauge (Moltres,
1,157 structure voxels on previously authored columns). All three
replacements originate from the same exact parent, modify disjoint
region files and preserve every old voxel. Of 42 native regions, 39 are
byte-identical to that parent. The exact full reader accepted 5,929
chunks, 12,202 sections and 10,224,442 dry blocks.

All 21 campaign waypoints are reachable. Only the two Zapdos routes
to Thunderhead Array and Galespine Pasture become 20 edges shorter;
all L3/L6 milestones and other realms' distances stay exact. The
native top count is now 1,069,315: Articuno 360,275, Zapdos 359,698,
Moltres 331,396 and neutral 17,946. Balance is closer (largest/smallest
authored realm 1.0871), but the three reserved landmasses remain
mostly unbuilt. Stock renders show recognizable glacial relief and
continuity in what had been void, but repetitive faces and the
architecture need further visual craft. All OFF/HOLD, never a
replacement for the separately sealed historical world.

The separately pinned Thunderhead terrace V2 replaces repetitive
moss/plain clay faces with broken gravel, ribs and erosion profiles.
It changes relief in 21,268 of the earlier new columns, preserves
14,665 previously protected columns and 594 signed stances, and does
not alter old road ties or any of the 21 campaign distances. The full
composition still has 1,069,315 actual columns, 5,929 chunks and
10,260,535 solid voxels across 12,222 sections. The direct V2
replay, actual official native codec and route audit passed; no
visual or runtime approval. The gray clay shelf still needs work.

The Calving geometry now also has two exact distinct habitat surveys,
with an optional OFF-only Bergmite test provider and no Snom activation.
See [Calving habitats](../wildlife/CALVING_HABITATS.md).
