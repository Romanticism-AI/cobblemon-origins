# Reedglass Sluice, canonical level 3 terrain

This is new continental dungeon geometry, not the old Lab. Approach it westward from the preserved Stormlee–Reedglass road via `(1553,69,672)→(1552,69,672)`.

1. **Intake Works** contrasts the high floor with paired copper gauges.
2. **Diversion Gallery** has two dry passages around a lower clay settling channel.
3. **Relief Chamber** has the encounter gate plane and a separate southern dry return gallery. The return still leads to the road when the encounter doorway is physically filled in the proof.

Anchor coordinates and actor-facing identifiers are in the generated proof; gate planes are geometry and do not dispatch actions. Neither a boss nor any interaction is armed. There is no new water or dependency on the existing retained-water preview.

```sh
python3 world-zero/continental/reedglass_sluice_l3.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/test_reedglass_sluice_l3.py build/continent/Continental-Masks.json.gz
```

The job is dry, mask-bound, and private-test. Readable sightlines and walks are exact offline voxel tests, not client or player acceptance.
