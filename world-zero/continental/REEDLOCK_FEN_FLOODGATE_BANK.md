# Reedlock Fen — dry floodgate bank V5 (Zapdos, OFF)

A continuous lower floodplain beside the existing public freight/levee
route between Rushwater and Reedglass. Unlike the two bird hunts already
on the earlier route, this is a sheltered dry bramble opening for provisional
level-three Weedle (F062). The ecological registry assigns Weedle to
Zapdos, agent-reviewed only. The scene expands an existing named region,
not another isolated map micro-label.

The landscape is a graded alluvial bank with unequal lobes, a meandering
**dry clay scour** and mossy drained shelves. Eight individually located
short spreading spruce profiles, low rooted bramble shapes, ferns and
grass provide understory, while a pale dry tuff glade stays open for the
actual habitat bed. No live water, runtime resource or plant harvesting
is implied by these materials.

The focal ruin is a real former flood-control crossing, distinct from
the Articuno shelter. A stepped stone-brick/tuff culvert has supported
masonry arch bands, an elevated walkable deck, two battered gate
cheeks, a spanning head with old timber winch lintel, a static copper
detail and remnants of shutter timber. The low masonry carries localized
moss stains. There are no text-marker entities, interactive controls,
new ore nodes, or ornamental posts standing unsupported.

## Exact later native predecessor

This candidate is specifically additive to the exact 55-region
`dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818`
habitat-successor archive, not the smaller canonical baseline. Prior
composition evidence is kept intact as a nested sibling. This review
does not accept, install, stack or silently change later regional variants.

- 4,882 new irregular columns / 57,625 additive native blocks,
  rooted through 691 old face contacts; 4,778 accessible new surface
  columns in the conservative local dry graph. Eight trees carry 673
  new native tree voxels, plus distinct low rooted bramble shapes and
  actual ferns/grass.
- Existing direct Rushwater Spearow → Reedglass route remains
  **1,542** dry edges exactly. The new F062 bed lies **599** from
  Spearow and **1,037** from Reedglass, a 94-edge optional detour.
  All 67,395 prior reachable stance addresses and distances remain
  exact from **both** old anchors in the local native dry model.
- A 3×3 clear supported bed, a distinct supported observation tread,
  and independent 76/67-edge north/south retreat paths. The paths are
  individually reciprocal even when the bed and the other lane are blocked.
- A genuine 19-edge straight cardinal traversal of the deck and
  approach, including all 20 consecutive supported stances; midpoint
  is 20 steps from the new observer. The dry underpass is independently
  traversable in six exact steps beneath the deck.
- Native optical first-hit verification of the same copper mechanism
  from the two signed old road stances and the old bank observer.
  Actual eye views test these three earlier stances, plus candidate-only
  dry glade, gate approach and underpass viewpoints.
- Entire native campaign graph preserves all 42 signed route distances.
  All 54 unrelated regional archive members remain byte-identical, while
  11,676 prior native voxels in the changed packets retain exact material.
  Official Mojang 1.21.1 changed-packet codec: 34 chunks / 67 sections /
  69,301 dry blocks. Final build and changed-packet fixture repeat
  byte-identically.

## Visual iteration and limits

V1 was rejected for thin isolated structural pillars. V2 rebuilt them
as battered masonry walls, arch head, stone ribs and a real bridge.
V3 replaced the monotonous moss-covered crater with a native dry
glade at natural grade, root nooks and peripheral ferns. A direct
walk audit then exposed V3's two-block west bridge approach lip;
V4 grades that exact tread so both decks are actually connected.
V5 adds 26 intentional material-only masonry changes (wetland moss
at the lower feet, contrasting timber mechanism and worn stone
shoulders). Independent native packet comparison of V4→V5 verifies
unchanged occupied voxel keys/passability.

**VISUAL HOLD:** the bridge is unmistakably actual geometry, its
underpass has a readable arch and the glade has identifiable
vegetation/ground composition. The original public road still has
generic gray surfaces and sparse old stone posts. The masonry
mechanism appears somewhat block-heavy from its close eye view,
and the older terrain's blank horizon is still visible in parts.
This is a concrete scene correction, not artist-approved final
quality or actual Minecraft-client/player testing. No live spawn,
reward, AI, professions, water, gameplay or activation is enabled.
Do not deploy a second F062 habitat alongside later alternatives.

## Reproduce the review without a server

```sh
python3 -B world-zero/continental/reedlock_fen_floodgate_bank.py \
  habitat-successor.zip Continental-Masks.json.gz catalog.json \
  Reedlock-Fen-V5-DO-NOT-INSTALL.zip fen-codec.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py \
  fen-codec.zip --server-jar server.jar
python3 -B world-zero/qa/verify_reedlock_fen_floodgate_bank.py \
  habitat-successor.zip Reedlock-Fen-V5-DO-NOT-INSTALL.zip \
  Late-Three-Realm-Routes.json
```

- Exact habitat predecessor: `dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818`
- Exact late signed route witness: `bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93`
- Continental mask: `6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658`
- Stage II catalog: `4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2`
- V5 native review: `9b580347b744c28c5c33d4201fe62603a29fb53141564143bec85c927e7947c8`
- V5 changed codec: `8297ddffcff210c972a4291d3f14d683b2ae7c30cd2c0e48fbb66768e54e45ee`

Only source, the evidence receipt and exact visual-frame hashes remain
in Git; no generated world binary, redundant backup or production
installation is part of this review.
