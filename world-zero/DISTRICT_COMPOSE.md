# District composition · geometry-only test lane

The selected coordinates are a **test allocation**, not approved world geography. Articuno is the only live realm. Its existing 320 × 432 footprint at offset [0,0] is reserved and never regenerated here. Keep Zapdos, Moltres and their spawnpoint selection dormant until their authored routes, anchors and client checks receive separate acceptance. Geometry composition never teleports anyone, sets a spawn, writes a realm score or activates new matches. The additive pack uses `origins_compose`, with no tick entrypoint or World Zero overwrite.

## Local vs world coordinates

Author each district in its own local grid, including terrain, normalized overlays, paths, points of interest and candidate arrivals. Choose independent chunk-aligned X/Z offsets in a layout manifest, keeping Y unchanged. There are no canon offsets for Zapdos/Moltres yet. The composer translates only the exporter’s emitted block-placement coordinates and copies labelled POIs into the report. It does not translate route quests, enemy AI, combat/economy module commands or their hard-coded anchors. Plan seams, connectivity and ownership before treating multiple districts as a continent; the composer does not create an artificial barrier or terrain between them.

```json
{
  "schema": "origins.world-zero.compose.v1",
  "districts": [
    {"id":"articuno","realm":"articuno","status":"existing","origin":[0,0],"size":[320,432]},
    {"id":"zapdos","realm":"zapdos","status":"planned"},
    {"id":"moltres","realm":"moltres","status":"planned"}
  ]
}
```

- A reserved `existing` entry remains untouched. `planned` can reserve a pair of `origin` and `size` values without loading it, or leave both absent. Planned metadata cannot give a runtime anchor.
- A deliberate disposable test uses `status:"preview"`, non-overlapping chunk footprint, chunk-aligned `origin`, exact authored `size`, manifest-relative `geometry`, and its digest `sha256`. If a local test geometry advertises its own fixture realm as built, opt in to the literal `"discard_local_fixture_realm":true` for the same non-Articuno realm. That flag discards the fixture status only; it cannot activate the realm. The composition report’s translated preview point and locations are not respawns.
- The current build only creates vanilla geometry operations, not Mob/Quest/Economy rules. Do not copy any hard-coded local native addon into a translated test without a separate, reviewed coordinate-aware compilation.

```sh
python3 world-zero/compose_districts.py path/to/test-layout.json --output-dir build/district-compose
python3 -m unittest discover -s world-zero/tests -p test_compose_districts.py -v
```

Use the emitted format-48 archive only as an additive pack of a new **disposable** World Zero test instance (the platform script accepts it as `--addon-pack`). Its presence changes no blocks. After the Articuno installer is at state 2 and with all clients disconnected, the console can explicitly run `function origins_compose:admin/<test-id>/install`. Query `function origins_compose:admin/<test-id>/status`: 0 is not installed/rejected, 1 is work in progress, 2 is geometry placed with sampled probe success and **still inactive**, 3 is a failed placed-surface probe. No rebuild or delete runs automatically. If it does not reach 2, safely stop and inspect the disposable instance.

Windows never request more than **96 chunks**. Preflight checks that the exact Y-range being modified is air in every tile, by comparison with a separately verified all-air Y319 reference plane in each loaded chunk. It scans all windows before the first authored block, refuses chunks with a prior force-load ticket and releases only its own temporary windows. The server pauses placement if a client connects. This is a conservative layer-by-layer guard, not authorization to install over a live world: remove or edit nothing in an existing save and do not run parallel operator alterations during the import.

No Fabric boot, EULA acceptance, on-client renderer validation, gameplay activation or inter-kingdom path is implied by the static composition tests.


## Reproduce the current complete offline laboratory

```sh
python3 world-zero/build_world_lab.py --output-dir build/world-lab --java java
python3 world-zero/atlas/topography.py build/world-lab --output build/world-lab/ORIGINS-District-Atlas.html
```

This builds the Articuno test route, the two **inactive** district geometries,
and the private, static Minecraft-parser audit of the complete set. The atlas
comes from the exact authored block sources used by the same build. It views each
district separately and deliberately does not pretend these fixture offsets are
a live continent. For an offline lab CI artifact, the training-only Frostpine
module is explicit and requires `--training-catalog` plus the pinned catalogue
described in [PLAYTEST.md](PLAYTEST.md). Do not put these five packs in production.


For the current expanded geometry add `--frostwake --reedlock --cinderline`
and the pinned explicit training catalog. That reserves all of Articuno,
builds Reedlock Fen and Cinderline Quarry without enabling either kingdom,
and compiles their optional runtime fixtures with empty tick/load lists.
The alternate [private realm registry](PRIVATE_REALM_TEST.md) is a **replacement**
core, never included by default; it must be rebuilt against the matching
manifest and supported core digest before interactive admission testing.


Use `--frostwake --full-zapdos --full-moltres --training-catalog <pinned.json>`
to assemble all nine authored dungeon approaches in one disposable build. The
export emits a route-coverage report and fails on unreachable or too closely
spaced milestones. This does **not** enable Zapdos or Moltres, connect the
three test allocations geographically, implement the live Alpha guardians,
or certify a completed MMO. Independently verify gameplay before permitting
any private realm admission.
