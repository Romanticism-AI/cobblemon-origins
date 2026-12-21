# Ashford Channel — lower floodbench extension V4 (OFF)

A broader continuous west-facing dry drainage basin expands the existing
Ashford Channel between Numel's Ember Scrape and Cinderline Quarry.
It fills former terrain void instead of inventing a new map label or
stretching the public road. The western watershed has an uneven crest,
lower eroded saddle, naturally tapering ends, fractured basalt,
weathered tuff and only two restricted ochre sediment pockets. Three
hand-shaped low collapsed-rock groups give cover to a proposed base-stage
Ekans (F070, level 3), still agent-reviewed only.

The old road, old wash bed and observation stand, and old Copper host
terrain are unchanged. No new resources, drops, loot, battle AI or spawn
provider are introduced. This would replace the older unaccepted
F070 siting study, not put a second identical species enclosure next
to it. It is a sibling of the later terrain proposals, verified only
on the exact canonical 42-region native baseline.

## Actual native geometry and progression

- 4,616 irregular newly authored columns / 77,331 additive
  blocks; 489 existing face contacts; 4,148 new reachable surface columns.
- A genuine two-way dry region on the way to the first dungeon.
  Numel → proposed bed **852** dry edges; proposed bed → Cinderline
  **1,083**. The existing direct **1,857**-edge campaign route stays exact;
  visiting this bed adds just 78.
- The old local reachable stance and distance maps from both Numel
  and Cinderline remain exact (68,184 reached from the Cinderline anchor).
  Four old signed wash approach distances stay exact.
- A 3×3 native bed with three clear overhead blocks at each stance,
  eye-to-bed line from a distinct supported new observation tread,
  16/16 shelter rays hit the terrain, and separate 54/49-edge dry
  north/south retreats. Each retreat is reciprocal with the other
  lane and bed blocked; no assumption about actual combat AI is made.
- Independent entire native archive verification preserves all 42
  global signed campaign waypoint distances, all 41 unrelated regional
  members byte-identically, and 6,356 existing voxels in the 30 changed
  packets. The official 1.21.1 Minecraft offline reader accepts the
  30 packets, 87 sections and 83,687 dry blocks.
- Final review and changed-packet fixture rebuilt byte-for-byte twice;
  the later stricter reciprocal retreat check also reproduces the same bytes.

The first broad model would have shortened one old incidental reachable
stance by two edges: rejected. Its south taper was corrected. The next
model had conspicuous repetitive diagonal terracotta stripes. The next
had overly upright rock pillars. V4 suppresses those problems with
correlated lithology fields, irregular natural rock groups, a softer
bed perimeter and an uneven far ridge.

Matched stock-texture standing-eye renders from the actual old
north road, south road and old wash observer show that the formerly
empty west-facing backdrop is now real coherent relief. A separate
candidate-only supported camera at the new bed shows the proposed
habitat. **VISUAL HOLD**: the remaining steep terraced faces, bland
near ground and original flat orange foreground are not the final
standard for the MMO. These are offline geometry previews, not
native client screenshots. The existing road remains unaltered and
requires its own future approved quality pass.

## Reproduce from exact baseline lineage

```sh
python3 -B world-zero/moltres/ashford_channel_floodbench.py \
  ORIGINS-Continental-Geometry.zip Continental-Masks.json.gz catalog.json \
  Ashford-Channel-V4-DO-NOT-INSTALL.zip Ashford-Channel-V4-codec.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py \
  Ashford-Channel-V4-codec.zip --server-jar server.jar
python3 -B world-zero/qa/verify_ashford_channel_floodbench.py \
  ORIGINS-Continental-Geometry.zip Ashford-Channel-V4-DO-NOT-INSTALL.zip \
  Region-Preview-Verification.json
```

- Baseline archive: `7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95`
- Baseline route proof: `baf1f6b8a0d584341b535552f68382e378d2a4467dcb221b5fb5246e10fea40e`
- Continental mask: `6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658`
- Stage II catalog: `4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2`
- V4 review: `9ba510028752f924a321832d5c49fd7173bbfc898de81540c1eb4ed245afd2e2`
- V4 changed codec only: `c9eed2684c10bc9705ecbcaf04905e4aab16ef8e59ba30d8e543d5b575b7f214`

No world binary or duplicate evidence archive is committed. Source and
the exact [review receipt](../qa/evidence/Ashford-Channel-Floodbench-V4-Offline.json)
are durable; installation, native gameplay and visual approval are not implied.
