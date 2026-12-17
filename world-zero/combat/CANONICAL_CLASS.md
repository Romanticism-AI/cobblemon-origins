# Canonical class adoption (private, OFF)

New Alpha profiles may choose Warrior=1, Rogue=2, Hunter=3, Mage=4 or Priest=5. Guardian=6 remains a reserved Stage II/private-fixture registry ID: not shown in the adoption menu, rejected by direct selection, and never reassigned for an existing saved profile. This does not alter the Stage II catalog or enable Bond families associated with the reserved ID. This compiles alongside the exact canonical arrival pack. Do not use it with the older single-region class trial. It does not contain native actions, equipment, or a Bond selection.

The canonical arrival operator and class operator gates both start off. Only after the private class trial is deliberately armed, a living Adventure player of the matching realm at its exact verified court pad can open the class menu with `/trigger owpa_pick set 10`. Adoption is one-time and creates level 1 and the starter slot unlock. Its load handler resets only arming and requests; the durable role/level/home/slot survive. Existing older Watcher training profiles are blocked instead of migrated. The class pack does not read or write Watcher victory counter `owzc_xp`, add XP, consume talents or alter Bond state.

Starter slot eligibility is a guarded endpoint for future actions: `origins_canonical_class:eligible/starter_slot_1`. It checks the stable issued slot, same home realm, guarded canonical world, level, recognized class and living player state. This returns readiness only, not an action or damage.

Build: `python world-zero/combat/pack_canonical_class.py --catalog <stage-ii-catalog.json> --arrival-proof <exact-Canonical-Arrival-Proof.json> --out <new.zip>`. The class proof pin is SHA-256 `3d3a3cb2f405d6c983b935a2a328b9cbfe88d4619c9c22c98e3a4b964ab52317`. The generated native-format pack hash is `3f07d0774414b281cdfc61cced1f497a231584621e550c6f581ea1928c3e98e5`.

The source test validates the five menus and direct request branches, the legacy status path, all three exact courts, load/disarm, invalid scope, and the absence of combat effects. Smoke the native menu independently with the paired rehearsal:

```sh
bash world-zero/qa/gameplay/test_alpha_roster.sh REHEARSAL.zip PROOF.json \
  PINNED_SERVER.jar --accept-eula-for-this-fixture
```

The loopback client reads the five options, attempts direct Guardian selection, confirms class and progression are unchanged, then adopts an allowed class. The full Vanilla bot run repeats these checks at all three sanctuaries. Neither check is an authenticated Cobblemon client test.
