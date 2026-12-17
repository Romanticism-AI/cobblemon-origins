# Clinker Lee, later dry Moltres field

This broad off-road field runs south of the Kilnward branch beyond Blackglass. A sheltered clinker bowl and dark glassbank basin hold older compressed lava strata without any simulated lava. A raised folded sill and glass rib mark higher views around the low, dry black outwash. No scenery repeats Scoria's terracotta fan or shallow clay-floor identity; here narrow dark seams, obsidian ribs and compressed tuff dominate the ground. Connected off-route columns fill an irregular active field, not a thin approach strip.

    python world-zero/moltres/clinker_lee.py \
      --mask /path/to/Continental-Masks.json.gz \
      --kilnward /path/to/the/18/exact/Kilnward-jobs \
      --baseline /path/to/canonical-reviewed-source-tree \
      --output /new/path/clinker

The baseline input is only the generated static canonical job folders, including dungeon jobs. Runtime, existing Minecraft saves, user data, credentials and archived installers are not visited. Every chunk used by any baseline job is locked even if it contained unoccupied columns. The tool excludes all those chunks, checks the pinned exact mask and Kilnward job manifest, and hashes the canonical source inventory it observed. The two connectors cross real existing-road chunk edges into distinct fresh chunks without overwriting a previous cell.

Two pairs of pale tuff/calcite benchmarks with copper caps mark the through route at Clinker Bowl and Glassbank Basin. Black Drain uses a separate silhouette: the low, broken obsidian ribs of a settling weir mark the optional spur, not a continuation of the haulroad. The builder adds only supported blocks outside the reserved trail shoulder, tests two visible faces per landmark from exact eye positions, and rechecks the original dry walks after construction. The ray receipts are geometric, not a rendered client impression.

It emits three geographically partitioned dry jobs, a proof JSON and an actual-block SVG plan. Reachability is computed on the authored dry voxels through the new field itself, excluding any shortcuts through the existing road. The perimeter evidence checks ordinary steps toward the still-unbuilt exterior, not jumping, falling, flight, AI, hazards or a full client. Do not activate territory, use a production save, or infer gameplay and ecology from static terrain; no creatures, fluid simulation, reward or other runtime is provided.
