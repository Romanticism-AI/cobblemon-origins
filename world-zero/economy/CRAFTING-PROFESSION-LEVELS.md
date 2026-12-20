# Optional crafting profession XP — OFF

Artisan, Blacksmith and Alchemist acquire separate global level 1–10
progress only at successful paid crafting boundaries in the exact current
five-workshop-recipe package. Existing local paid practice, recipe grade
rules and tool/forge qualification do not change. The three professions
are distinct progression scores, not one realm rank.

Cumulative thresholds: 0, 16, 40, 80, 132, 196, 272, 360, 460, 576.
Base XP per Q1 paid manufacture: Frostiron Brace 10 (qualified forge work),
Stormfern Wrap and Blackglass Rivet 8 (two inputs), Reedlock Poultice and
Cistern Fitting 12 (one manufactured intermediary plus raw input). Q2/Q3
add 2/4 XP, reflecting harder materials but without multiplying rewards.
First paid version of each recipe adds its base XP once; changing grade
cannot reset that bonus. This is a preliminary labor-weighted curve, not
an observed long-session economy or market price.

The optional pack consumes a one-shot exact recipe/grade success marker
after the original grant and paid-practice increments; every receiver
checks live Adventure actor, realm, canonical workshop court, existing
give success and separate operator gate. It creates no item, money,
materials, tier authority, rank, class XP or new recipe. It neither
changes preflight denials nor awards on a failed payment. Nonpersistent
requests are reset on load/disarm. Cook and Skinning are different source
paths and are not mounted here.

Three deterministic compiler/test groups passed, including exact original
transaction replay minus the two new post-payment lines per grade.
The official Minecraft 1.21.1 parser accepted the compiled replacement
with the current stock canonical companions (4,918 functions / 307,167
lines / zero rejects). Actual paid native workshops were not played using
this optional XP overlay.

```sh
ORIGINS_CURRENT_WORKSHOPS=EXACT_WORKSHOP_ZIP python3 -B world-zero/test_crafting_profession_levels.py
python3 -B world-zero/crafting_profession_levels.py EXACT_WORKSHOP_ZIP Crafting-Levels-OFF.zip
```
Exact output SHA256 bdaf94c847c42b5c998f189064228c8e2452a575daa158207910c0377d9c1f71.

A separately pinned scoped-workshop variant (exact inspection, deferred
wear, scoped requests and fitting regrade) accepts the same post-paid
XP insertion without losing the prior controls. Output SHA256
a239db367481d20db7503e5f23543c795121be76e45bde2ca44ea7fd46b0f277.
The integrated 19-pack compatibility candidate uses this exact variant,
all three matching gathering variants, and an exact scoped Cook peer.
The original standard XP archive remains unchanged.
