# Rushwater Washlands

This private Zapdos side field widens the canonical approach beyond the road and its first hunt pocket. Four intersecting alluvial lobes, a raised north bench, variable clay/tuff banks and two contained rain-swales make it possible to leave the trail without creating an arena or another narrow corridor.

- **Freight road contact:** old `(874,69,610)` → new `(874,69,609)`.
- **Rushwater Flats contact:** old `(936,69,562)` → new `(936,69,561)`.
- **Actual breadth:** `(828,72,524)` to `(980,71,523)`, 153 covered X coordinates and 153 exact four-neighbor walking steps across the new terrain alone.
- 13,919 distinct new columns are reachable. The 2,865 retained water voxels are sealed offline preview only; neither access depends on them.
- The dry job writes 87,654 blocks in 79 chunks. It does not write any earlier road, hunt, neutral or dungeon columns. No actors, usable gathering, rewards, or live hydrology are configured.

```sh
python3 world-zero/continental/rushwater_washlands.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/test_rushwater_washlands.py build/continent/Continental-Masks.json.gz
```

Install nothing. The retained-water preview is not a sparse placement input.
