# Blackglass Hoist · optional Level 6 counterweight

The counterweight finally tests the authored quarry rule instead of just
checking that someone stood near its final marker. This uses the existing
dry room volume; it adds no blocks, barriers, mobs, tools or loot.

1. At **Anchor Gallery**, inspect the empty basket on the andesite.
2. In **Counterweight**, walk to a ledge and click the local sample
   action. **Glass Sliver** on the west ledge is mass 1, **Tuff Blank**
   at the dark slab is mass 2, and **Clinker Sample** on the east ledge
   is mass 3. These are inspection choices, not inventory objects.
3. In **Hoist Cradle**, weigh exactly two samples for mass 4. Both
   glass+clinker and tuff+tuff work, in either input order. Too few
   samples leave the basket unchanged; a full unbalanced test empties
   it and the player can retry. The cradle does not move.
4. Confirm the normal room control. In a duo, each grounded actor must
   have calibrated on their own current nonce. An old ticket, removed
   authority, or rejoined stale session cannot satisfy the control.

The two real paths out remain open at every stage, including cancellation
and after a failed load. The result is a physical control check only, not
native victory, bounty, XP, territory or boss permission.

This is an **opt-in private compiler variant**, unarmed on load; without
its flag the stock room authority bytes are unchanged. With exact current
bindings, add `--blackglass-balance` to `build_private_runtime_trial.py`
to pack one room authority variant plus one dedicated counterweight pack.
The optional guard is fail-closed if the provider is absent/unarmed. The
archived room fixture cannot opt into this variant. The complete reviewed
source is bound by exact sparse mesh and proof digests. Use:

```sh
python -B world-zero/encounters/test_blackglass_balance.py PATH_TO_DUNGEONS
```

The tests verify authored support blocks, bidirectional dry paths, emitted
trigger behavior and the two-seat canonical guard. This does not claim a
native client play-through or approval to enable a server.
