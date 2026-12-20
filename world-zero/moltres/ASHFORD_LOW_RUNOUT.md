# Ashford Channel: low runout and two existing entrances

This combined offline variant improves a continuous 135-row stretch of
Ashford Channel around the existing lower-wash paths. No new location,
landmark, sign or resource is installed. The pale, asymmetrical rock
tread at each turn leads into a lower ash depression and a broad western
runout with crossed sediment fans, not a freestanding gray screen.

Old main-road voxels, the two signed physical retreats, the sight/bed
pins and the proposed Copper working stance retain their geometry. This
is a deliberately usable alternative, not a policy that every previous
shortest travel distance must be unchanged:

| Exact shortest dry segment | Original | Candidate |
|---|---:|---:|
| Numel to Cinderline | 1,857 | 1,857 |
| Numel to lower wash | 822 | 822 |
| Lower wash to Cinderline | 1,053 | 1,035 |
| Across the old road's two wash turns | 31 | 31 |

The optional wash visit loses its 18-step travel penalty, while both
older exact north/south retreats of 29 and 26 edges remain usable.
New columns are over 400 blocks from the Cinderline target. This creates
no new entrance, trigger or access to a dungeon, no encounter gate
override, and no changes to any runtime or reward.

The offline comparison has **7,080** new runout columns (7,020
reachable) and 92,040 dry voxels joined to 829 older rock contacts. At
the near throats it changes the material of 181 original nonroad voxels,
erodes two shallow nonwalkable faces, and adds 67 rooted asymmetrical
rib blocks. Stock views show a much more grounded mid-descent
(68.5%→99.6% captured terrain); the actual high-road mouths are still
relatively sparse. **Visual HOLD:** material/relief continuity at the
distant gray edge needs further work, and no native player has walked
the new terrain. Exact block data and an offline visual improvement do
not authorize mounting it.

```sh
python3 -B world-zero/moltres/ashford_runout.py \
  --terrain EXACT_CANONICAL_GEOMETRY --mask PINNED_CONTINENTAL_MASK \
  --out NEW_REVIEW_DIRECTORY --server-jar PINNED_MOJANG_1_21_1_JAR
ORIGINS_TERRAIN=EXACT_CANONICAL_GEOMETRY python3 -B -m unittest discover \
  -s world-zero/moltres -p test_ashford_wash_entrances.py -v
ORIGINS_TERRAIN=EXACT_CANONICAL_GEOMETRY ORIGINS_MASK=PINNED_CONTINENTAL_MASK \
ORIGINS_MOJANG_JAR=PINNED_MOJANG_1_21_1_JAR python3 -B -m unittest discover \
  -s world-zero/moltres -p test_ashford_runout.py -v
```

The [scoped receipt](../qa/evidence/Ashford-Low-Runout-Offline.json)
records both old and new graph measurements. No server, client session,
existing save, NPC, Copper placement or Pokémon is involved. This is a
local comparison ZIP only; never replace live region files with it.
