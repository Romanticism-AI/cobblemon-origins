# Drop supply conservation and regional inventory pressure

## Exact scarcity, item supply and inventory pressure review (OFF)

The 13 supplementary draft family tables already specify common chances
65–75%, rare chances 5–6%, one unit per independent successful row.
No new names, rates or item identities are inferred from the approved
species notes. The source parser and the pure planner now enforce
two distinct labels/categories, one common and one lower-rate signature,
exact integer chances and one unit at both boundaries. Global labels
cannot recur across conflicting categories, including between tables.
Malformed direct policy rows refuse before any roll.

`audit_drop_supply_conservation.py` joins those 13 draft tables and 77
unchanged canonical proposal tables to the exact 106 realm-family
placement rows. This is a hypothetical fixed **10 eligible wins per
cohort**, not an inferred natural hunt rate. Every species's four joint
outcomes sum to 10,000 basis points; all supply and inventory probability
distributions conserve the exact integer weighted roll mass. The model
uses one candidate 64-unit stack per identity; duplicates of exactly
the same common reagent consolidate, but distinct signatures never do.
No actual other inventory, stack contents, live market, time, sink,
quest, vendor purchase, or XP is assumed.

| Whole proposed realm, 10 eligible wins/cohort | Expected common units | Expected rare units | Expected occupied empty-start stacks | Chance of needing >36 slots |
| --- | ---: | ---: | ---: | ---: |
| Articuno (35 cohorts) | 254.6 | 18.1 | 33.405 | 14.380% |
| Moltres (32 cohorts) | 220.1 | 16.4 | 39.080 | 82.293% |
| Zapdos (39 cohorts) | 272.1 | 19.7 | 49.769 | 99.999938% |

This exposes an item-diversity problem independent of total quantity:
Zapdos has nearly certain overflow even under this empty-inventory
illustration, while Articuno's shared Glacial Shard/Dream Dust are
expected at 37/36.5 units; Moltres's shared Heat-Treated Fiber/Rock
Fragment at 22.5/22.5, Zapdos's Meadow Fiber/Amber Plumage at 22.5/15.
In the five-win sensitivity case, Zapdos still has 99.566% theoretical
chance of >36 slots. **Do not reduce rare chances as an inventory fix.**
Rather, review a readily available voluntary storage/mailbox return and
future optional common-material uses per progression band; keep rare
signatures distinct and out of mandatory unlocks. No storage, conversion,
new price, sink, payout or rate has been implemented here.

For the early drafts, 20 eligible wins yield only 64.151% or 70.989%
chance of at least one rare at 5%/6%, respectively. A 75% common and a
5% rare yield exactly 23.75% neither, 71.25% common only, 1.25% rare
only and 3.75% both. The wider exact report contains per-family
sources, proposed actual level/realm assignments, per-level, per-band,
whole realm and five-/twenty-win sensitivity. Numbers are not live
telemetry and rounded zero values may conceal a very small probability.

```sh
python3 -B world-zero/wildlife/audit_drop_supply_conservation.py \
  --catalog EXACT_STAGE_II_JSON --out NEW_PROPOSAL_REVIEW.json
ORIGINS_CANONICAL_CATALOG=EXACT_STAGE_II_JSON python3 -B -m unittest discover \
  -s world-zero/wildlife -p test_audit_drop_supply_conservation.py
```
