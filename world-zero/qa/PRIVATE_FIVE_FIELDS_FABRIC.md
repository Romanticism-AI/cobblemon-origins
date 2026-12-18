# Private five-field Fabric compatibility only

This combines no authoring, gameplay packs, or activation: the input is the exact Gustbreak five-field geometry ZIP `1eaebc3c238e064db1cee5b144cae3f0418af24d15415518d0c913c106e8cea3`, staged into the original reviewed-six rehearsal `55cde72f…`. Exactly four Anvil regions change because original Rimefold and Slatewake share one region; the other changes are Splitreed, Kilnward and Gustbreak. All 38 other regions, 18 canonical Fabric datapacks, and original level.dat are byte-identical before start.

Unlike the separate Vanilla tests, Fabric keeps the source Field Signs pack: the actual Cobblemon registry exists here, but `#armed owfs_gate` must remain 0. No ability, reward, encounter, test-sidecar or hunt overlays are loaded. Original Vanilla rule `doMobSpawning=false` and exact historically used Cobblemon config `enableSpawning=false` are mandatory. Retain default-off canonical gates; no function is invoked to arm, move a player or create an entity.

```sh
python world-zero/qa/stage_private_five_fields_fabric.py --archive "$SIX_REHEARSAL" --geometry "$GUSTBREAK_FIVE_GEOMETRY" \
  --proof "$GUSTBREAK_FIVE_PROOF" --cache "$EXACT_FABRIC_CACHE" --config "$EXACT_NO_SPAWNING_CONFIG" --root "$NEW_DRY_COPY"
ORIGINS_FIVE_FIELDS_DRY_STAGE="$NEW_DRY_COPY" ORIGINS_FIVE_FIELDS_FABRIC_CACHE="$EXACT_FABRIC_CACHE" \
  python world-zero/qa/test_private_five_fields_fabric.py
```

Dry setup checks 16 exact block witnesses in 14 chunks, including footing + three-block air for all three sanctuary pads, signed old contacts and newer anchors in each of the five fields, plus three structures. It does **not** verify live loading. It never writes an EULA or runs Java. All existing startup state must be absent.

Only when separately authorized, the sealed runner copies the verified stage into a disposable fixture, retains loopback binding, online-mode and secure authentication, enforced empty whitelist, no ops/query/RCON/command blocks, and uses one JVM at a time for a clean stop then restart. It reads the actual 18-pack enabled list, closed gate and no-player status, world-border size and immutable world identity, and block guards after adding and removing only one diagnostic chunk ticket at a time. No synthetic users, game progression, native battle or public launch is inferred.

```sh
python world-zero/qa/run_private_five_fields_fabric.py --stage "$ABSOLUTE_DRY_COPY" --cache "$ABSOLUTE_FABRIC_CACHE" \
  --java "$PINNED_JAVA21_BIN" --report "$NEW_REPORT" --log-dir "$PRIVATE_LOGS" --accept-eula-for-this-fixture
```

### Two exact starts observed

The exact 42-region geometry (SHA-256
`1eaebc3c238e064db1cee5b144cae3f0418af24d15415518d0c913c106e8cea3`)
loaded on a disposable Minecraft 1.21.1 Fabric/Cobblemon server and restarted
in the same copy. On both starts, Minecraft confirmed all 16 signed block
witnesses across 14 loaded chunks, all three sanctuary pads, 35 closed
gates, and the original 18 canonical packs, including dormant Field Signs.
There were no optional overlays, players, player profiles, wild entities at
the probes, leaked temporary tickets, rewards, or changed world identity/
border. All dimensions saved and both processes shut down cleanly.

Online authentication and secure profiles remained enabled with an empty
enforced whitelist. Minecraft Services key retrieval failed in this
environment; no player login was attempted and there was no offline
fallback. This is real no-client runtime compatibility, not a test of
authenticated gameplay, visual quality, captures, battling, or release.
Receipt SHA-256:
`b6c746cef23760460821f49754006cfa77e68a5e9888317ac07546726b0f9fac`.
