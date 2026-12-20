# Deferred harvesting wear (private hosted candidate)

Under stock Frostpine and Stormfern rules, five abandoned two-cut reservations can reduce a fresh tool from 12 to 2 uses without delivering any repair material. A three-cut extraction now cannot finish. The existing basic Stillwing Kit and Stormfern Wrap each cost two genuine units. Moltres already charges all three uses only after delivery.

This alternative charges the existing total of **three working uses only after the resource fits in the player's inventory**. The first and second strikes still reserve the node, maintain the native six-tick cadence, and allow quality timing, but charge zero. Both hit admission and the final delivery guard require three uses; the final guard also rechecks the exact local issued tool so parallel incomplete leases cannot overspend whichever harvest completes first. No resource or wear is changed by an insufficient budget or a full output inventory. Depletion/renewal and replacement repair prices are unchanged.

Abandoned reservations no longer have a durability cost. A worker can still claim again after the same natural lease expires; this change does not claim to prevent coordinated camping or redesign shared-node fairness. A denied delivery cannot extend the existing lease.

Strictly private: only paired Frostpine and Stormfern replacements derived from the exact reviewed hosted baseline. The baseline processors start OFF on load and this alternative keeps their gates and activation unchanged; installing it in a disposable rehearsal is a separate explicit decision. It is **not** bundled with or co-installed alongside the existing private gathering-practice experiment. Moltres and stock outputs are not modified.

```sh
ORIGINS_REVIEWED_GATHERING_REHEARSAL=EXACT_HOSTED_ZIP python3 -m unittest -v test_gathering_wear_candidate
bash qa/gameplay/test_gathering_wear.sh EXACT_HOSTED_ZIP REPORT_JSON PINNED_VANILLA_JAR --accept-eula-for-this-fixture
```

The paired native test also waits for an actual Frostpine lease to expire
after its first accepted hit. It checks zero wear, zero Timber, zero residual
hits, and no resource cooldown before proceeding to the full-inventory and
paid-service controls. The cooperative summary rejects a receipt missing
this observed expiration.

The exact paired review also verifies both static denial boundaries at each
of the six existing Frostpine/Stormfern nodes and each Q1–Q3 inventory
delivery: insufficient durability cannot open or mutate a lease; a full
output inventory with enough durability cannot overwrite stock, debit
wear, deplete the node, release ownership or extend the existing lease.
It checks all 36 ordinary inventory positions and intentionally rejects
mutations that refresh the lease before capacity denial or skip the Q3
occupied-slot guard. This is compiled-command analysis, not a new native
combined test or permission to co-mount independently pinned variants.

Do not combine standalone replacements by stacking ZIPs. The separate
[combined conservation + practice compiler](GATHERING-CONSERVATION-PRACTICE.md)
derives exactly one optional provider per profession and qualifies its own
sealed test mode. Historical wear-only and practice-only packs are unchanged.

A copied Stormfern SHA in the standalone runner once stopped the historical
case before Minecraft ever started. Both standalone and combined exact
pins now come from the same reviewed manifest, and an offline regression
rebuilds both versions for both providers to check the manifest. This did
not weaken the edition preflight or let either replacement enter the
other test.

The [corrected exact historical standalone run](qa/evidence/Standalone-Deferred-Wear-Stormfern-Pin-Vanilla.json)
booted normally, observed five genuine abandoned Stormfern reservations with
zero tool uses spent, and awarded only the next worker's completed resource.
The run saved all dimensions and reported zero unexpected protocol reads.
This was the standalone conservation pair, not the separate combined
practice variant or a public economy test.

## Fresh private build, separate from the historical replay

`build_private_runtime_trial.py --deferred-gathering-wear` applies the same
conservation rules to **one** newly compiled Frostpine provider and **one**
newly compiled Stormfern provider, only when physical evidence is supplied.
It does not add a second provider, alter Blackglass Copper, or arm either
harvest. The current option may be tested alongside workshop inspection,
but must not be stacked with practice, Leegrass, or old replacement ZIPs.
No claim is made that the fresh output is the older native-tested archive.
The version without this option still emits the unmodified providers.

`PYTHONPATH=world-zero python3 -B world-zero/qa/verify_deferred_gathering.py`
checks current emitted code and both replacements with the pinned Minecraft
parser, using synthetic positions and deny-only stubs for unrelated gates.
It does not open a save or exercise interaction, contention or live economy.
