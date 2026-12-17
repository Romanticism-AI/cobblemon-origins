# Sparse geography and bounded terrain jobs

Territory and terrain are separate. An irregular continental mask (plain JSON or gzip) defines horizontal ownership only. It does not generate blocks, resize an authored core, mark a border, create a spawn zone or enable a realm. Only named, reviewed column operations become Minecraft commands. Existing Articuno plus the two previously authored test annex footprints are hard exclusions, never imported or erased by this compiler. Their exclusion coordinates are lab constraints, not geography.

## Territory

Format: `origins.world-zero.sparse-mask.v1` with integer `chunk_size: 16` and exactly `realms: {articuno, zapdos, moltres}`. Each realm has `chunks`, a list of records such as `{"cx": -101, "cz": 121, "rows": ["0003", "0000", "...16 actual rows..."]}`. Rows are local Z 0–15; each is exactly four lowercase hex digits; bit 0 means local X 0. Use `ffff` for a full row and omit entirely empty chunks. World X/Z are always signed chunk origin * 16 + local coordinate; Y is not derived or scaled. Realm masks may share a physical chunk but never claim the same column. Limits: 131,072 realm-chunk entries and 48 MiB uncompressed input. Report includes true occupied area, axis bounds, unused area of the bounding rectangle and smallest/largest occupied area ratio. A ratio is not proof of equal travel time or good geography.

    python world-zero/sparse_world.py --mask Continental-Masks.json.gz
    python world-zero/sparse_world.py --mask Continental-Masks.json.gz --minimum-realm-area-ratio 0.90

Optional balance threshold is exact, never rounded before comparison. The mask hash is SHA-256 of the **uncompressed bytes**; plain and gzip forms of those bytes yield the same hash.

## Grounded selection

A job has `schema: "origins.world-zero.sparse-job.v1"`, `private_test: true`, unique lowercase ASCII `job_id`, `mask_sha256` and `chunks`. Each selected chunk declares `realm`, signed `cx/cz`, and nonempty `columns` arrays of `[lx,lz,y_min,y_max,material]` inclusive. Only coordinates inside that realm's mask, Y −64..318, stable dry blocks (the compiler allowlist), without duplicate cells, are accepted. These records place **only** the exact listed cells. Use omission for open space; don't insert dummy columns. Fluids, air carving, falling/decorative/scheduled blocks, custom features, block entities, and terrain for the rest of the continent are not implied. At most 384 selected chunks, 4,096 cells per chunk and 160,000 placed cells per job. Several regions can be staged as separate reviewed jobs; don't package adjacent untested coordinates as one claim.

    python world-zero/sparse_world.py --mask Continental-Masks.json.gz --job selected.json --output-dir /new/disposable/output

## Isolated test only

The format-48 addon is namespaced under `origins_compose:sparse/<job-id>/` and only registers load scoreboards. Use a **new disposable local fixture** with a separately authorized Fabric/Minecraft runtime and completed World Zero core. Never install into production or an existing save. No tool here writes EULA or starts Minecraft.

With no players online the operator may explicitly call `function origins_compose:sparse/<job-id>/install`. The shared composer lock excludes concurrent district work. Each window pins a maximum of 16 selected chunks individually, never their bounding rectangle; pre-existing tickets are rejected, and the job only removes its own temporary tickets. Every preflight checks the Y319 reference cell then compares only intended mutable bands against certified air. **All** windows finish preflight before the first write. The same windows then place and verify every authored cell. Work pauses if a player joins. Use `.../status`: 0 not started, 1 running, 2 verified, 3 aborted. Failure during the writing/verification phase may leave a partially written disposable region; do not reset the score or retry it against nonempty terrain. Recreate the fixture instead. Stage 2 means exact queried cells passed, not that terrain has live players, travel or region selection. The default branch and live Lab are not changed.

## Assessment

Synthetic tests cover negative coordinates, sparse single-cell gaps, same-chunk distinct realm bits, overlapping bits, protected cores, unowned writes, invalid volume/materials, nonblocking load, bounded ticket windows and deterministic output. Offline Mojang parsing is separate from server deployment/appraisal. Use authorized server and client testing for actual data; do not extrapolate a small authored selection to all mapped land.
