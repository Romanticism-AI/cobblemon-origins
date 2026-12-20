# Optional signature recipes, draft and OFF

Exact Stage II v0.22 drops are consumed by a source-level recipe plan, not a
native handler. Use either common-only or deliberately include the exact rare
already in stock. Both paths return the same planned gear identity and grade.
Do not advertise the rare as generally faster: at a 5% modeled rate it alone
averages 20 eligible independent victories, before counting common materials.
The deterministic fallback is deterministic in its cost, **not** in the drops.
No rare, signature item, or loot roll advances/restricts required character
levels, dungeons, realm access, class XP or practice.

| Existing authored hunt (candidate) | Optional piece | Local profession and grade | Common-only / rare substitution | Current workshop materials |
|---|---|---|---|---|
| Frostpine Hollow, Swinub F028 Lv3 (Articuno) | Trackplate Greaves (Feet) | Artisan, Q1; 0 paid crafts; qualified Tier II forge | 12 Glacial Shard / 5 Glacial Shard + 1 Scentstone Nodule | 2 Frostpine Timber + 1 Frostiron Ingot; retain 2 extra Timber |
| Reedglass Fracture Lee, Aron F033 Lv4 (Zapdos) | Riveted Oreguard (Chest) | Blacksmith, Q2; 1 paid local craft | 11 Ironstone Chip / 4 Ironstone Chip + 1 Magnetite Scale | 1 Stormfern Wrap + 1 Stormfern Fiber; retain 1 extra Wrap |
| Kilnward Rim Lee, Houndour F075 Lv7 (Moltres) | Pursuit Horn (Relic) | Artisan, Q3; 3 paid local crafts | 11 Dusk Soot / 4 Dusk Soot + 1 Hollow Hornstone | 1 Cistern Fitting + 1 Blackglass Rivet; retain a separate Q1 Fitting |

The common-only estimated eligible victories for the drop portion are 16.00,
14.67 and 16.92. These are simple quantity/rate calculations from the pinned
tables, not field uptime, route duration, actual player reports or a price model.
All three charge **0 Gold**; the starter economy has no verified Gold acquisition
and settlement route. Here the explicit sinks are combat drops, manufactured
goods, rate-limited gathering labor, and established local practice.
Same-or-higher authentic candidate material grades qualify, lowest eligible
grade first, after protecting the separate repair minimum. A Q2 or Q3 Fitting is
not substituted for the Moltres Q1 reserve. Output grade here records recipe
tier/practice only and does not specify stats, effect, durability or extra XP.

The original Stage II common/rare counts are retained in the rare alternative.
The modern materials and common-only alt are proposals, not approved treatment
of legacy notes or IDs. No current bar/goods ID is aliased to a legacy component.
The pinned Drop Item Registry directly supplies the identities and exact
per-species drop policy; no recipe-local aliases remain. Shared drops are one
registry identity across applicable species; signature rares remain family-
specific. Quotes consume a bounded list of unique observed inventory slot
numbers and exact native-stack descriptors. A known foreign canonical item
contributes zero to the current recipe. Proposed-only items, legacy names,
incorrect carrier/model/data, and a duplicate slot are refused instead of
interpreting the displayed name. Structural descriptor matching is not proof of
issuance or current supply; a canonical shared item may be indistinguishable
by design from the same identity named by a proposal. Exact item/slot/name,
local profession, source pin, material graph, grade, stock and repair reserves
are validated in this compiler. No commands, recipe trigger/model IDs, item
issuance, economy writes, native affinity, or release activation are emitted.
Affinity and ownership still belong to a future authoritative equipment host,
not to either recipe path. A quote models preflight against trusted current
stock; it does not authorize a real transaction or defend against inventory
changes after the read. A future native host must atomically debit issued
stock and deliver against fresh authoritative values, and verify all acquisition
paths before a real player pilot.

```sh
python3 -B world-zero/economy/signature_recipes.py --catalog EXACT_STAGE_II --runtime EXACT_PINNED_CURRENT_RUNTIME_ZIP --out ABSENT_REPORT.json
ORIGINS_STAGE_II=EXACT_STAGE_II ORIGINS_CURRENT_RUNTIME_ZIP=EXACT_PINNED_CURRENT_RUNTIME_ZIP python3 -B world-zero/economy/test_signature_recipes.py -v
```
