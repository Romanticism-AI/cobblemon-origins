# Stage II candidate item registry — OFF

Pinned v0.22 source and exact standard runtime package c3980ea5…:
77 canonical tables (154 rows), 13 proposal-only tables (26 rows),
153 distinct identities overall, 136 of them canonical. Eighteen shared
reagents reuse one stable identity each; species-specific drops are scoped
to a family. Adjacent fallback model thresholds are reserved. All 18
server packs and two exact client packs were scanned for conflicts; arbitrary
additional packs are not certified. No generated sprite or selector is
assigned by this registry.

The initial JSON component-object encoding failed the actual Minecraft
Java 1.21.1 ItemStack decoder. The corrected candidate uses a serialized
text-component JSON string. The exact native encoder simplifies a literal
component to a JSON string containing a JSON string and omits the default
64 stack-size override. Both reviewed forms have explicit strict structural
matching; all other component differences remain refused. Actual ItemStack
codec roundtrips of all 153 descriptors and two negative controls passed
against the official pinned Mojang bundle, including native max stack 64.
No player inventory, world, payment, ownership or provenance is inferred.
A matching descriptor alone is not an issuance receipt.

```sh
ORIGINS_STAGE_II_CATALOG=EXACT_CATALOG ORIGINS_CURRENT_RUNTIME_ZIP=EXACT_RUNTIME \
  python3 -B world-zero/wildlife/test_drop_item_registry.py
python3 -B world-zero/wildlife/drop_item_registry.py --catalog EXACT_CATALOG \
  --runtime EXACT_RUNTIME --out ABSENT_REPORT.json
python3 -B world-zero/qa/verify_drop_item_codec.py ABSENT_REPORT.json \
  --server-jar EXACT_MOJANG_SERVER.jar
```

Exact registry report SHA256
c644d732cc456375019f3dc7ff3d8e2d4ae10c8ce2c958407f699e4a6a6faa1e.
The report stays marked nativeCodecVerified:false because generation does
not launch the separate verifier. The native codec test is a distinct
witness. The linked optional signature recipe quotes use this registry,
preserve shared/rare distinctions and do not execute an inventory debit.
