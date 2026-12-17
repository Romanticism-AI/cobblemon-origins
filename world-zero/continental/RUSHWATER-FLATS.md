# Rushwater Flats

Zapdos's first canonical hunt **terrain** sits north of the lower Stormlee–Reedglass freight road, in a low wet basin with a dry upper hunting shelf and a second dry way back to the road. It adds no signs, spawn actors, quest scripts, or gathering.

- Enter from old road feet `(919,69,615)` toward `(919,69,614)`.
- Candidate habitat center `(934,70,573)`, 595 dry feet moves from the planned Stormlee anchor.
- Retreat from `(959,67,612)` to old road feet `(959,67,613)`, 65 dry moves from the habitat center, still available if the main approach is blocked.
- 84 off-trail dry ground candidates, all geometrically reachable. None assign a species or grant rewards.
- 16,593 stable dry voxels in 18 chunks. The separate 1,251-voxel retained water model is offline preview only; omitting it does not alter the walk.

```sh
python3 world-zero/continental/rushwater_flats.py --mask build/continent/Continental-Masks.json.gz --out build/continent
python3 world-zero/continental/test_rushwater_flats.py build/continent/Continental-Masks.json.gz
```

The v1 sparse job is dry; the retained-water report is not compiler input. Existing Stormlee–Reedglass terrain and territory masks stay unchanged. No installation or live activation.
