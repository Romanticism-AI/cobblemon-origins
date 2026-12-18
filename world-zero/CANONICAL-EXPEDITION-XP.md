# Canonical expedition licence (private, opt-in)

A character who earned level 3 and completed the canonical first-service
circuit can reach level 10 through seven ordered reconnaissance stops in
their bound realm. These are **survey checkpoints**, not a puzzle solve,
guardian victory, dungeon clear, loot claim, or new combat unlock by
themselves. The addon writes only the existing canonical XP, level and talent
point objectives and its own ledger; it never writes dungeon status.

| Realm | Early survey | Midgame survey |
| --- | --- | --- |
| Articuno | Moraine Intake | Iceglass Relay |
| Zapdos | Reedglass Sluice | Fulgar Runworks |
| Moltres | Cinderline Quarry | Blackglass Hoist |

Walk through the three physically authored prepare/test/combine stances
of the early dungeon, then the three equivalent stances and the return
socket of the midgame dungeon. The stances already have connected dry
paths validated against the reviewed placement manifest. This literal
route keeps levels 3 for starting the survey, 6 before the midgame survey,
and 10 before the late dungeons. The respective cumulative XP values are
6, 10, 15, 21, 28, 36 and 45; each earned level adds one talent point.

The independent gate starts off and returns to off on reload. An operator
can explicitly use `function origins_canonical_survey:operator/arm` only
after canonical Arrival and Class are armed. The per-character survey receipt
is never reset by disarm, reload, changing sessions or walking back. There
is no player XP trigger, claimed amount, or fixture admission. Adventure
mode, bound realm/class, earned onboarding receipt, exact preceding XP
and level, grounding, distance, loaded geometry, exact footing and clear
headroom are checked on the server. Traversal with a client and native
guardian victory settlement are still separate tests.

Build the pack offline from the current canonical dungeon build:

```bash
python world-zero/canonical_exploration_xp.py \
  /tmp/build/dungeons/Starter-Placement-Manifest.json \
  /tmp/ORIGINS-Canonical-Expedition-XP-OFF.zip
ORIGINS_EXPEDITION_MANIFEST=/tmp/build/dungeons/Starter-Placement-Manifest.json \
  python world-zero/test_canonical_exploration_xp.py
```

In the assembled private rehearsal, **Next survey checkpoint** in the Trail
Journal (`/trigger owdsc_journal set 3`) displays only the next eligible station.
The read-only hint cannot award a level or alter any route or room status.

The survey does not award a waypoint, XP, a level, or a talent point
while the player's native Health is zero, including the interval before
DeathTime first increments. This is an additional guard, not a change
to the authored positions, curve, or normal death/recovery behavior.
The exact-room dry regression models a lethal arrival at the next
signed checkpoint and the later eligible return. It does not claim a
native lethal landing was tested at each checkpoint.
