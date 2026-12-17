# Private realm gate (standalone test build)

This experimental builder does **not** enable any realm on the normal Articuno build. It emits a replacement core paired with a matched composer archive for a **new, disposable, local** instance only. Never install it over an existing server/save, publish this instance, or install both cores together. The accepted core SHA-256 is pinned in the builder. Current production availability is unchanged; a successful package build is not evidence of an actual server/client session.

The first input is the unchanged v1 compose manifest, with Articuno reserved at `[0,0]` and chunk-disjoint authored previews. The second input is `origins.world-zero.private-realms.v1`, with `private_test: true`, and one explicit built/verified declaration per eligible preview. Example disposable Stormlee coordinates; not world canon:

```json
{
  "schema": "origins.world-zero.private-realms.v1",
  "private_test": true,
  "sanctuaries": [
    {
      "status": "built_verified",
      "district": "stormlee",
      "realm": "zapdos",
      "sanctuary": "Stormlee Sanctuary",
      "local_anchor": [132, 88, 113],
      "absolute_anchor": [-892, 88, 881],
      "yaw": -79,
      "pitch": -3
    }
  ]
}
```

A declaration is not installation evidence. The builder verifies the source hash, dimensions, bounds, non-overlap by chunk, local authored spawn, exact X/Z translation, and solid/dry 5×5 pad with four clear levels. Runtime authorizes only after composer status 2, an installation identity matching this district/placement, and an admin action confirming all 3×3 pad chunks are permanently pinned and the live floor and two clear levels match. This tests the arrival pad only; it does not certify the whole map, PvP, Cobblemon encounters, fast travel or border enforcement.

```sh
python3 world-zero/build_private_realm_registry.py \
  --core /path/to/pinned/ORIGINS-World-Zero-1.21.1.zip \
  --compose /path/to/compose-manifest.json --registry /path/to/private-registry.json \
  --output-dir /path/to/new/output
```

For an independently authorized Java 21 / Fabric 1.21.1 test server, prepare a fresh instance of the normal platform with `ORIGINS-Private-Realm-Core.zip` as the core and the matching composer as an addon. No EULA is set or accepted by this tool. After the Articuno build shows completed and with nobody connected, run on the server console:

1. `function origins_compose:admin/stormlee/install`. Wait for `function origins_compose:admin/stormlee/status` to report 2; 0 means preflight rejected and 3 means verification failed. Do not force a score.
2. `function origins_zero:realm/zapdos/pin`. These bounded forced chunks are intentionally persistent for safe arrivals in this disposable instance.
3. Wait for chunks to load, then `function origins_zero:realm/zapdos/enable`. Rejected/no-return success means inspect and resolve the failed checks; never assign a fake score.
4. Join with a fresh ordinary player account, choose Zapdos using its menu option (or `/trigger owz_realm_pick set 20`), disconnect, restart the server, reconnect and verify the same realm. Die once in controlled conditions and check the live pad and facing. A player may refresh the menu with `/trigger owz_realm_pick set 1`. Verify a second player in Articuno retains Articuno, and that Moltres remains unavailable unless separately compiled and enabled.

The account's kingdom score is saved only on successful first travel. Rejoining does not move an enrolled player or reopen their choice. Death uses only the chosen realm, waits in neutral spectator if that pad fails and retries until safe; there is no other-kingdom fallback. The normal Articuno function files and geometry are retained byte-for-byte. Native vanilla can briefly place a player at the world's neutral spawn before datapack respawn checks; tests must distinguish that waiting point from another sanctuary. Arrival short mitigation is unchanged (not blanket invulnerability). Tests should use two accounts, introduce a pad obstruction before a death, confirm neutral waiting without realm change, repair the pad, then confirm same-realm recovery without affecting the other account.

The reviewed disposable two-annex fixture is `fixtures/private_two_realms.json`. It requires the matching laboratory non-canonical compose manifest and both exact source files; source sanctuary name, facing, anchor and declared fixture provenance must match. The second admission follows the same install/status/pin/enable sequence under `emberwell` and `moltres` and uses trigger 30. Each realm checks its own placement proof and pad; enabling one does not enable the other. Demonstrate this by choosing Zapdos while Moltres remains unavailable, enabling Moltres separately in a later empty-server window, and confirming each account remains bound to its own realm through restart and death. Neither the fixture nor the produced core is a replacement for the already completed dormant-annex acceptance run.

For the current full authored lab, build one coherent alternative with
`python world-zero/build_multirealm_playtest.py --lab LAB --catalog CATALOG --output-dir FRESH_OUTPUT --java java`.
It checks each original archive hash, replaces (never overlays) the core and
composer, binds the original workshop and field order anchors, and includes
only the **dormant** version of the duo proof. Its manifest distinguishes that
offline evidence from a server/client playtest. The default laboratory and
the continental geometry are unchanged.
