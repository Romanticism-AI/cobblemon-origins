# Ashford Haul Journal (private, off)

An optional outdoor activity before Cinderline, on the existing route south
of Dove Gully. It does not add another landmark or new terrain. A Moltres
adventurer who completed their first service circuit can recover two rock
readings from the higher maintenance shelf and file them at the exterior
Cinderline arrival. The ordinary road and dungeon remain available without
this journal. The personal record leaves a practical hint for the existing
optional Lost Return Survey inside the quarry, not a dungeon clear.

| Actual old location | Action | Dry movements from last row |
|---|---|---:|
| Shelf fork `(-1683,82,994)` | Begin on the dry tread | — |
| Lower Face `(-1700,87,973)` | Look back south at the exposed pale cut; read | 38 |
| Pale Cut `(-1777,89,992)` | Look west at the higher pale rock shoulder; read | 96 |
| Main road rejoin `(-1791,84,1032)` | Continue along the original road | 54 |
| Cinderline exterior `(-1792,89,1254)` | File on the old tread listed above | 455 |

In total, 643 shortest dry graph steps through the measured stations and
the existing rejoin. This is not an estimate of travel time or a native
walk. Both readings lie on the existing shelf rather than the through
road. Five first-visible calcite faces are accepted at the lower station,
nine at the upper; adjacent stepped surfaces are deliberately accepted so
a reading isn't hidden behind one pixel. The click uses the first native
sampled block in view. Turning away or letting another block occlude the
face will not accept a reading. Directions and clicks are in-game text;
the exterior hand-in has no new physical marker.

The journal uses the canonical Moltres Adventure profile (classes 1–6,
level 2+, first service complete). It remembers only the adventurer's own
filed flag; there is no XP, reward, item, ability or mechanical admission
side effect. Drafts reset on leaving the area, death, rejoin, cancellation,
reload, gate loss, or 12 minutes at 20 TPS. Repeat filing only shows the
same useful note. Never redirects, teleports, spawns, or places blocks.
There is no mandatory progression dependency and no Siltbell/Ashford
terrain-study dependency.

The exact current-world archive and both region byte hashes are pinned.
All 820 inspected old ordinary/shelf stances keep their geometry.
Offline stock eye inspection shows pale faces in each approach. The
external hand-in must still pass in-game wayfinding verification, since
it is coordinate-only, and no player or bot has done the journal. Keep
the pack off; source, native parsing, and stock offline visibility are
not an activated or played feature.

```sh
python3 -B world-zero/encounters/ashford_haul_journal.py \
  EXACT_CANONICAL_GEOMETRY_OR_PINNED_TERRAIN_REVIEW_ZIP NEW_OFF_ZIP
ORIGINS_GEOMETRY=EXACT_CANONICAL_OR_PINNED_REVIEW python3 -B -m unittest discover \
  -s world-zero/encounters -p test_ashford_haul_journal.py -v
python3 -B world-zero/qa/verify_ashford_haul_journal.py NEW_OFF_ZIP \
  --server-jar PINNED_MOJANG_1_21_1_JAR
```

## Optional apron prompt (separate OFF build)

Add `--apron-wayfinding` to the journal compiler for a replacement pack.
Do not use it alongside the original pack; their function namespace is
shared. Omit the flag to reproduce the exact original archive.

With both outdoor readings complete, the five consecutive grounded places
on the existing lower apron tread can now accept the hand-in. Those seats
all face the same visible pale strip in the old quarry rock wall before
the uphill turn. On the first eligible visit the adventurer alone gets
one tappable **File the Haul Journal** chat notice. If they keep walking,
the notice doesn't repeat; the normal status link still works. The prompt
does not install a sign, text display or new point of interest. It requires
the real calcite backing and its original unobstructed west face, and
still refuses hand-in away from one of the verified seats.

All 45 offline first-hit rays (nine per seat) reach that exact face,
and stock-textured player-eye projections show the pale strip from first
approach, the old arrival and the near turn. This is an architecture cue
with a per-player UI prompt, not evidence of in-game noticeability or a
tested player hand-in. See the
[separate apron receipt](../qa/evidence/Ashford-Haul-Apron-Offline.json).
