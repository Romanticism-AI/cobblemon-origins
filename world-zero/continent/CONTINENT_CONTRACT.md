# ORIGINS | Three realms at MMO travel scale

This contract separates **planned territory**, **authored playable terrain**, and **verified in-client travel**. The current laboratory footprints (Articuno 320×800, Zapdos 320×768, Moltres 140×654) are route and mechanics prototypes. Their present sanctuary-to-final-dungeon distances, roughly 570–693 modeled moves, are too short to represent the requested continent. Do not upscale blocks, turn the prototype border into a map boundary, or advertise laboratory offsets as world geography.

## Land shaped by geography, not by an enclosing rectangle

- **Articuno:** long cirque/valley, rock shelves and protected glacial bowl. Routes alternate between easy valley threads and a visibly colder, narrower return ridge. A cold drainage divide and the height gradient establish boundaries.
- **Zapdos:** stormward slopes feeding two irregular channels; a freight spine rises from reed wetlands into fractured basalt. Sheltered lanes carry ordinary journeys; exposed routes give a shorter option or a destination worth the risk.
- **Moltres:** a broken caldera with a retained high internal rim and multiple rain-fed channels. Charcoal/ore terraces, shaded courtyards, and repaired freight ramps connect the dry lowlands to the final crater. Favour branching relief and vertical overlap rather than imitation of the Articuno path.
- **Neutral approach:** Threshold Archive is a route interchange above a ruined water network. Three river/road mouths must be physically joined before the district is presented as the hub. Its labyrinth is not a second starter or a mandatory bank.
- Compare real mask cell area and walk-network parity, not edge-to-edge width. Candidate acceptance requires at most 25% area difference between the largest and smallest realm and 30% difference in corresponding main journey steps. Outliers should be explained and fixed, not masked with fake land or meandering roads.

A design target, to validate in the actual client rather than claim now: roughly **5–7 min** sanctuary→first milestone, **10–14 min** cumulative to the second, **16–22 min** cumulative to the third on an ordinary first route, before encounters. Use actual foot traversal as the metric. Do not add empty highway to reach a number; each leg carries a recognizable view, one reason to visit, and a clearly shorter return when a shortcut is earned. Optional spurs should offer a different habitat/use, not duplicate access to the same reward.

## Content from one placement source

Wynncraft exposes [map markers by coordinates](https://docs.wynncraft.com/modules/map/list-map-markers) and [public resource-node positions used by its map](https://docs.wynncraft.com/2026-05-14-v3-7-2). We take the **structural lesson**: generate atlas labels, spawns, dungeons, and harvest points from the same authored placement data. Do not copy Wynncraft geography or coordinates. Its [economy changelog](https://forums.wynncraft.com/threads/1-18-the-economy-update-changelog.238340/) is a precedent for related acquisition and crafting loops, not a mandate to copy its level table.

A content entry belongs to a confirmed surface/volume, not to a marker. A hunt pad needs room for its family and warning/capture behavior and must avoid sanctuary/trail conflict. A resource has a verified physical host, usable stance, tier, availability/exhausted feedback, and a reason to return. Professions exchange inputs through workshops; a field route should not require repetitive forced trips between identical service kiosks. Level milestones use three different dungeon forms per realm, with safe return and one-shot multiplayer eligibility, not one repeated encounter retextured nine times.

## Check before composing

`audit_layout.py` validates proposed signed masks, overlap and connected chunk edges, bounds/fill, adjacency graph parity, and milestone ordering. It is read-only: generates no land and enables no realms. Its reported steps are unverified estimates until the routes are walked through blocks and in Minecraft. Sparse authoring will load only proven placement chunks; territorial metadata must not generate an enormous slab across the ocean or outside authored geography. Actual cells, live progression, and visual/client evidence are tracked independently.


## Current authored approach counts (not client travel times)

The exact dry geometry rehearsal reports these as movement transitions
from each sanctuary, using the authored columns. Mojang's decoder
accepted the source geometry; a path solver, not a player, counted
the transitions. This table does not mean the surrounding reserved
territory is physically built.

| Realm | Level 3 | Level 6 | Level 10 |
|---|---:|---:|---:|
| Articuno | 1,941 | 3,724 | 5,387 |
| Zapdos | 2,076 | 4,100 | 6,287 |
| Moltres | 2,023 | 4,040 | 6,257 |

The largest/smallest gap at those milestones is 6.96%, 10.10% and
16.71%, below the 30% approach target. The separate reserved irregular
territory masks differ by 10.93%, below the 25% reserve target. GitHub
CI recomputes both in separate named report sections via
`qa/realm_route_parity.py`. A whole route under normal player control,
density of interesting places, final client art and fights remain distinct
checks, not outcomes inferred from these totals.
