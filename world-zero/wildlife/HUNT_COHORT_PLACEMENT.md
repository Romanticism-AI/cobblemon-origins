# Alpha I primary hunt cohorts, ecology and progression proposals

This is a complete editable *placement backlog*, not 106 installed spawn
areas. It carries the exact 90-family Stage II roster and one primary
candidate per eligible realm-family pair (106). It does not promote
agent-reviewed or pending species, does not allocate Wild Only evolutions,
and deliberately avoids new micro-place names where the terrain has not
been authored. Individual habitat proposals attach to major existing
districts and are intended to be clustered into believable terrain.

| Realm | Lv 1–3 | Lv 4–6 | Lv 7–10 | Total |
|---|---:|---:|---:|---:|
| Articuno | 13 | 11 | 11 | 35 |
| Zapdos | 13 | 13 | 13 | 39 |
| Moltres | 12 | 10 | 10 | 32 |

Every band in every realm has a candidate from all six classes, and every
realm has at least one candidate at each exact level 1–10. This is a
distribution target, not evidence that all six class implementations work.
Level 10 here is an ordinary late hunt target, never a boss or prerequisite
for the Level 10 gate. No rare item is required for progression.
Temperament is proposed ecological behavior: passive, defensive, skittish
or aggressive. It is not a native AI switch. Arrival approaches only
include passive/skittish proposals; a future geometry check must place all
habitat beds outside the protected sanctuary and routes.

The planner preserves 25 previously surveyed primary site/level pairs and
one exact F005 fishing candidate (L3); those receipts are separate maps and
are not blanket approval. 78 rows are unlocated proposals. Two rows require
a new site entirely: a Diglett clay recess in Zapdos failed visual context
review, and an Ekans ash shelf in Moltres was held for visual shortcomings.
Neither is to be treated as a physical spawn ready for installation. The
specific planned level/niche stays a design goal. Some species may have
secondary surveyed habitats (e.g. Bergmite) that are not counted twice.

Next: each unlocated proposal needs actual distinct geometry, dry reach,
visibility and escape route; shared low-risk and natural resource corridors
should be designed alongside it. A dense simulation still needs spawn
budget, combat behavior, cadence, capture and native drop authority. A
successful compiler provides none of these.

```sh
ORIGINS_STAGE_II_CATALOG=EXACT_CATALOG python3 -B world-zero/wildlife/test_hunt_cohort_placement.py
python3 -B world-zero/wildlife/hunt_cohort_placement.py --catalog EXACT_CATALOG --out ABSENT_REPORT.json
```
