# Canonical class adoption (private, OFF)

One class profile in the existing six-ID contract: Warrior=1, Rogue=2, Hunter=3, Mage=4, Priest=5, Guardian=6. This compiles alongside the exact canonical arrival pack. Do not use it with the older single-region class trial. It does not contain native actions, equipment, or a Bond selection.

The canonical arrival operator and class operator gates both start off. Only after the private class trial is deliberately armed, a living Adventure player of the matching realm at its exact verified court pad can open the class menu with `/trigger owpa_pick set 10`. Adoption is one-time and creates level 1 and the starter slot unlock. Its load handler resets only arming and requests; the durable role/level/home/slot survive. Existing older Watcher training profiles are blocked instead of migrated. The class pack does not read or write Watcher victory counter `owzc_xp`, add XP, consume talents or alter Bond state.

Starter slot eligibility is a guarded endpoint for future actions: `origins_canonical_class:eligible/starter_slot_1`. It checks the stable issued slot, same home realm, guarded canonical world, level, recognized class and living player state. This returns readiness only, not an action or damage.

Build: `python world-zero/combat/pack_canonical_class.py --catalog <stage-ii-catalog.json> --arrival-proof <exact-Canonical-Arrival-Proof.json> --out <new.zip>`. The class proof pin is SHA-256 `3d3a3cb2f405d6c983b935a2a328b9cbfe88d4619c9c22c98e3a4b964ab52317`. The generated native-format pack hash is `d08496abb92a8f9922d0b148c643c9b3788bfa96aafd470c1b942cfc9469df47`.

Offline tests validate all six IDs, all three canonical court points, load/disarm, invalid scope, and absence of combat effects. The exact pack with the actual canonical arrival add-on passed Mojang 1.21.1 parser and pack reference checks: 2,289 functions / 145,568 lines / zero rejects. No server started, EULA changed or client action exercised.
