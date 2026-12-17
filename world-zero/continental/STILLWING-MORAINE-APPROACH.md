# Stillwing to Moraine continental approach

The first fully shaped macro approach connects the planning anchors for Stillwing Sanctuary and Moraine Intake. It is terrain only: no dungeon building, services, mob spawns, transport, class selection, or player activation. Existing authored Labs and the original Moraine Shelf Seam are unchanged.

The leeward descent reconnects the original shelf at its genuine traversable western and eastern edges. It follows a till bench and turns around a shear, with a lateral overlook, then passes a short, dry overhung notch before arriving at the intake anchor.

- Start: `(-1243,116,-502)`; end: `(-1792,91,-1120)`.
- Measured physical shortest walk: 1,869 block-step moves, about 7:13 at the shared planning pace, excluding combat, loading, stopping, or jumping. The earlier abstract plan was 1,467 planimetric blocks and 6:11 with surface friction; these are distinct measurements.
- 38,027 shaped terrain columns including the original shelf, 28,992 reachable feet positions; 57,331 original voxels preserved, 246,835 new dry voxels.
- Eight bounded jobs. They never share chunks with one another; four storage chunks are shared with the original seam but exactly zero target columns or voxels overlap.

```sh
python3 world-zero/continental/moraine_approach.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/moraine_approach.py --mask build/continent/Continental-Masks.json.gz --out build/continent --band notch_walk
python3 world-zero/continental/test_moraine_approach.py build/continent/Continental-Masks.json.gz
```

Without `--band` the tool writes only an offline proof, not a placement job. With a named band it emits only that job against the exact territorial mask. Valid bands are `lee_release`, `moraine_link`, `drift_bench`, `till_terrace`, `shear_bend`, `notch_walk`, `intake_slope`, and `intake_apron`. Installation was neither attempted nor implicitly authorized.
