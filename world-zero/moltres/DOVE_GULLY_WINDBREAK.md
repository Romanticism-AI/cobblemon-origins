# Dove Gully Windbreak

A continuous, optional addition on the west side of the Dove Gully bank in
the Moltres approach to Cinderline Quarry. This is actual voxel terrain:
a windward basalt shoulder above a lower ash draw, a longer southern shoulder
and a pale seam that crosses the slope. The two shoulders connect back
through the older bank to Ashford Road. The terraces follow the bank's height
at the existing seam instead of putting a new freestanding mound in the road.
Nothing is placed on the original route.

The 4,040 new columns are reachable from the ash draw. The provisional
survey footprint at `(-1710,104,877)` has 21 level, three-block-clear stances.
All 12 horizontal eye rays from this provisional stance meet authored relief
at 4.5–9.815 blocks without crossing unauthored terrain; that is a **local**
shelter observation. It does not prove a sightline from Ashford Road, client
visual quality, or a suitable difficulty/population. The Windbreak remains a
terrain candidate, not a live hunt or approved species assignment.
A separate approximate stock-texture view from ground height exposed
repetitive terracotta faces and an abrupt high-side profile. Those are
visual work items, not reasons to change the verified path or to add a
population before reviewing the space in a real client.

| Dry lane | Ashford Road stance | Original bank entry | Verified geometric distance |
|---|---|---|---:|
| North shoulder | `(-1586,95,872)` | `(-1686,120,866)` | 165 steps |
| South shoulder | `(-1594,95,884)` | `(-1684,114,893)` | 157 steps |

Both 1-block-grade lanes work in both directions while every non-survey
stance on the other lane is blocked. Each lane must cross the new bank seam
within its own shoulder window. The 322-edge road-to-road path through the
draw does not shorten any of the 81 checked existing road-distance pairs.
All 61,096 inherited columns remain untouched. The offline combination
supports only stable solid blocks and installs no hooks, resource nodes,
Pokémon, boss, XP rules, faction effects or terrain in the runtime.

## Reproduce from the current repository

Use the outputs of [Ashford Channel](ASHFORD_CHANNEL.md) and the
[existing west bank candidate](DOVE_GULLY_WEST_BANK.md). No archived player
fixture is needed. The compiler checks exact input hashes and a strict
Moltres mask before exporting its one additive sparse job.

```sh
T=/path/to/source-build
python -B world-zero/moltres/dove_gully_windbreak.py \
  --mask "$T/Continental-Masks.json.gz" \
  --redwash "$T/Redwash-Quarry-Sparse-Job.json" \
  --ashford "$T/ashford" --bank "$T/bank/dove-gully-bank-job.json" \
  --out "$T/windbreak"
ORIGINS_WINDBREAK_INPUTS="$T" python -B world-zero/moltres/test_dove_gully_windbreak.py -v
python -B world-zero/platform/offline_anvil.py \
  --mask "$T/Continental-Masks.json.gz" --job-dir "$T/ashford" \
  --job "$T/Redwash-Quarry-Sparse-Job.json" \
  --job "$T/bank/dove-gully-bank-job.json" \
  --job "$T/windbreak/Dove-Gully-Windbreak-Sparse-Job.json" \
  --output "$T/Dove-Gully-Windbreak-Review-OFF.zip"
python -B world-zero/qa/verify_anvil_with_minecraft.py \
  "$T/Dove-Gully-Windbreak-Review-OFF.zip" --server-jar PINNED_MOJANG_1_21_1_JAR
```

See the [scoped offline evidence](../qa/evidence/Dove-Gully-Windbreak-Offline.json).
The Mojang reader accepted 393 chunks, 855 sections and 526,551 dry blocks
in the **combined geometry archive**. This is not a save, runtime, client
walk or deployment. Do not install over an existing world.
