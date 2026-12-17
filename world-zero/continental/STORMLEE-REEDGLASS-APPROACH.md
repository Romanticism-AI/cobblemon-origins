# Stormlee to Reedglass continental approach

This is the continuous private authoring terrain between the Stormlee candidate `(672,78,336)` and the Reedglass candidate `(1568,65,672)`. It is not the existing playable Lab and does not move or activate its content.

The route bends around the floodwash on graded levees, rises into warehouse-lookout terrain, and uses the established Lockbank freight bridge. Old Lockbank dry blocks and the separate retained-water offline geometry are unchanged; the two new road edges meet their existing accessible feet at `(1287,69,294)` and `(1533,69,287)`. There is a higher optional path between bends and a shore overlook on the late stretch. New flood banks are dry geometry only, not claimed as live hydrology.

- Shortest physical route: 1,996 four-neighbor dry foot moves, 7:42 at the reference walk pace.
- Earlier corridor planning: 1,693 planimetric blocks, 6:52 with surface friction; these are different measures.
- 54,817 reachable feet positions, 327,198 new dry voxels.
- Twelve bounded, mutually chunk-disjoint jobs. Old and new may share existing boundary chunks, but never a column. No runtime, realm activation, dungeon staging, installs, or server boot.

```sh
python3 world-zero/continental/reedglass_approach.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/reedglass_approach.py --mask build/continent/Continental-Masks.json.gz --out build/continent --band freight_10
python3 world-zero/continental/test_reedglass_approach.py build/continent/Continental-Masks.json.gz
```

Report-only is the default. One explicit `--band` generates one validated v1 dry job. The gap in band numbering reserves chainage occupied by the old preserved Lockbank construction; no missing files are implied.
