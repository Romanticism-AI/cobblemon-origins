# One-shot offline terrain geometry, no server

This is the batch alternative to entering one install function per sparse job. It consumes already authored, exact-mask sparse job inputs and emits a **region-geometry ZIP**, not a runnable world or an installer for an existing save. It has no world metadata, player data, entity data, EULA, gameplay state, entitlement or realm activation. It never reads or modifies a Minecraft save. Keep existing user saves out of the workflow entirely.

    python world-zero/platform/offline_anvil.py \
      --mask Continental-Masks.json.gz \
      --job band-a.json --job band-b.json --job band-c.json \
      --output /an/existing/parent/new-geometry-only.zip

Repeat --job for each reviewed sparse JSON, **not** the proof JSON or a region/datapack ZIP. The exporter validates the exact decompressed territorial mask hash; existing core exclusions; explicit private opt-in; dry stable block allowlist; signed coordinate bounds; every per-job shape, cell budget and ownership; unique job IDs; and all cross-job column claims in a disk-backed database. Several jobs may occupy disjoint columns in the same physical chunk. Limits: 256 jobs, 24,000 chunks and 8 million dry cells. No partial output is published on failure. It stages under the output's parent and atomically publishes by exclusive hard link, so run on a filesystem with hard-link support and choose an absent filename. Deleting the finished ZIP is the full undo; source data is unchanged.

The only output paths are region/r.<signed x>.<signed z>.mca, README.txt and geometry-receipt.json. The receipt records exact source job and region SHA-256, installed-geometry counts in the archive, original world-region indexing and explicit no-runtime flags. No empty chunks, data packs, markers, or filler voxels are appended. Each written region is reopened from the archive and checked against initial coordinate/identity/block digests, including palette words, heightmaps, region offsets, empty section/background semantics and precise block counts. Input land origins and gaps remain what the authors supplied. Biomes are the fallback plains codec, and lighting is marked uninitialized: no ecology, lighting QA, level metadata, generated world outside the geometry, or client visual behavior is promised.

## Independent official Mojang decoder

    python world-zero/qa/verify_anvil_with_minecraft.py new-geometry-only.zip \
      --java /path/to/java21 [--server-jar /path/to/official-1.21.1-bundle.jar]

This verifies manifest file hashes and uses the checksum-pinned Mojang RegionFile, NBT reader and block-state palette codec to read every chunk and count all authored non-air blocks. The Java checker opens only extracted **temporary copies** (the official RegionFile opens with write permission even for reads). It does not start Minecraft, deserialize a full live level, contact a server, or verify player/client gameplay. The launcher is never invoked. It does not reflect realism or playability of the surrounding terrain.

Test any future direct world wrapper separately in a fresh disposable fixture. Never put these geometry fragments into a pre-existing save.

## Combined three-realm and central preview

Use repeatable `--job-dir generated/leg-folder` to discover only exact sparse-job v1 JSONs directly in each named output folder (proofs, nested files and ZIPs are not used). Explicit `--job` remains available for the original seam sources. Malformed JSON fails the preflight instead of being silently ignored.

Add each central geometry source with `--neutral reviewed-neutral-mask.json reviewed-neutral-job.json`. This route is offline-only and does not teach the normal sparse compiler that central is a realm. The mask and job must refer to the same byte-exact realm mask digest and exact neutral mask digest, and the central polygon must be a reviewed snapshot. Central claims are tested against the exact polygon, all three realm masks, excluded legacy cores, all authored columns and the dry block allowlist. They cannot use unowned exterior land, crop a different neutral mask, include unselected mask space, or overwrite another land segment. Fixtures and receipts distinguish neutral jobs from realm jobs, without assigning a new realm or moving any spawn. Only the explicitly selected geometry is written. Retained-water previews and non-dry source assets are not implicitly included.
