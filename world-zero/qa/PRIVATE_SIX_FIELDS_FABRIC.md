# Private six-field Fabric compatibility (Cistern Outwash)

This **separate** closed Fabric fixture extends the exact five-field terrain with Cistern Outwash, starting from the same pristine canonical rehearsal. It replaces only the five expected Anvil region members relative to the original, retains the other 37 byte-for-byte, preserves all 18 approved canonical Fabric packs (including dormant Field Signs), and leaves original level metadata and the previous five-field result intact. No optional packs or launch approval.

The exact candidate is `fd095768747ab27f5d3d03ed908acb0aee3e1be496d3d274ee9541fe72aadf9a`. The separate dry worlds are not interchangeable. Five-field artifacts and five-field staging are explicitly rejected by the six-field path, as is the six-field stage by the older path. It also denies a seemingly valid six-field stage silently using the previous Outwash-region bytes.

22 loaded block witnesses are required: all previous 16, plus the original east and west road feet, the weir crossing’s exact support and clearance, and the Split Weir’s andesite sill, copper gauge and calcite. This is a check for loaded block presence, not visibility, a character’s route, or native play. One bounded JVM, online secure-profile authentication, empty enforced whitelist, no RCON/query, no ops/login, no wild or reward action. Temporary one-chunk tickets must be removed. The same authentication network limitation is tracked separately; online mode is not silently changed.

```sh
python world-zero/qa/stage_private_six_fields_fabric.py --archive "$SIX_REHEARSAL" --geometry "$SIX_FIELD_TERRAIN" \
  --proof "$SIX_FIELD_PROOF" --cache "$EXACT_FABRIC_CACHE" --config "$EXACT_NO_SPAWNING_CONFIG" --root "$NEW_DRY_COPY"
ORIGINS_FABRIC_EVIDENCE_ROOT="$EVIDENCE" ORIGINS_FIVE_FIELDS_FABRIC_CACHE="$EXACT_FABRIC_CACHE" \
  ORIGINS_FIVE_GEOMETRY="$OLDER_FIVE_FIELD_TERRAIN" python world-zero/qa/test_private_six_fields_fabric.py
```

Only for the independently authorized fixture:

```sh
python world-zero/qa/run_private_six_fields_fabric.py --stage "$ABSOLUTE_DRY_COPY" --cache "$ABSOLUTE_FABRIC_CACHE" \
  --java "$PINNED_JAVA21_BIN" --report "$NEW_REPORT" --log-dir "$PRIVATE_LOGS" --accept-eula-for-this-fixture
```

### Exact sealed runtime result

Minecraft 1.21.1 / Fabric 0.20.1 / Cobblemon 1.8.4 loaded all six private
terrain fields: 22 actual loaded-block witnesses, including both original
Cistern Outwash road contacts and the Split Weir crossing, sill, copper and
calcite. All 35 gates remained closed; 18 original canonical packs and
world identity/bounds stayed intact. Loopback online secure-profile remained
enabled, exact enforced whitelist stayed empty, and zero players or wild
entities joined the probe. All temporary tickets were released and the server
saved all dimensions cleanly. The warning for direct Minecraft Services DNS
recurred; no login or insecure configuration fallback was attempted.

Exact native receipt SHA-256:
`eb00b9008d1c5429bb6aac8911e09e31b16ac3d291b73062ac5d14aee61930e2`.
This was one compatibility start, not a proof of authenticated gameplay,
native battles, graphics, reachable routes, active hunts, or public release.
