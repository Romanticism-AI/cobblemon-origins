# Private Kettlecut native command smoke (not a hunt playtest)

Use the exact nine-field terrain archive (dcc93f93…); the eight-field
archive is the source of the habitat designs, not the runtime input. The
Kettlecut Anvil region is byte-identical (3b63b434…). This runner stages only
the 42 named regions and two pinned native macros, no prior world state and
no existing datapacks, players, trigger tags, host authority or progress.

From the checkout, supply the verified Fabric cache, the terrain ZIP, and
the original OFF habitat ZIPs:

```sh
TMPDIR="$NAMED_WORKSPACE_TMP" python world-zero/wildlife/kettlecut_native_smoke.py \
  --cache "$FABRIC_CACHE" --terrain "$EXACT_NINE_FIELD_ZIP" \
  --spruce-lee "$SPRUCE_LEE_OFF_ZIP" --cold-rim "$COLD_RIM_OFF_ZIP" \
  --preflight-only
```

Preflight doesn't accept a license, launch Java or prove any entity result.
For an explicitly authorized disposable native slot only, replace
`--preflight-only` with `--java "$PINNED_JAVA21" --accept-eula-for-this-fixture`.
The launcher uses loopback, online mode, secure profile, an enforced empty
whitelist and no operators. A join line is fatal.

The console separately observes async native chunk readiness and all exact
9 supports and 27 air cells per site. At the signed beds, it verifies zero
initial Pokémon/items/experience orbs, then exactly one level-4 uncatchable
Hoothoot and one level-6 uncatchable Bergmite; a selector for the other
species, regardless of level, must match zero. Nearby items and experience
must remain zero during the macro probe. The console removes only the exact
two test specimens (death loot disabled only for disposal), verifies no
surviving nearby Pokémon/item/XP entities, verifies temporary chunk ticket
release, zero players and all-dimension save with normal process exit.
Any failure is a failed proof, even if process cleanup succeeds; the
scratch world is always disposable. This does not prove natural spawning,
player eligibility, client authentication, wild behavior, battle or rewards.

The exact nine-field native no-player rehearsal passed. A single
uncatchable level-4 Hoothoot and level-6 Bergmite spawned only through the
scoped test macros. Each signed bed confirmed nine supports and 27 clear
cells. Zero prior/wrong species, players, items or XP. Both test entities
and every temporary chunk ticket were removed; Minecraft saved all
dimensions, exited cleanly, and the disposable save was deleted afterward.
The whitelist remained enabled and empty in the online-mode server.
No natural population, behavior, capture, combat or gameplay payout
is verified by this command-scoped test. Exact receipt SHA-256
`69ce292250a294d418820ad48dbd14f1fcda1b27c29fca986d87c4301fbf9114`.
