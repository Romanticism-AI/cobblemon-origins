# Early hunt spacing, L2–4 — signed dry routes

These are physical shortest dry edges in the exact Twelve Fields archive
SHA-256 `83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856`.
Each edge changes height by at most one block. They are not player
completion times, a marker count, or evidence of natural spawning.
Direct segments were measured directly, not by subtracting distance to
home. The two candidates are unmarked and OFF.

| Realm | Existing early anchors from home | Remaining pre-dungeon pacing problem |
|---|---|---|
| Articuno | Swinub L3 165; Chingling L2 294; Moraine Intake 1,720 | Chingling→Moraine takes 1,756 dry edges. Starly candidate adds only two graph edges to the via-site journey. |
| Zapdos | Pidgey L2 204; Spearow L2 634; Reedglass Sluice 2,076 | Spearow→Reedglass takes 1,542. Aron L4 comes another 345 edges after the approach, so it does not fill the gap. A next position should not be a third early bird. |
| Moltres | Rhyhorn L3 198; Numel L2 236; Cinderline Quarry 2,023 | The separate starter branches do not solve the 1,857-edge Numel→Cinderline gap. The surveyed Cyndaquil L5 later is 1,390 edges beyond the Cinderline approach. |

- **Articuno, Starly L3:** existing tuff shoulder 605 edges from
  Stillwing, 512 from the nearest signed hunt and 524 from audited River
  Pith. Nine tuff supports and 27 clear cells give an observation point
  with a 5.15-block eye line. Ten downhill steps lead to the signed
  route and break that line. The distance balances rather than
  overfills the starter cluster at Frostpine. This is a candidate
  for the canonical Articuno root, not a deployed habitat.
- **Moltres, Ekans L3:** an existing tuff ash shelf 578 edges from Numel
  and 1,285 from Cinderline, about one-third into the gap, adding six dry
  edges via the site. It is 744 edges from Emberwell and 628 from the
  nearest audited Copper stance. Its nine supports, 27 air cells and
  5.33-block eye line are existing geometry. A ten-step return rises
  six blocks to the signed road; a basalt/tuff rib breaks the view.
  Favor an observation-and-retreat interaction. That teaches reading
  cover without duplicating Rhyhorn combat or mining. F070's
  Stage II assignment remains agent-reviewed, not approved for a live
  ecological spawn on the evidence here.

Neither proposal modifies terrain, atlas, progression, drops, XP,
resource footprint, or any spawn provider. Native biome matching,
actual visual readability, fights, and normal gameplay remain separate.

Machine-readable [dry distance evidence](../qa/evidence/Early-Hunt-Signed-Dry-Spacing.json)
can be rebuilt without a server:

```sh
PYTHONPATH=world-zero:world-zero/qa/gameplay:world-zero/wildlife:world-zero/qa/economy \
  python world-zero/wildlife/early_hunt_pacing.py EXACT-TWELVE-FIELDS-TERRAIN.zip
```

The program will refuse a different ZIP even if it has the same name.
A named route pair is not proof of any nearby map art or live ecology.

### Hold Moltres shelf: visual review rejected two changes

Fixed player-eye stock Blender renders, not Minecraft screenshots,
showed the road-edge turn but not a readable habitat. An eight-block
same-height material experiment protected the existing bed, retreat
and eye rays, but the basalt blended into the road and the ash read
as isolated tiles. A separate supported Lee Rib added 34 dry blocks
in 21 occupied columns while preserving all earlier voxels and the
same route, resources and sight-line witnesses. It still looked like
a stray projection from the road and crowded the observer's view.
Neither experiment belongs in the baseline build. Find a continuous
natural backdrop or stronger route-side landform; do not mistake an
identical block ray, a material swap, or a small overlay for quality.

A follow-up scan of the 20–45% bracket examined 76 dry alternatives at
17 signed road ties. The best dark backdrop visible from the stance
comprised two connected columns, and no dark backdrop had actual visible
voxels from both road approaches. The best separate fallback had a
bounded 11-step refuge and ample resource separation, but the same
visual problem. Keep this stretch a passage for now. A future proposal
should use a larger, physically rooted drainage/cut shape with a visible
approach, not rotate the hunt to another bland bed or add a waypoint.
