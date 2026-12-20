# Gathering profession levels 1–10 (new OFF candidate)

This candidate builds three replacement packs from the exact current
canonical harvest providers, rather than editing the historical
practice-only archive or the default installed packs. Miner, Herbalist
and Lumberjack gain their own XP only after authentic output delivery,
wear and depletion/release. The optional score fields are separate
from character XP, workshop mastery and unverified higher-tier
equipment permission. No player command can provide an XP amount.

| Profession | Resource provider | Shared node cooldown | XP per completed extraction |
| --- | --- | ---: | ---: |
| Lumberjack | Frostpine Timber | 600 ticks | 6 |
| Herbalist | Stormfern Fiber | 500 ticks | 5 |
| Miner | Blackglass Copper | 700 ticks | 7 |

For three identical continuously used nodes, 20 ticks/second, this
normalizes the theoretical saturated cooldown ceiling to 36 XP/minute
for each provider. Walking, gathering swings, tool wear, contention,
failed deliveries, interruptions and repair time reduce real earnings
differently. Actual economy balance is not yet accepted. The proposed
cumulative curve is 0 / 24 / 54 / 96 / 150 / 222 / 312 / 420 / 558 / 720 XP,
giving progressively longer levels and 103–144 successful extractions
to the cap depending on profession. Each valid extraction shows the
derived level and XP, with a message on advancement. The cap cannot
overflow, and quality does not produce bonus XP. This is a first
explicit coherent candidate curve, not a claim that a higher tier has
been unlocked or the other six professions are complete.

Only one harvest provider per namespace is allowed; never mount both
the baseline and replacements. All three gates reset OFF on reload.
Three tests passed on the exact current packs (old provider files
unchanged except success-hook insertion/load and new functions).
Mojang Java 1.21.1 parsed the full replaced pack set: 4,916 functions,
306,930 lines, zero rejects. Native player harvesting and cross-player
balance are unverified.

    python3 world-zero/gathering_profession_levels.py EXACT_CURRENT_PACK_FOLDER NEW_OFF_FOLDER
    ORIGINS_CURRENT_HARVEST_PACKS=EXACT_CURRENT_PACK_FOLDER python3 -B world-zero/test_gathering_profession_levels.py

A separately pinned scoped-workshop launch profile now overlays XP on the
two exact deferred-wear providers (Frostpine/Stormfern) and the unchanged
Blackglass source. The paid delivery/stock/depletion/wear evidence is
validated before generating each XP variant. No new material or tier.
All three scoped variants coexist in the integrated 19-pack source-level
compatibility review; the old standard builds remain byte-identical.
