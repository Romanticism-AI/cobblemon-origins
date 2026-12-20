# Splitbasalt Run — early Moltres hunt review

A broad set of broken basalt shoulders on the west side of the Ashford
Channel campaign road. Tuff in the low drainage collects under fractured
calcite and andesite along the cold side of the old lava cut. The warm
terracotta road retains its original grade, silhouette and blocks.

The optional side trip is a proposed **Level 3 base Sandshrew F083**
habitat. The exact registry assigns the root to Moltres and proposes
Guardian. This is the Ground base form, not Alolan Sandshrew, and neither
the role nor the proposed encounter is promoted here. It does not move
the signed later Geodude hunt. The 3×3, three-block-clear bed is all
friable tuff. Players can see its center from the lower lip and take a
separate 18-step dry turn around the basalt rib to regroup out of sight.
There is no cave gate, equipment challenge or boss.

| Measured route | Dry steps |
|---|---:|
| Scoria Foothills → Cinderline direct | 1,893 |
| Ember Scrape → Cinderline direct | 1,851 |
| Scoria Foothills → proposed hunt stance | 975 |
| Ember Scrape → proposed hunt stance | 933 |
| Hunt stance → Cinderline Quarry | 968 |
| Old road anchor → proposed hunt stance | 25 |

The stop adds 50 dry edges to either original through-route when visited,
not zero-distance travel. No existing route is shorter or blocked: only
one native edge joins the two layers, and 20,662 earlier connected stance
distances in the changed region are unchanged. The candidate adds 3,875
entirely new terrain columns and 57,460 native blocks; 3,568 surface
positions are reachable. The exact layout has no runtime pack or mobs,
drops, resource, profession, progression or unlock effects.

```sh
python3 -B world-zero/continental/splitbasalt_run.py EXACT_LATE_REVIEW.zip \
  Continental-Masks.json.gz EXACT_STAGE_II.json EXACT_COBBLEMON.jar SPLITBASALT_REVIEW.zip \
  --codec SPLITBASALT_CODEC.zip --route-proof SPLITBASALT_ROUTE_PROOF.json
python3 -B world-zero/continental/test_splitbasalt_run.py EXACT_LATE_REVIEW.zip SPLITBASALT_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py SPLITBASALT_CODEC.zip \
  --server-jar PINNED_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_splitbasalt_run.py -- \
  EXACT_LATE_REVIEW.zip SPLITBASALT_REVIEW.zip STOCK_1_21_1_CLIENT_JAR REVIEW_DIR
```

Do not install: exact detached terrain and stock-textured Blender images
only. The large landform resolves the formerly invisible side branch,
but the far ridged glare still reads strongly stepped. The geometry does
not certify native client navigation, ambiance, natural spawn or AI.
