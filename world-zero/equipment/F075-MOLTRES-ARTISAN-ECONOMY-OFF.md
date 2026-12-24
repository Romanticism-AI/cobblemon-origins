# F075 Pursuit Horn — economic reachability review (OFF)

**Canonical gate retained:** Hunter level ≥7 with living selected Houndour,
Moltres Artisan rank 3 (profession level 7 = 272 XP), ≥3 settled local paid
Artisan Workshop practices, one independently paid Q3 Cistern Fitting and
one Q3 Blackglass Rivet. After the signature debit, at least one paid Q1
Cistern Fitting must remain for actual tool recovery and the exact physical
Q1 stack must remain present. Rare route uses 4 Dusk Soot + 1 Hollow Hornstone;
common route 11 Dusk Soot. No rank, source, tier, reserve or title bypass.

## Exact canonical recipe progression

The pinned Workshop index and 126-item basic native recipe index give these
idealized fresh-account crafting lower bounds for the **same Artisan rank 3**,
not an assertion of equal gathering access or real native client completion.

| Realm | Existing local route | XP | Paid crafts (not gathering/repair) |
|---|---|---:|---:|
| Articuno | First 14 Tier-I basic Artisan titles; then first 14 Tier-II; then four Tier-II repeats | 84 + 168 + 24 = 276 | 32 basic titles |
| Zapdos | First Q1 Stormfern Wrap (16), two Q2 (10 each), twenty Q3 (12 each) | 276 | 23 Workshop Wraps |
| Moltres | First Q1 Cistern Fitting (24), two Q2 (14 each), fourteen Q3 (16 each) | 276 | 17 paid Fittings **plus 17 Rivets** |

The Articuno minimum assumes enough distinct paid recipe identities and
materials at each unlocked tier. That particular first/repeat order consumes 21 Timber, 43 independently paid
Frostiron Braces and 96 common DROP units (not a universal minimum over
alternate choices). These are consumed frame units; raw Frostiron and
Timber needed to manufacture the Braces, plus paid repair reserve, are
additional.
Zapdos Wraps alone consume 46 Fiber across that first/repeat order. Moltres
Fittings alone consume 51 Copper across their Rivet intermediates and direct
Copper, plus a paid Q1 post-signature reserve and Q3 signature inputs.
These are mechanics-derived counts from current sources, not live gameplay
or measured travel times. Articuno's F028 pilot actually requires rank 1 and
level 3; it is not numerically equivalent to F075's later level-7 pilot.

Moltres is materially reachable without lowering rank: each starter Copper
extraction is one unit at 3 wear; Q2/Q3 Fitting recovery can restore to 12,
allowing four gathers per future repair loop. One paid Fitting consumes
three Copper (two for its Rivet, one direct). After paying the next recovery
Fitting the loop accumulates one spare Copper in ideal conditions. A Q1
Fitting cannot be substituted by a Q3 reserve; final native recipe and
independent ledger both enforce the Q1 reserve. The actual signed fixture
must separately measure loop counts, rank, local practices and final credits;
detached test actors/keys do not represent a live client.

## Quality concern and proposed alternatives (not applied)

Although the minimum Cistern route is mathematically reachable, 17 nearly
identical Fitting crafts plus 17 intermediate Rivets is repetitive and much
more work than the XP display implies. The current Moltres catalog has only
18 Artisan basic titles (6 per tier), versus 42 in each other kingdom.
Its 24 remaining titles are Blacksmith, not Artisan. Counting them toward
Artisan or moving their profession silently would distort progression.

Recommended for independent MMO balance review:
- Keep the existing 272 XP gate; diversify paid Moltres Artisan supply with
  a local **Ashweave Inlay** or **Cinderbound Setting** recipe family,
  using genuinely earned local non-Copper materials (e.g., actual Sootcap
  resource custody or approved hunt outputs). Require an appropriate local
  station and exact input/output/grade/reserve proofs before a craft can
  award paid practice. Outputs should serve actual equipment/trading demand,
  not be sink-only filler. Names/stat effects/costs provisional.
- Preserve the existing first-paid per-basic-title XP bonus so a player
  can choose a useful accessory from different recipes instead of repeating
  the same repair item. Consider more balanced **Artisan recipe identities**
  in Moltres only after reviewing role, grade, economy and visual parity.
- Evaluate acquisition times in actual routes (including contested nodes,
  repair, hunts, travel and progression). Do not compensate by granting
  rank, creating credits, relaxing grade, multiplying unearned inputs, or
  treating character level as profession level.

Native gathered resource cooldowns in exact Woodland source: Articuno 600
saved ticks (30s at 20 TPS), Zapdos 500 (25s), Moltres 700 (35s). There are
three approved starter sites per realm. The signed fixture cycles one exact
Copper bed at deliberately conservative 1000-tick spacing (50s ideal at
20 TPS), excluding actual travel, competition and lag. Do not use fixture
CPU duration or these single-bed scheduling intervals as measured live
playtime. Actual counts and controlled saved-clock are distinct evidence.

No rate, profession recipe, rank, signature requirement or merchant balance
has been changed by this review.

## Exact paid detached rank proof

V91 completed the actual signed SQLite progression from the existing base.
After initial service and the first recurring repair, Artisan had 36 XP and
2 practices. The tested route needed 62 additional Q3 Copper harvests,
35 additional paid Workshop crafts and 15 repair applications over 112
shared paid revisions. Final profession XP was Artisan 302 (level 7,
19 paid practices), Blacksmith 234 (level 6, 20 practices), other 0.
Exactly one Q1 Cistern Fitting remained as recovery reserve, alongside the
one Q3 Cistern Fitting and one Q3 Blackglass Rivet for the signature debit.

All 39 committed Workshop rows, including the first four, were independently
reconstructed in released 1.21.1 native inventory/attachment codecs; each
actual compressed primary readback matched every canonical paid marker field
except independently produced native-file SHA, and rejected altered inventory.
The 67,000-tick conservative one-bed schedule is about 56 minutes ideal TPS
for this segment, excluding first service and later boss/hunt activities.
This is not measured authenticated playtime. Repeat harvest/repair signatures
in this detached loop use fixture keys and states, not live native hits.

The full funded F075 test is selected via
ORIGINS_SIGNATURE_F075_FUNDED_FIXTURE (exact canonical catalog) with the
standard corrected starter Workshop detached-native golden environment:
ORIGINS_CORRECTED_WOODLAND, ORIGINS_CORRECTED_PITH,
ORIGINS_CORRECTED_PROVIDER_CONTAINER, ORIGINS_CORRECTED_RESOURCE_MARKERS_GOLDEN,
ORIGINS_CORRECTED_STARTER_TOOL_GOLDEN, ORIGINS_CORRECTED_STARTER_HARVEST_GOLDEN,
ORIGINS_CORRECTED_STARTER_WORKSHOP_GOLDEN,
ORIGINS_RECURRING_RUNTIME_NATIVE_GOLDEN. The native replay classpath must
include actual released remapped Minecraft and its independent codec fixtures.
ORIGINS_SIGNATURE_MOVE_NATIVE_ARGS is a JSON array of exact signature-native
carrier index, basic visual stack index, historical Complete376 resource ZIP,
Complete11 trim data ZIP, pilot ZIP, and actual vanilla 1.21.1 client JAR.
ORIGINS_SIGNATURE_MOVE_NATIVE_CP is its classpath. Run
python -B -m unittest -v test_corrected_starter_workshop_service
with the exact economy/equipment/runtime/encounters module paths.

Final F075 funded rare-title fixture PASS. After detached signed Cinderline
and Blackglass milestone authority, four exact selected Houndour native
DROP compressed receipts supplied four Dusk Soot and one Hollow Hornstone.
The real native signature projection and compressed player file, independently
signed paid worker offer, common owner revision, exact consumed Q3 material
credits and retained Q1 reserve were accepted; corrupt primary was refused,
and reconnect recovered the same original serial. These are detached fixture
actors, ephemeral roll and visual keys: no actual player hunt/dungeon clear,
title grant, authenticated admission, final visual acceptance, or activation.

Evidence: qa/evidence/Dec23-F075-Actual-Funded-Signature-OFF.log.

Both fallback paths now pass the same actual detached native/worker fixture:
F028 common-only needs 12 common Glacial Shard and zero rare credit
(PASS 71.609s). F075 common-only needs 11 Dusk Soot and zero rare credit,
same exact Q3 frame and Q1 recovery reserve (PASS 205.438s). Set
ORIGINS_SIGNATURE_FUNDED_VARIANT=common for either test; default is rare.
Exact test-only review validity increases from 10,000 to 30,000 ticks
to accommodate the longer detached one-bed cadence. No runtime permit or
policy duration changed. The F075 actual common-only funded primary also
passed independent released-native equip/unequip projection with both
same-file receipt markers and the same title serial (no authenticated
actor or live GEAR worker move claim for this extra native-only test).

### Mixed useful-title alternative (modeled, not tested in native client)

The exact baseline after initial paid service/recurring repair is modeled
as 36 Artisan XP, two Artisan and Blacksmith practices, two spare Q3 Copper,
8 tool wear. The discrete simulator reproduces the observed 62 gathers,
35 Workshop crafts, 15 repairs and 302 final XP. It retains the exact
existing Q1 reserve and grade/repair rules and reproduces the reviewed
frame costs from the pinned basic recipe index.

- In modeled cycle 9, craft one extra paid Q3 Fitting, then a first
  **Ashford Forge Helm** (Tier I, 1 Fitting + 2 earned Rat Tail, first
  craft +6 Artisan XP). Preserve at least 3 Copper and 1 Q1 Fitting at
  the actual basic craft. With the same remaining repair loop, finish
  rank gate and signature Q3 frame after 54 additional gatherings,
  33 paid Workshop crafts, 13 repairs, one useful basic title,
  292 Artisan XP, and six spare Copper after signature frame.
- In modeled cycle 13, craft two extra Q3 Fittings for a first
  **Blackglass Trail Helm** (Tier II, 2 Fittings + 3 earned Warm Fur,
  first craft +12 Artisan XP, rank 2 already earned; Q2 requested output
  cap). Maintain the same reserve. Finish after 54 gathers, 35 Workshop
  crafts, 13 repairs, one useful title and 314 Artisan XP, with three
  spare Copper after signature frame.

Rat Tail and Warm Fur source sites exist in the current static native
candidate policy (splitweir-silt-verge F006 L1; blackglass-cinderwood-growlithe
F073 L5 with its own regional milestone). Their actual DROP costs are
additional; no assumed handout. The modeled comparisons count frame and
repair actions, not hunt time, trips, contention, native authenticated
playtime or actual paid mixed-title settlement. See
qa/evidence/Dec23-Moltres-Mixed-Artisan-Model-OFF.json and
model_moltres_mixed_artisan.py for exact modeled steps. No active changes.
