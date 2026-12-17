# Private gathering practice meter (OFF)

The current canonical Tier-I harvest proofs bind Frostpine Timber to **Lumberjack**, Stormfern Fiber to **Herbalist**, and Blackglass Copper to **Miner**. They specify the source, its quality range and tool rules, not a reviewed gathering XP curve. Workshop practice (Artisan, Alchemist, Blacksmith) belongs to recipe success and is not a substitute for gathering level.

This candidate records **one practice mark per successful extraction when its realm's meter is on**, independent of quality. It changes no output, tool requirement, reservation/depletion timer, workshop rank, class XP, contract reward, or gathering tier access. Marks are measured progress, not a balance-approved level or an unlock. A player cannot grant practice or supply an amount through a trigger. Server-owned dummy objectives persist; the per-realm meter starts OFF on every load, and a private operator may turn it off without deleting earned marks.

The three placements are in existing final success functions only, after an authentic output slot delivery, wear and shared depletion/release. Partial hits, an expired reservation, wrong tool, another worker's claim, replayed attacks against a depleted node and a failed delivery never reach these placements. The hard ceiling is merely the native signed score storage limit, not a proposed leveling threshold.

```sh
ORIGINS_REVIEWED_GATHERING_REHEARSAL=EXACT_HOSTED_ZIP python3 -m unittest -v test_gathering_practice_candidate
bash qa/gameplay/test_gathering_practice.sh EXACT_HOSTED_ZIP REPORT_JSON PINNED_VANILLA_JAR --accept-eula-for-this-fixture
```

Only the exact reviewed hosted rehearsal is admitted. The wrapper validates the unchanged base before replacing the three existing namespaces on a disposable local save. Never co-install replacements with baseline or Blackglass alias variants. The rehearsal does not imply account authentication, client-rendered graphics, production enablement, rare gatherables or a validated XP curve.
