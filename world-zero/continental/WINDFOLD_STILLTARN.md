# Windfold Stilltarn — dry terrain and separate static-source review

A small catchwater north-west of Windfold in the actual East Thunderhead
runoff swale. It is not a level pool dropped on a hillside: its irregular
509-column plan follows the bend of the inherited low channel; an uphill
drain leads towards the clay bed; an asymmetric retaining lip crosses
the lower end. The dry overflow trace falls from 74 to 70 towards the
natural southwest valley. The rim is one block above the proposed
level-0 fluid blocks at Y73. The bed grades from one block to five
blocks below the equilibrium surface. Three irregular wind-bent trees
cover portions of the rising east shore; exposed rock and porous tuff
keep the opposite bank open and show the direction of catchment.

The retained optional dry geometry removes 1,260 native new-substrate
voxels and adds 556 in 11 chunk packets of the one exact region
`region/r.4.-3.mca`. The three original campaign packets in that region,
all other regions, and all Stormfern circuit geometry are byte-identical
to the specified source. The actual dry watch stance is 169 ordinary
one-block-or-less steps from the Windfold trail; its proof does not
walk through potential water. The exact dry replay retains all 42 signed
distances to the 21 existing destinations. Both archives rebuild byte-for-byte. No signs, fishing spots, gameplay,
vegetation spawner, EULA, native session, or real-player test.

## Two deliberately separate outputs

- Dry review: exact 55-region Anvil archive, no water states added.
  SHA256 `cccf5db6bcefa5e34e84c0666e4577affeae45abfba460aefcb11f632371e3a4`.
- Static source example: only the one changed native region and a
  proof JSON, no world metadata. Exactly 1,550 level-0 source blocks
  occupy a known air volume. Every horizontal and bottom exposed face
  is physically bounded by another source cube or a verified solid;
  the top is open. No fluid or block tick is queued. It is **not an
  installable save**, and this is not an observation of water spreading,
  long-run hydration, or a fishing test.
  SHA256 `9ac2f778b9c993c74c67e1f53b306c2d2dae29158809997a5954ff4f261c212f`.

The source encoder reuses the already-reviewed Fulgar palette sentinel
codec with an exact, narrower region guard. An independent read checks
the level-0 block state against the Mojang registry, the non-water
positions against the dry ancestor, and the actual dry approach.
The official region-reader fixtures contain only that changed region.
Both visual alternatives reconstruct real Anvil voxels and the actual
water footprint, with the stock texture and a fixed review tint. This
is not Minecraft's lighting, water model, fog, animation, or a live
test. Cliffs behind the tarn still read too uniform, so remain on hold.

```sh
python3 -B world-zero/continental/windfold_stilltarn.py \
  STORMFERN_REVIEW_OFF.zip TARN_DRY_OFF.zip --wet TARN_ONE_REGION_STATIC.zip
python3 -B world-zero/qa/verify_windfold_stilltarn.py \
  EXACT_LATE_REVIEW.zip STORMFERN_REVIEW_OFF.zip TARN_DRY_OFF.zip \
  TARN_ONE_REGION_STATIC.zip EXACT_LATE_ROUTES.json EXACT_MOJANG_1_21_1.jar
blender -b --python-exit-code 1 --python world-zero/art/render_windfold_stilltarn_eyes.py -- \
  TARN_DRY_OFF.zip TARN_ONE_REGION_STATIC.zip EXACT_STOCK_1_21_1.jar EYES_FOLDER
```
