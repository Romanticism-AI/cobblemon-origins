# ORIGINS continental geography

This is a **production-intent reservation and travel contract**, not a playable continent and not a scaling-up of a Lab. Existing Lab coordinates remain exactly where they are. None of these global feet coordinates assigns a spawn, gathering node, boss, landmark or travel service in an active world.

- **Stillwing Range (Articuno):** bands of glacial scree, fir and high ice. The early freight path follows the moraine; one later branch crosses the moraine instead of circling its protected side. The summit is inland, not against a straight cut.
- **Stormlee Coast (Zapdos):** outlet river becomes a marsh and then estuary. The lower freight route may need piling and high water infrastructure; the shorter exposed middle alternate uses the basalt crest. The higher district loops up to the weather table.
- **Emberwell Basin (Moltres):** a low wash feeds an arid contour route; the faster middle alternate crosses the Cinder Rim, while the freight trail bends through quarry drifts. The late route rises east above the basin. The neutral meeting place sits across the Redwater Divide.
- **The Confluence:** a central connector reserved separately. Going there is not required for leveling. Each starter is reachable from the neutral route in the map graph; production routes must make the territorial transitions physically readable.

The bounded envelope is 5,600 × 5,600 (**31.36 km²** envelope). It is just storage metadata, not a generated square. Each realm's irregular column mask is side-connected and does not overlap its neighbors. Nominal realm reservations are 6.974 / 6.423 / 7.125 km². The grade-screened dry area estimate samples the natural raster every 28 blocks (6.70 / 6.13 / 7.01 km²); it is not a count of physically walkable voxels. Internal canopy, steep terrain, present-day accessibility, combat, detours, and shortcuts beyond the planned loop are not simulated.

## Measured mandatory pace

| Realm | Lv3 from starter | Lv6 from starter | Lv10 from starter |
|---|---:|---:|---:|
| Articuno | 6:11 | 12:37 | 18:59 |
| Zapdos | 6:52 | 13:30 | 20:38 |
| Moltres | 6:02 | 12:44 | 19:37 |

Pace models a traversal-only, no-sprint walk at 4.317 blocks/s plus route-specific friction. Elevation changes, wet contacts, connector travel, and the three optional middle branches are reported separately. Proposed corridor feet grades are planning endpoints; the `height_review` values flag where cutting, terracing, bridging, or moving the route remains unresolved. Crossing coordinates are genuine raster crossings, not proven bridges. A future authored delivery must verify actual walking at repeated eyes/player height, not move LAB data to a reserved area based solely on a positive mask bit.

## Exports

```sh
python3 world-zero/continental/continental.py --out build/continent
python3 world-zero/continental/test_continental.py
python3 world-zero/continental/moraine_seam.py --mask build/continent/Continental-Masks.json.gz --out build/continent
```

Mask schema is `origins.world-zero.sparse-mask.v1`, with a signed chunk address and exactly 16 X-mask rows per nonempty chunk. Data is compact gzip JSON, with only assigned realm cells; the separately reported neutral connector reserve is not deposited into any realm build mask. `Continental-Relief.svg` is a planning raster, not rendered in-game art.

The sparse-job companion is a **single bounded proof**, Moraine Shelf Seam, separate from existing labs and no server activation. It authorizes no insertion: it only defines reviewed dry cells for a private test build. At final geometry review it contains 7,195 column tops (7,185 directly reachable from entry in the geometry walk test), 227 physical dry moves end-to-end and a walkable lookout spur. It checks the exact decompressed mask's SHA-256 and emits less than 4,096 block placements per chunk. It is not a new sanctuary, nor the full completed continental map.
