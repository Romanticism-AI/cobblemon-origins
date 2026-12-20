# Ashford Channel lower wash: private Ekans and Copper trial

This separates two optional actions on already authored terrain between
Scoria Foothills and Cinderline. The wash has a warm rock bed for a
provisional Moltres **Ekans, Level 3 (F070)** and a different higher
Copper face on the south return. This is not the earlier rejected
578-edge shelf and does not add a map label or new destination.

- Old Numel stand to bed: 822 dry graph moves. Bed to Cinderline: 1,053.
  Direct route is still 1,857, so passing through the bed costs 18 extra
  moves. Player-facing field activity requires existing Moltres profile,
  starter service, issued tool, and Level 2–3.
- The 3×3 clear bed and original observation perch are out of the road.
  The old north and south returns are 29 and 26 edges, each reciprocal
  and individually possible with the bed and the other retreat blocked.
  The proposed Copper cube on an old terracotta footing does not change
  either lane or any of the checked old-road distances.
- Native wild proposal uses the existing opted-in one-shot Cobblemon
  provider and empty-bed/visitor safeguards. It can attempt **one**
  uncatchable Ekans in an authorized disposable save. No custom AI,
  native victory authority, capture, XP, item drop, economy or campaign
  credit is attached. F070 is agent-reviewed, not approved for live spawn.
- Copper is a separately armed private limited sample, not an addition
  to canonical mineral stock. It has a manual exact empty-host placement,
  no automatic writes. An unprivileged eligible player must use three
  aimed trigger strokes with the exact issued Ashford Pick, with original
  headroom and standing footing intact. A single claim belongs to the
  canonical profession ID; leaving or dying invalidates that draft on
  re-entry, with timed expiry for absent holders. The first two accepted
  strokes use one ordinary tool wear each. The third takes one more use
  only after empty-slot insertion of **one Q1 Blackglass Copper**. Full
  inventory causes no loose drop or third-use debit; a retry may occur
  during the same lease. Paid state refuses further arms in that save.
  No miner XP, bonus currency, fresh normal resource cadence, extra tool,
  or native reward authority. There is no link from Ekans defeat to Copper,
  and neither action is required to reach the dungeon.

**Visual HOLD.** Exact stock offline views of both normal road ties
centered on the side wash show a nearly unbroken terracotta lip, not a
readable turn to a habitat. The secluded bed has real cover; the
proposed Copper cube reads too isolated in the cropped near view. Keep
both dormant. The audit proves physical paths, block identity, and
command syntax only, not what a native client sees or a natural spawn.

```sh
python3 -B world-zero/wildlife/ashford_lower_wash.py \
  EXACT_CANONICAL_GEOMETRY EXACT_STAGE_II_CATALOG NEW-OFF.zip
python3 -B world-zero/wildlife/ashford_lower_wash.py \
  EXACT_CANONICAL_GEOMETRY EXACT_STAGE_II_CATALOG NEW-DO-NOT-INSTALL.zip --parser-fixture
ORIGINS_TERRAIN=EXACT_CANONICAL_GEOMETRY ORIGINS_CATALOG=EXACT_STAGE_II_CATALOG \
  python3 -B -m unittest discover -s world-zero/wildlife -p test_ashford_lower_wash.py -v
python3 -B world-zero/qa/verify_ashford_lower_wash.py NEW-DO-NOT-INSTALL.zip \
  --native-input NEW-OFF.zip --server-jar PINNED_MOJANG_1_21_1_JAR
```

The temporary Java parser does not start a server. Its syntax fixture
uses a stock entity stand-in and no native spawn, payout, placement or
loading hooks; exact dead-end native payment/placement functions are
parsed only from the disposable parser stub.
