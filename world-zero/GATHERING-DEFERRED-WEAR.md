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
