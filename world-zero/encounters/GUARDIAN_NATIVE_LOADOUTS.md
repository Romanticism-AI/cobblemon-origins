# Native Guardian move envelopes (nine proposals, OFF)

Each of the nine already authored Guardian proposals inherits the
existing character/player gate at levels 3, 6 and 10; the proposed
native Pokémon level is 5, 8 and 10 respectively. These are separate
levels. The table does not grant evolution or capstone approval and
does not modify the authored milestone file.

Move identities, earliest native learn levels, PP, accuracy, power,
format eligibility and target rules are checked directly against the
pinned Cobblemon 1.8.4 native species declarations and its exact
bundled battle metadata. The explicit modest damage envelope is
30–50 base power per attack. Native high base stats will still matter;
no player damage calculation, AI balance, real combat or victory
is inferred here. Fissure, Eruption, Magnitude, sleep spam, evasion
boost and Past-format moves are excluded. Powder Snow is an expressly
limited early Ice encounter spread move only.

| Guardian | Native level | Proposed ordered moves |
| --- | ---: | --- |
| Moraine Intake — Swinub | 5 | Powder Snow, Tackle |
| Iceglass Relay — Snorunt | 8 | Powder Snow, Astonish, Leer |
| Whiteout Roost — Sneasel | 10 | Scratch, Leer |
| Reedglass Sluice — Poliwag | 5 | Water Gun |
| Fulgar Runworks — Magnemite | 8 | Thunder Shock, Tackle |
| Thunderhead Array — Luxray | 10 | Thunder Shock, Tackle, Leer |
| Cinderline Quarry — Numel | 5 | Ember, Tackle, Growl |
| Blackglass Hoist — Rhyhorn | 8 | Smack Down, Tackle, Tail Whip |
| Ashen Crown — Camerupt | 10 | Ember, Tackle, Growl |

A typed read-only pre-battle comparator checks exact species,
standard form, native level, health, ordered slots, move IDs and
full PP. It cannot establish that a native Pokémon is the reserved
Guardian, that an authenticated player contributed, or that a
match deserves rewards; those remain separate host duties. Three
exact Python tests passed; the typed compiler used the independently
rebuilt pinned official/Fabric/Cobblemon ABI and the nine pure
shape/refusal cases passed. No native Pokémon instance was inspected,
assigned moves, spawned or battled. The original nine proposal and
reward-policy states remain unchanged.

    python3 -B world-zero/encounters/guardian_loadouts.py --catalog EXACT_STAGE_II.json --jar EXACT_COBBLEMON.jar --out NEW_PROPOSAL.json
    python3 -B world-zero/encounters/verify_guardian_loadout_abi.py --catalog EXACT_STAGE_II.json --typed-inputs EXACT_COMPILE_DIRECTORY

A proposed baseline observation now also requires exact native maximum
HP at observation time, no persistent status and an empty held-item slot.
A weakened specimen, healed-but-statused specimen or item-bearing specimen
is not comparable to the authored baseline even with the same moves.
This does not enforce fixed IVs, EVs, Nature, Ability, ownership or live
battle outcome. The comparator still provides no readiness authorization.
