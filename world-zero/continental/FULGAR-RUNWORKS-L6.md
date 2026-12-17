# Canonical Fulgar Runworks, level 6

A dry industrial dungeon cut into the continental basalt haul route. The old transit node at `(2352,104,224)` approaches the old high shelf `(2363,113,227)`, then enters new geometry at `(2364,113,227)`. No earlier road or Reedglass construction is altered.

- **Load Bay:** grounded load inspection and a single readable physical mouth.
- **Conductor Court:** three traversals at different elevations (freight straight, higher observing walk, lower grounded walk) over a dry floor with a recovery ramp.
- **Runworks Chamber:** an encounter entry plane, relief chamber and independent south maintenance return. Closing the encounter entrance in the offline proof does not block escape; closing the central freight walk does not block either alternate.

```sh
python3 world-zero/continental/fulgar_runworks_l6.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/test_fulgar_runworks_l6.py build/continent/Continental-Masks.json.gz
```

The output includes precise dormant staging anchors and proof. There are no interactive doors, electrical hazards, mobs, loot, installation, or server/client claims.
