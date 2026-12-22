# Rushwater Marsh Backswale — actual shallow slow-water niche (OFF)

Separate direct successor of exact Rimewood+wet72 archive `e56e586c…`.
Native candidate `634e863b772e1933a68f5a5699ff2c46e35365c79398818dcf4c0e770924f601`.
Hand-sited inside the actual unused dry Rushwater trough north of original
F059 Spearow and Stormfern field; no unrelated ocean rectangle or new terrain
island. Existing ninety tuff tops converted to one-source-layer shallow
still water with a separate 25-column central 2-deep source pocket.
No mineral cap cuts needed. Exact 34 existing lateral rim columns and
all source floors remain intact. Hand-sited 51 dry material-only changes
form dark podzol around a four-block fallen spruce, thin clay strips along
the low wet edge and moist moss on the mineral bank, with 15 rooted ferns.
The four horizontal native log states are actual **spruce_log[axis=x]**,
not a line of vertically oriented log props. Native orientation encoded
and independently decoded. All other 54 regions and all untouched
native packet bytes exact, one region r.1.1 changed, four existing packets
89/90/121/122. No old block removal, no old tree replacement, no new
registered resource host or loot.

Native source-water scopes are independent: old five Meltwater fishing
sources, 108 Rimewood and 115 Rushwater marsh remain separately constrained
by exact coordinate and level=0. Separate strict horizontal log positions
cannot activate through either old water flag. Four independent codec test
groups refuse wrong position/depth/scope, axis and unchanged existing
vertical-log behavior. All 72 old protected site body/retreat/ray raw
witnesses independently verified, 19,141 exact protected cells, **42 signed
campaign routes** and **144 original home-to-bed-and-observer distances**
byte-value exact. Physical balance remains 24/24/24; no newly active slots.
Old fishing bank paths 1673/1670 and Rimewood bank paths 3178/3183 unchanged.
All 228 source water cells rejected as dry feet support. New true marsh
observer home 656 edges, dry woodland bed 637. Local home anchor
(Rushwater Flats)→old prior bed/observer routes remain 59/49 steps; new
observer/woodland bed 71/62. Independent dry observer retreats, actual
solid-only first-hit surface ray. Native changed-packet reader independently
passes 4 chunks/8 sections/6,421 dry blocks/115 exact sources/4 axis=x logs.
Full candidate and fixture independently reproduced byte-identically.

## Static species review

F045 Lotad L2 signed Rushwater Flats still shallow vegetated basin:
actual released native `canWalkOnWater=true` declaration and standard
body dimensions fit the exact source surface with required air above and
source water below. No underwater breathing inference and no dry player
footing. F057 Shroomish L2 signed decaying logs at marsh margin: actual
released `avoidsWater=true`, conservative standard dry body footprint and
dry path away from water beside real fallen log. Both agent-reviewed
static alternatives only; one mutually exclusive old Rushwater Flats
capacity slot under a future separately reviewed scope, after old
durable absence. No actual spawn/capture, no fishing expansion, no native
swimming or visual approval. F003 Magikarp fishing and other held
water/niche species not silently enrolled. Stage33 unchanged.

```
python -B world-zero/zapdos/rushwater_marsh_backswale.py wet72-rimewood.zip marsh.zip marsh-codec.zip
python -B world-zero/qa/test_rushwater_marsh_codec.py
python -B world-zero/qa/verify_rushwater_marsh_codec.py marsh-codec.zip --server-jar SERVER.jar
python -B world-zero/qa/verify_rushwater_marsh_global.py wet72-rimewood.zip marsh.zip SIGNED.json OLD72-COVERAGE.json commercial.zip OLD-POLICY.json starter.zip mid.zip late.zip capacity.zip fans.zip moraine.zip articuno-late.zip
python -B world-zero/wildlife/renewable_population/rushwater_marsh_ecology.py wet72-rimewood.zip marsh.zip CATALOG.json COBBLEMON.jar HELD47-ECOLOGY.json
```
