# ORIGINS Stage II: drop coverage and dry-run selection

Compile the exact Stage II catalog to see which families have explicit drop tables:

```sh
python world-zero/wildlife/canonical_drop_tables.py --catalog /path/to/reviewed/catalog.json > /tmp/origins-drop-coverage.json
ORIGINS_CANONICAL_CATALOG=/path/to/reviewed/catalog.json python world-zero/wildlife/test_canonical_drop_tables.py
```

The current source enumerates 90 base species. It has 77 peer-reviewed proposals
with explicit common and rare rates and 13 user-approved design directions without
explicit table rows in this source. These are different forms of evidence: neither
provides 90 implementation-ready tables. The compiler does not guess rates,
invent items, or promote proposals to active. No tables are registered in a
datapack or attached to Cobblemon.

The pure private planner's common and rare rolls are independent and each uses
the exact published percentage and quantity. It is not a battle callback or an
evidence authenticator. Its mock fixtures are not native victories. For activation,
a reviewed server-only provider must bind the actual spawn/species/realm, defeat,
native battle ID, eligible sole participant, and fainted wild specimen. The
provider must reject client claims, captures, other forms, noneligible opponents,
and non-native kills. Real guardian evidence is a separate purpose and is not a
substitute for a wild-battle provider.

The planner is intentionally unable to deliver items. A later host would need
exact approved item IDs/assets and rate rows, an operator-controlled secret
independent per world, and atomic durable deduplication of the returned battle +
specimen identity with the authenticated recipient and grant. Replays must not
be resolved by calling the planner again and granting whatever it returns.
Construction, authentication, inventory delivery, kill/drop playtests, and any
active battle consequences are outside this module.

## Probability audit of the current proposals

```sh
python3 world-zero/wildlife/audit_rare_drop_cadence.py --catalog EXACT_STAGE_II_JSON --out NEW_REPORT.json
```

The 77 explicit rare rows are almost flat: 5% throughout the explicit
Articuno and Zapdos rows; Moltres includes a 6% row. For a 5% independent
roll, the mean is twenty eligible victories, but a player reaches at least
a 50% chance on the fourteenth victory and a 90% chance on the 45th. Even
after 30 eligible victories, about 21.46% would have none. That spread is
a more useful balance input than promising a drop every twenty fights.

The 13 missing rows remain listed rather than imputed. Every missing family
has a proposed Articuno habitat; some also have another proposed realm.
Realm totals overlap and their medians are not weighted by actual ecology.
This evaluates the rates alone, not encounters per hour, live spawn rates,
market value, approved new drops or a pity rule. Nothing is granted.

### Early Articuno: availability before rarity

The 13 missing literal rows are F001–F013. The compact approved notes
name Pidgey's Colored Feather and Amber Plumage and Bergmite's Glacial
Shard, but names alone do not grant a runtime ID, category or number.
An archival appendix and prior design notes need reconciliation before
assigning the Pidgey rarities; some appendix rows are old spellings,
not confirmation of current names. Don't silently fill a missing rate.

Cleffa's Fallen Star and Chingling's Resonant Orb are useful
**historical-label candidates** for a later availability test because
their geometry is early (165 and 294 dry steps from Stillwing). Neither
is an approved quantitative row, a new item, or a claim that an eligible
battle exists. For illustration only, if every five minutes offers an
independent chance of an eligible win, six such wins per hour in
expectation at 5% rare chance means 200 minutes to the first rare on
average, with the 90th percentile at 455 minutes. At three expected
wins per hour, those become 400 and 920 minutes. Count real encounter
contention and eligible victory before choosing rates; a required rare
must not be an early progression gate.

One optional sink to test later is a cosmetic field-journal mark at the
Trail Desk after consenting to spend exactly one already-owned
authenticated common. No first rare, repeatable reward, XP, tool tier,
skill or level-10 access should be required or granted. Neither the
pilot loot nor the sink is active or implemented by this recommendation.

Reproduce the hypothetical availability table with
`python world-zero/wildlife/audit_rare_availability.py`. It has no
game-data input, provider interface or RNG. Missing eligible access
reports no finite time instead of a false zero-minute outcome.

For the missing F001–F013 rows, the supplementary
`propose_early_drop_tables.py` compiler provides an explicit proposed
common and signature drop for each family. It preserves known names
and validates the shared reagent categories against the original
exact catalog. It does not modify the 77 existing tables or authorize
the newly proposed assignments, item IDs, or rates. Each rare has
only optional sinks and is never a level, profession, dungeon or skill
requirement. To review the separate 13-table proposal:

```sh
python3 world-zero/wildlife/propose_early_drop_tables.py --catalog exact-catalog.json --out early-proposal.json
```
