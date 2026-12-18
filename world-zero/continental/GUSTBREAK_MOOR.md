# Gustbreak Moor · private Zapdos terrain

Gustbreak adds a broad dry wind shelf and a lower eroded tuff contour east
of the existing Galespine road. A dark raised basalt shoulder and its exposed
mineral spine are distinct from the sheltered moss pockets and wind-short
native spruce. Eight roots are individually placed among three lee pockets;
the exposed spine remains treeless. The Split Gauge is a pair of local
basalt fins, inset calcite and a small timber/copper datum off the upper
path. There is no supposed water, resource node, encounter, or gameplay
placement. The exact X/Z work mask is the existing Zapdos reserve.

The two road contacts are (2166,146,-919) and (2239,142,-711), respectively
339 and 56 geometry steps from the existing Galespine reference. The upper
wind shelf (456 steps between junctions) and lower dry cleft (358) share
only their junction ends. Both linked paths have reciprocal one-block
grade and headroom checks. The connected ground calculation visits only
clear floor-height positions, not canopy or mineral fin tops. It finds
35,257 across 35,640 new occupied columns. The Split Gauge receives an exact
first-solid sightline from the high path. These are offline geometry
witnesses, not verified native walking or graphical approval.

The terrain is a strict additive native-region variant of the exact six:
it occupies only previous-empty columns, touches existing roads exactly at
the two intended interfaces, and preserves untouched compressed chunk bytes.
The native write is confined to existing region name `r.4.-2.mca` without
changing Splitreed's exact separate `r.1.1.mca`. The script requires their
pins separately and does not compose or modify them. Use a fresh output folder,
never a game save:

```sh
mkdir review-gustbreak
python -B world-zero/continental/gustbreak_moor.py \
 --world world-zero \
 --six review-input/ORIGINS-Private-Reviewed-Six-Geometry.zip \
 --splitreed review-input/Splitreed-Region.zip \
 --mask review-input/Continental-Masks.json.gz \
 --out review-gustbreak/Gustbreak-Moor-Private.zip \
 --audit-out review-gustbreak/Gustbreak-Anvil-Audit.zip
python -B world-zero/qa/verify_anvil_with_minecraft.py \
 review-gustbreak/Gustbreak-Anvil-Audit.zip --java "$JAVA21" --server-jar "$PINNED_MOJANG_JAR"
python -B world-zero/continental/gustbreak_review.py --world world-zero \
 --archive review-gustbreak/Gustbreak-Moor-Private.zip --out review-gustbreak/Gustbreak-Native-Plan.png
```

The vanilla decoder command loads Mojang's registry, Anvil and block-state
classes offline. It does not start the Minecraft game/server. The PNG plots
the actual top blocks; missing terrain stays blank. It is not Minecraft
footage, does not validate an on-foot vista, and leaves the dry lack of
authorship between the road and the optional moor visible.
