# ORIGINS multi-profession candidate (inert by default)

Inspired by the separation of raw material, intermediate and use in [Wynncraft's Economy Update](https://forums.wynncraft.com/threads/1-18-the-economy-update-changelog.238340/page-9), and the terrain-specific resource routes in [Hypixel's Galatea update](https://hypixel.net/threads/hypixel-skyblock-0-23-the-foraging-update.5921261/). No system or content is copied. Three distinct local chains avoid making world traversal a compulsory starter material import:

| Realm | Gather → manufacture | Actual candidate use |
| --- | --- | --- |
| Articuno | Lumberjack Frostpine + Miner/Blacksmith Frostiron → Artisan Frostiron Brace | At matching Q, consumes one Brace to restore 4/6/8 working blows to a held Stillwing Axe, max 12. Tier II forge qualification is required for crafting. |
| Zapdos | Herbalist Stormfern Fiber → Artisan Stormfern Wrap → Alchemist Reedlock Poultice | Uses one prepared offhand poultice for 3/4/5 seconds of Speed I. No attack, control cleanse or global buff. |
| Moltres | Miner Blackglass Copper → Blacksmith Rivet → Artisan Cistern Fitting | Applies a fitting to restore 10/12/12 working uses, max 12, to a held Ashford Pick. Three units of raw copper take nine successful blows; the ordinary fitting returns ten. One-way sorting lets higher ore grades be intentionally reduced to Q1, one-for-one, so mixed quality does not trap a starter. |

Gathering nodes keep shared reservations, visuals, fixed common routes, timed Q1–3 and terrain protection. **No rare nodes currently activate**: the schema distinguishes dynamic candidates from fixed common sources. No vendor currency, extraction from untagged terrain or reprocessing cycles. Input grade is exact, products return only one unit for two or more ingredients; no quality shortcut or hidden mint. A transaction checks all input stacks and free output space, grants output and then consumes exact inputs synchronously. Profile-level operator flags and the player’s actual realm score are separate from the composer; never mix dormant Articuno/Zapdos/Moltres selectors or swap composition origins across source versions. A private proof of terrain is not authorization to mark a globally composed realm playable.

**Cook and Skinning are not production-connected.** The Cook recipe design still requires two Q1 River Pith for one Meltwater Trail Cake, but neither the station nor a native provider awards River Pith from a cast, bobber proximity or waiting. The former marker-based prototype is retired, not an available source. The contained Meltwater pool, shore bubbles and genuine native bite are verified separately; none makes a custom catch or grants the Cook ingredients. Skinning has only a locked bridge for a future authoritative encounter receipt, with dedupe for that sample and no installed native producer or player trigger. Hides have no extraction quality; the proposed Artisan binding gets its grade from timber alone.

Run `python3 -B world-zero/profession_chains.py <zip>` for inert output. The private variant takes exact `--composition`, `--sites`, `--articuno` and `--articuno-proof` inputs to validate actual stations. Use the previously built Forge and Realm Harvest in the same compatible candidate. The old `--fish-pith`/automatic byproduct path is retired until an actual native catch provider passes; the Cook contract remains distinct. `--skinning-receipt` includes its bounded recipe route and does not authorize a producer. The Articuno proof must match the exact geometry digest and reachable bench; the region maps are not release authorizations. Commands use `/trigger owrp_input set <recipe+Q>` at the matched station; usage offhand uses the configured per-realm 70/80/90 + Q. Moltres sort commands are 102/103.

This branch contains no native server launch/EULA change or automatic release enable. Test with `python3 -B world-zero/test_profession_chains.py`. Full two-player client behavior, replacement tools, settlement prices, rotating rare windows and production balance remain open.

## Workshop practice and quality progression

At each verified workshop, `/trigger owrp_input` opens a clickable recipe book. It shows the ingredients, available grades, and the player's practice in each profession there. Q1 is available once the recipe's physical and tier gates are met. One paid craft in that profession and realm unlocks Q2; three unlock Q3. The threshold is **practice, not free XP, price, combat level or time**. Paid crafts alone count; browsing, failed attempts, material sorting and using an item never give practice. Earlier aggregate counters are kept for compatibility; new profession counters start at zero in this private test candidate. Report gates independently: a Q3 order cannot earn a practice point if it fails the rank check or has missing inputs.

All three shops can sort their actual previously verified materials down to Q1 one-for-one, so high-quality-only inventories do not lock a new player out of basic practice. This sacrifices the higher grade, cannot increment quantity, cannot create practice and cannot upgrade. Existing Frostpine, Forge and realm ingredient tags and model IDs are preserved in the output, so the sorted stack still works in the original matching recipes. The optional native fishing provider produces only Q1 pith, so Cook shows only the Q1 Cake instead of an impossible Q2/Q3 menu. Skinning remains unbound from authoritative encounter data. Recipe discovery is dormant unless the matching geometry and realm are deliberately enabled externally; this compiler does not activate those flags.

### From the workshop to the field

After crafting a usable Brace, Poultice or Fitting the workshop links **Field Kit**. Open it directly with `/trigger owrp_input set 8` in the same active realm, even away from the bench. Put the matching grade in the offhand first; the menu only exposes its exact action. For repairs, hold the realm-issued tool in the main hand. The action reduces the selected offhand stack by one (not another identical stack elsewhere) only after locality, identity and tool wear checks. Articuno Brace restores 4/6/8 uses; Moltres Fitting restores 10/12/12 against the twelve-use cap. An early repair whose full value would be wasted fails without spending it. Active Speed similarly preserves the Zapdos Poultice. This uses the existing goods and flags, no new producers or unlocked realms. Abrupt failure between commands remains outside the durability guarantee.

### Canonical Zapdos and Moltres mastery

The verified canonical courts support four repeatable mixed-grade orders: Stormfern Wrap, Reedlock Poultice, Blackglass Rivet and Cistern Fitting. Choose the **output** grade. Each ingredient must be that grade or higher and match its authentic model ID and profession data. The workshop uses the lowest eligible grade first. For example, two Blackglass Copper of Q2 and Q3 can make a Q2 Rivet once Blacksmith is Journeyman; a Q1 ore cannot substitute on that order. This works without first downgrading the Q3 ore or converting unrelated stock.

Apprentice/Q1, Journeyman/Q2 and Specialist/Q3 still require 0/1/3 paid crafts in that profession and realm. Cheap sorting, failed orders and item use give no practice; unrelated professions do not advance. The workshop checks every input and available output space up front and increments mastery only after the synchronous output and debits. One output still takes the same materials; no recipe/ID or tier gains were added. A process crash between delivery and debit is outside the single-tick guarantee. This mixed-grade rule is specific to the canonical Zapdos/Moltres workshop path; the exact-grade lab, Articuno Tier II and unbound Cook/Skinning routes are unchanged.

### Private Moltres repair reserve

The stock world is unchanged. The exact optional replacement refuses a Rivet
when it would leave an issued pick with neither enough Copper, sufficient
working uses to extract the missing unit, nor a genuine Fitting compatible
with current wear. Eligible inputs still use the lowest qualifying grade.
A lost pick or inactive court cannot supply a hypothetical repair.
At one use only the Q1 Fitting can restore its full value (to eleven);
Q2 and Q3 require zero remaining uses.

```sh
python3 world-zero/canonical_workshops.py NEW_MOLTRES_RESERVE_OFF_ZIP \
  --landmarks EXACT_LANDMARK_BUILD --neutral EXACT_NEUTRAL_BUILD \
  --moltres-repair-reserve
bash world-zero/qa/gameplay/test_moltres_repair_reserve.sh \
  EXACT_HOSTED_865E_ZIP EXACT_RESERVE_OFF_ZIP NEW_REPORT_JSON OFFICIAL_MOJANG_JAR \
  --accept-eula-for-this-fixture
```

A native Vanilla player earned the first service, then mined three Copper to
reduce the actual Ashford Pick from ten uses to one. The player temporarily
dropped one authentic Q2 Copper. Trying to spend the other two on a Rivet
was refused without any inventory, wear, mastery or class XP change. The
player recovered the same Q2 Copper from the ground, made a Q1 Rivet and
Q1 Cistern Fitting using the retained Copper, and repaired to eleven uses.
This case used declared fixture placement at work venues, not walking,
item/progression grants, an authenticated Cobblemon client, or deployment.

Canonical sorting requires the authentic input model as well as the material
tag and grade, in both the read-only count and the paid removal. It cannot
convert a matching tag on a different model into valid Q1 stock. The
Articuno Frostiron Brace also verifies the actual Frostpine Timber and
Frostiron Ingot models without relaxing its exact-grade or Tier II rules.

### Optional canonical order inspection

The private runtime compiler's `--craft-inspection` option (also available on
`canonical_workshops.py`) adds **[Check Q1/Q2/Q3]** to the existing workshop
book. Inspection gives the first blocker or **[Craft one]** if the order is
ready. It checks the same cost, material identity and grade, local mastery,
repair reserve (where active), and delivery space as the paid order. A check
never debits stock or earns practice. The actual order rechecks everything;
walking away or moving materials cannot turn an old message into permission.
This replaces, rather than stacks with, the default dormant workshop pack.

Reproduce the synthetic-court compiler and offline 1.21.1 parser checks:
```sh
python3 -B -m unittest discover -s world-zero -p 'test_canonical_workshop*.py'
PYTHONPATH=world-zero python3 -B world-zero/qa/verify_workshop_inspection.py
```
No server start, release activation, or player click-through is implied.
