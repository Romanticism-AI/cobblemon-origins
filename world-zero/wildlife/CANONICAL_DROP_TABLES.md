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
