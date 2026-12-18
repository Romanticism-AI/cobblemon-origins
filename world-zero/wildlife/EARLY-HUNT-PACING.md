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

### Larger Moltres landform trial: distinct, not ready to place

A separate **Shearwash Draw** study farther along the original corridor
tested a dry drainage bend and dark basalt crest at landscape scale.
It fits 1,499 irregular columns, with a single connection reached from
a signed Ashford road vertex by 16 existing dry steps; the proposal adds
no through shortcut. All 313,532 observed old voxel states, the signed
old roads and resource terrain stayed exact. Both optional inner treads
were kept. These are offline Anvil and route measurements, not bot walks
or acceptance of an encounter.

In V1, eight sampled pale rays in the interior remained air for 140
blocks even using the complete existing terrain. A separate V2 redirected
the far fan and caught all eight rays without adding columns or moving
the old road. Pale sky pixels in the same offline render dropped about
77%, and an entrance tread became visible nine steps down the old bank,
but not directly from the road. The triangle-like crest still looks
too simple and the interior became more confined. Dry cardinal reach
away from the signed treads decreased from 1,467 to 1,218 columns.
**Neither version is installed.** Do not promote by comparing the
pixel count or geometry alone. Keep the original route; the next useful
quality work is at a sanctuary or a distinctly legible new landform,
not a third patch to force a hunt here.

### Ashford foreground: do not use a detached bank as a habitat

Later matched player-eye reviews reproduced one cause in **the exact
staged save**, not just in a screenshot: the Overworld preset generates
air in unfinished columns, so adding a strip beside the road can expose
an apparent floating edge even when its internal slopes are dry and
playable. The distant grey sky in the offline renderer is not evidence
about client fog or the final world generator. At the near bend, the
original route still has a genuine basalt shoulder roughly 698 edges
from Ember Scrape and 1,159 from Cinderline.

Further designs attached the footing to that basalt rather than using
an isolated mound. The broadest analysis covered a tapered envelope
of 8,407 columns, preserved the 1,307 old occupied columns, and tested
a continuous foundation on the 7,100 empty columns. It still gave
sharp fins in the forward view, a grey end aperture at the drainage
turn and a repetitive terrace in the reverse view. The tests preserved
the 1,857-edge through route and the known Copper hosts but did not
make a natural or discoverable hunt. These trials remain out of the
release. Only reconsider this site once a coherent continuous slope
frames the wash from normal walking height; do not add markers, mobs or
loot to compensate for a hidden approach.
