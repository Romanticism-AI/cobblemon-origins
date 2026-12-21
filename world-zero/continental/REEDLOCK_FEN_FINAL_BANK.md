# Reedlock Fen — southern floodgate bank on the final reviewed parent V2

The older 4,882-column F062 sibling was authored from `dc8`, **not** the
later 55-region final parent. Exact collision preflight found 8,412
already occupied native voxels there. Blindly clipping those cells
would shorten or block 813 and 605 reachable old stance distances
from the two earlier local anchors. It is therefore rejected as a
composition input; see the separate sibling-conflict receipt.

This is a differently sited landform authored directly against
`bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c`.
The final preserved northern bank ends around z449. The new lower
southern dry scour grades beside that exact existing edge, retaining
its old steep levee lip, and has two carefully authored ramps at real
old shore feet (z460/482). The old public road and all later northern
ecology/topology remain unchanged. Focal sluice architecture,
observation tread and the F062 dry habitat were resited rather than
copied or cut out of the overlapping sibling.

The seven hand-sited wetland tree shapes, low bramble/root cover,
moss/fern/grass patches, open dry tuff glade and layered lower bank
extend the existing region. The focal former floodgate comprises
battered masonry abutments, a real graded bridge, open dry clay
culvert, stone arch head, timber winch lintel and old copper detail.
The original too-low arch soffit was corrected by native path audit,
not cosmetic rendering. No water, new resource stock or live
interactive gate mechanic is enabled. F062 Weedle remains a
level-three ecology proposal only; do not install or duplicate it.

## Actual final-parent geometry and progression

- 3,044 irregular, previously unoccupied rooted columns / 35,434 new
  native blocks, with 457 old root contacts and 2,978 accessible
  new ground columns. Seven hand-profiled trees add 512 native
  tree voxels, plus ground flora and low root shelters.
- Rushwater Spearow → Reedglass stays exactly 1,542 shortest dry
  edges. New bed is 571 edges after Spearow and 1,045 before
  Reedglass, an optional 74-edge detour. All 69,717 previous local
  stance addresses and distances remain identical from both anchors.
- New actual three-by-three clear supported bed, signed observation
  ray and separate reciprocal 41/60-edge retreat paths. The old
  road and resource surfaces are not altered.
- True graded crossing: exactly 20 cardinal moves across connected
  deck and approach, and six independently traversable dry moves
  under the bridge. The copper mechanism is the actual first-hit
  witness from both old shore tie stances and the south public road.
  North public-road view is blocked by an existing preserved pillar,
  not represented as visible.
- Full native graph preserves all 42 signed campaign distances.
  All 54 other region members are byte-identical; 7,505 original
  native voxels in affected packets retained. Existing parent
  composition metadata is retained intact. Official Mojang
  1.21.1 reader: 23 changed chunks, 41 sections, 42,939 dry blocks.
  Final review and codec fixture repeat byte-for-byte.
- Separate root absolute canonical runtime-block audit passed:
  all 1,735 fixed predicate occurrences / 1,217 unique predicates
  exactly unchanged, with no missing chunks or truth/material drift.

## Visual review

Exact matched stock-texture eyes at both old shore ties and the
south public road show the former blank terrain has been replaced
with actual connected terrain, a focal floodgate and canopy.
Candidate-only supported eyes at the real bed, gate and underpass
show the new playable geometry without pretending those feet existed
in the parent.

**VISUAL HOLD:** meaningful terrain and the gate are present, but old
road/horizon quality and the heavy close-up arch silhouette remain
below final art standard. The northern public road is still partially
screened by the earlier pillar. Stock-eye geometry render is not a
Minecraft-client screenshot, actual combat or visual user approval.
This review is not installed, does not activate native spawning, and
does not claim the prior Articuno/Moltres siblings have been integrated.

## Offline reproduction

```sh
python3 -B world-zero/continental/reedlock_fen_final_bank.py \
  final-iceglass.zip Continental-Masks.json.gz catalog.json \
  Reedlock-Fen-Final-V2-DO-NOT-INSTALL.zip fen-codec.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py \
  fen-codec.zip --server-jar server.jar
python3 -B world-zero/qa/verify_reedlock_fen_final_bank.py \
  final-iceglass.zip Reedlock-Fen-Final-V2-DO-NOT-INSTALL.zip \
  Late-Three-Realm-Routes.json
```

- Final parent: `bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c`
- Exact signed route witness: `bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93`
- Continental mask: `6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658`
- Stage II catalogue: `4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2`
- Exact V2 review: `24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9`
- Exact V2 changed-packet codec: `9045c44eafb3ae9d513bf95d7ce5e89783c330f42b3996d38760f6c306cb5307`

No generated world binaries or backups committed. This source and
the exact evidence preserve the reconstructable parent lineage.
