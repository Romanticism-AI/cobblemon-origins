# Reliable Blackglass extraction beats (OFF replacement)

The existing Frostpine, Stormfern and Blackglass harvests all expose
Q1/Q2/Q3 through two valid repeat strikes at ticks 8–14. In the exact
current V5/V7 stock, Frostpine and Stormfern cue on the per-node window,
while Blackglass further gated spark visibility to a shared 10-tick
phase. Enumerating all 10 phase offsets gives **three with no spark**,
one with only a last-valid-tick spark. This is an offline calculation
from the actual emitted nodes, not a claim about player success rates.

This optional Blackglass-only successor keeps the 8–14 quality interval
and shows amber privately to the current owner at tick 6, then
white at ticks 8, 11, and 13, independent of unrelated world phase.
The player's actual fresh vanilla interaction attack timestamp, not
a next-tick observation's timestamp, determines timing quality and the
six-tick personal interval. The retained marker hit has at most one
tick of processing delay and must correlate with the live grounded
Adventure actor and exact issued pick at the original stance. A
leave-game counter fences an in-progress beat after reconnect.
Available/depleted smoke uses its old cadence.

One paid extraction still inserts one same-grade Copper, consumes
exactly three tracked wear uses, begins the **700-tick** shared
cooldown from successful processing, and calls the exact old Miner XP
handler once. No paid event means no wear, item, cooldown or XP.
No tool authority, repair economy, other resource stock, grade ranges,
point curve, visual client rendering, or actual native attack trial
is changed or claimed. The four test groups ran generated functions
against typed state fixtures. The official signed 1.21.1 bytecode
independently confirms Interaction.attack stores a native long
`timestamp` from level game time; the old datapack timer uses
`time query gametime` as a score. This candidate does not migrate the
existing scoreboard clock's long-uptime wrap boundary; timestamp
evidence outside the supported current range is refused.

At the unchanged three-node cooldown ceilings, Frostpine can supply six
per minute, Stormfern 7.2, Blackglass ~5.14. These are hypothetical all
nodes continuously ready and used, before travel, wear and multi-player
contention; not observed play rates or grade distributions. The change
fixes availability of the signal without adding any stock or grade.

```sh
python3 -B world-zero/economy/blackglass_fresh_beats.py EXACT_V7_BLACKGLASS NEW_OFF.zip
ORIGINS_BLACKGLASS_PACK=EXACT_V7_BLACKGLASS python3 -B world-zero/economy/test_blackglass_fresh_beats.py
```

Exact replacement SHA-256:
`010a77eb5a7490004026d346c2d53d8d657dae5014831bce8177638bd977668d`.
Official Minecraft 1.21.1 parser in the complete current V7 with both
optional Cook packs: 5,255 functions, 312,542 command lines,
23,920 checked references, zero rejects. Field Signs retained its explicit
parser-only stand-in. The candidate is unmounted and cannot be co-installed
with the canonical Blackglass namespace it replaces.
