# Private combined gathering rules

The old private practice and wear overlays are still not safe to stack.
This compiler makes **one** replacement per profession for the exact
reviewed historical rehearsal. It preserves original lease/cooldown,
quality, reserve costs and tool identities. None of those variants is
installed in the standard world. An explicitly enabled test separate
from the standard release is required.

- Frostpine and Stormfern retain their three-hit interaction and quality
  window but only debit three working uses after placing one real item
  in a normal inventory slot. An abandoned, blocked or full-slot attempt
  gets neither the item nor a practice point.
- Valid delivery, tool debit and node depletion happen before the
  separately armed practice point. Nothing provides a new supply,
  repairs a stranded tool retroactively, awards character XP, unlocks
  profession tiers or enables a new currency.
- Blackglass retains its existing paid-harvest debit path. The compiler
  only adds the previously reviewed practice experiment there, byte for
  byte; it does not charge again.

`gathering_conservation_practice.py EXACT_865e.zip NEW_DIRECTORY` emits the
three exact optional replacements. The compiler asserts that each of its
nine paid paths places the resource, rejects non-delivery, debits the
three uses and only then records the practice point. Exact tests check
determinism, duplicate or unknown input refusal through the existing
ZIP reader, and that no partial path can count practice.

Use `qa/gameplay/test_gathering_wear.sh EXACT_865e.zip REPORT.json
MOJANG_1_21_1.jar --accept-eula-for-this-fixture --with-practice` only within
the approved disposable fixture. The standalone four-argument test
still verifies only the historical deferred-wear pair.

The [combined native Vanilla proof](qa/evidence/Three-Realm-Conserved-Gathering-Practice-Vanilla.json)
observed real delivery and practice in all three realms: three paid Frostpine
gathers, one paid Stormfern gather and four paid Blackglass gathers. Five
actual abandoned Stormfern leases (ten accepted partial strikes in total)
left the initial twelve uses intact, delivered nothing and created no
practice. The second worker received only its own completed gather.
The character's paid starter service remains separate from the practice
counter. The run stopped cleanly with all three dimensions saved and zero
unexpected decoded-packet errors. Waypoint placement and inert capacity
filler are test controls, not normal travel. No authenticated Cobblemon,
real trade, remaining tiers or depletion balance is certified.
