# Fulgar → Thunderhead continental approach

The third Zapdos macro leg joins exact Fulgar feet `(2352,104,224)` to Thunderhead feet `(1971,143,-918)`. It starts from the outer accessible Fulgar edge `(2352,113,213)`, crossing to the new column at `(2352,113,212)`. Storm-cut basalt ridges, an optional sheltered alternate, a supported dry gorge crossing, and a high lookout shape its progression. No earlier terrain or offline preview water changes, and no water is introduced here.

- Fulgar→Thunderhead: 2,187 physical four-neighbor dry steps either way (8:27 at reference pace).
- Entire Stormlee→Thunderhead: 6,215 shortest physical steps (about 24 minutes at reference pace, no combat/stops/client play).
- 412,733 newly authored dry voxels; 13 small mutually chunk-disjoint dry jobs. Zero shared target columns with the prior routes.

```sh
python3 world-zero/continental/thunderhead_approach.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/thunderhead_approach.py --mask build/continent/Continental-Masks.json.gz --out build/continent --band storm_08
python3 world-zero/continental/test_thunderhead_approach.py build/continent/Continental-Masks.json.gz
```

Default is report-only; explicit band produces one verified private input. Nothing starts or activates a server, relocates prior Labs, or implements a milestone dungeon interior.
