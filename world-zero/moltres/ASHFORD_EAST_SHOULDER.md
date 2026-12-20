# Ashford Channel — east shoulder, review only

A continuous 78-row dry flank along **existing Ashford Channel**, south of
Dove Gully and still on the Emberwell–Cinderline route. It is not another
named micro-location, new player shortcut, spawn, hunt, boss, or resource.
On the precise old geometry the accessible eastern rim above this part of
the road faced no authored foreground. The addition extends only into
uncharted columns immediately east, sloping down across a diagonal ash
draw between tuff and darker basalt/blackstone bands. There is no fluid,
deck, building, collectible marker, or modification to the old road.

| Measured offline | Result |
|---|---:|
| New dry columns | 1,662 |
| New columns reachable within the local dry stance graph | 1,633 |
| Added dry blocks, none replacing previous voxels | 18,282 |
| Existing signed road stances retained | 183 |
| Exact original checkpoint-distance comparisons retained | 49 |
| Existing authored rock contacts supporting the addition | 530 |
| Former empty downward near-bank rays newly hitting solid addition | 8 of 15 |

The [read-only receipt](../qa/evidence/Ashford-East-Shoulder-Offline.json)
pins the current canonical geometry and the window-only export. Mojang
1.21.1 decoded two local regions, 41 chunks, 89 sections and 45,270
dry blocks, including the old reference window. This isn't a complete
world export or a copy to install over existing region files.

**Visual HOLD.** Matched offline player-eye ray previews use the exact
stock 1.21.1 textures. The two east-rim views change from 0% authored
foreground to 42% and 59%, while looking forward on the road remains 70%.
The shallow sightline can still run over an unbuilt horizon and the
outer strata need a connection to larger geography. Geometry is verified,
not visual approval or a native client test.

```sh
python3 -B world-zero/moltres/ashford_east_shoulder.py \
  --bundle EXACT_CANONICAL_GEOMETRY_ZIP --mask PINNED_CONTINENTAL_MASK \
  --server-jar PINNED_MOJANG_1_21_1_JAR --out NEW_DIR
ORIGINS_GEOMETRY=EXACT_CANONICAL_GEOMETRY_ZIP python3 -B -m unittest discover \
  -s world-zero/moltres -p test_ashford_east_shoulder.py -v
```

No default builder or runtime uses this study. It does not add a site ID
or population. Keep it unmounted.
