# Siltbell Embankment

Siltbell is an optional dry side circuit on the south bank of the Zapdos
freight route from Stormlee Sanctuary to Reedglass. A worn maintenance
tread dips past clay drawn out by old floods, rounds a partly collapsed
drop-board stop, and climbs back to the old road further east. Oblique
basalt ribs, tuff substrate and a few exposed copper fittings distinguish
the floodbank without another brightly colored tower. The two routes
serve different purposes: the existing levee is the through road, the
lower bank is a detour. Neither entry replaces, crosses or redirects the
original freight road.

- West tie: (990, 74, 662); east tie: (1050, 72, 687).
- Drop-board lookout: (1017, 69, 714), 79 and 60 dry graph edges from
  the two contacts. The explicit two-way trail has 147 edges.
- 2,840 new columns / 22,772 blocks. Zero altered old columns. 2,818
  candidate columns are accessible by the conservative dry graph.
- 49 existing checkpoint distances identical. Both close approach eyes
  reach a face of the rooted masonry by unobstructed block-space rays;
  actual client rendering and aesthetic sign-off are still pending.
- **Visual HOLD.** The offline stock-texture views make the west and
  east mouths readable, but the south horizon still cuts off and the
  masonry looks like an isolated cairn, not a ruined floodgate. Keep
  this version out of the canonical map. The render was not an
  in-game capture; it is a basis for an asymmetric, lower redesign.
- The exact local historical-window Anvil export is independently read
  by Mojang 1.21.1, with 67 chunks and 77,856 dry blocks across two
  regions (old window plus candidate). See the
  [offline receipt](../qa/evidence/Siltbell-Embankment-Offline.json).

The [current continental side-by-side read](../qa/evidence/Siltbell-Full-Geometry-Comparison.json)
accepted both complete 42-region exports. Forty regions are byte-identical;
the two neighboring Zapdos regions add exactly 22,772 dry blocks. All
canonical waypoint distances and all 27 reachable dungeon chambers are
preserved. From the canonical Stormlee spawn, the two mouths and the
ruin are 690, 775 and 769 dry edges away. This is not a native player walk.

Validation:

```sh
python3 -B -m unittest discover -s world-zero/tests -p test_siltbell_embankment.py -v
python3 -B world-zero/build_region_preview.py \
  --continent CONTINENT --macro MACRO --neutral NEUTRAL \
  --landmarks LANDMARKS --hunts HUNTS --dungeons DUNGEONS --fields FIELDS \
  --siltbell-embankment --java java --server-jar PINNED_MOJANG_1_21_1_JAR \
  --output NEW_GEOMETRY_ZIP
```

The option is **off by default**; existing signed previews need not be
regenerated. It is terrain only: no spawn, gate, hunt, reward, fluid,
installation, save migration or permission to start a server.
