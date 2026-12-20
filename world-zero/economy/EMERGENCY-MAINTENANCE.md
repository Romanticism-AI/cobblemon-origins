# Starter tool emergency maintenance (optional, OFF)

A player whose genuine issued starter tool has only 0, 1 or 2 tracked
uses may be unable to gather the material for the ordinary repair. This
candidate is a fallback work order, not a cheap normal repair or a new
material source. An eligible profile can accept a trail inspection at
its own sanctuary, reach two grounded and dry signed checkpoints in
order, then return to the desk holding the issued model and complete
the job. Exactly three tracked uses remain; one successful extraction
is possible. No item, currency, character XP, profession mastery, or
repair stock is granted. Normal repair recipes and tool caps are untouched.

| Realm | Circuit | Verified route edges (out/next/back) | Minimum active ticks |
| --- | --- | --- | ---: |
| Articuno | Stillwing Sanctuary / Frostpine Hollow | 138 / 49 / 187 | 1,122 |
| Zapdos | Stormlee Sanctuary / Freight Road / Upper Freight Bend | 58 / 174 / 232 | 1,392 |
| Moltres | Emberwell Sanctuary / Ember Scrape | 190 / 55 / 245 | 1,470 |

The Zapdos waypoints are drawn from the separately verified, reciprocal
first-hunt road proof (rather than walking to distant Rushwater Flats).
Its summed legs are conservative route witnesses, not new shortest-path
measurements. The total circuit lengths differ by no more than 31.1%.
Three active ticks per witnessed edge is a lower bound to discourage
instant waypoint claims, not a travel speed guarantee. Death, logout,
a realm/profile change, or recovering to at least three uses invalidates
an unfinished circuit. The drop/recipe system is not needed; the repeated
service costs the walk and time. A player with lost item rather than
zero wear is not addressed by this fallback.

Build from the exact standard native evidence root:

    python3 -B world-zero/canonical_emergency_maintenance.py EXACT_EVIDENCE_ROOT NEW_OFF_PACK.zip
    ORIGINS_EVIDENCE_ROOT=EXACT_EVIDENCE_ROOT python3 -B world-zero/test_canonical_emergency_maintenance.py

Five tests execute emitted transition guards in an isolated scoreboard
model, including denied stale/dead/logout/foreign-realm state, early
finish and replay. The official Java 1.21.1 parser accepted the exact
42-function pack with the current standard packs. Native player walking,
logout statistics collection, service rendering, and tool economics
are still unverified. Based on the standard geometry, not the sealed
Twelve Fields archive. Never activate alongside an unreviewed runtime
or claim new authority from its tool model/tag.
