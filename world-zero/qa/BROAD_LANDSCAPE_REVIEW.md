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
