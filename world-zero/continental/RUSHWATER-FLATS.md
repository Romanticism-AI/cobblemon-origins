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


## Floodscar Snag: the first hunt turn

Where the old road meets the dry tuff shelf, the main road and the first
hunt tread originally shared a flat, unmarked seam. The turn is marked
by one weathered snag set into the clay bank east of the join. Its
broken pale branch leans toward the opening; the hunter's weathered
pale tie identifies it without a light tower, arch, or extra path.

The marker is a separate **33-block**, four-column job inside Zapdos.
All four columns were unowned; there are no substitutions in the
existing continental or Rushwater jobs. The tie at `(923,72,615)` has
clear block-space sightlines from approach feet `(914,68,615)`,
`(916,68,616)` and `(919,69,615)`. This is geometry evidence, not
a claim about in-client lighting or visual acceptance.

The exact Rushwater sparse job retains SHA-256
`cd0c4888871e18a009aab1ff5d69dfe1c29071313486411ff9bdefb98f52a1f8`
and its original hunt proof retains
`2ac6a61a4056792a9dcde105408b1af57e83090aeb716f6dbc3d3830e6b2d81a`.
No witness or doorway is re-pinned. The generator requires identical
local reachable foot-cell count and distances to the habitat, exit, and
every ground candidate before and after composing the snag. The original
resource host/stance pairs, ground and dry retreat stay untouched. It
does not add working water, creatures, resources, or services.

## Chalk Scar: the Clay Shelf departure

The snag identifies the hunt entrance, not a gatherable. Once inside the
hunt, the first reachable Stormfern is the **Clay Shelf** stance
`(928,71,580)`, 43 dry steps from the inner entrance. The other two
stances are 50 and 69. Before that decision there is a short, separate
faded calcite exposure in the clay/tuff bank. It rises toward the shelf,
rather than adding another sign, snag, lamp, or path. The closest scar
voxel is six blocks south of the stance, not on the resource.

The scar adds 27 blocks in three previously unowned columns, outside the
retained water preview. Its existing approach-eye stands are
`(917,69,593)` and `(919,70,586)`, each with a clear block-space line
to exposed calcite at `(928,71,586)`. The bank marker is not a resource
or climbable ledge. The native builder proves unchanged dry access to the
three exact Stormfern stances, all hunt candidates, and the separate
retreat. It does not change any source-reviewed hunt, resource, or water
pins. These checks do not claim a rendered client review.
