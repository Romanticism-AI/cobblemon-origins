# Private reviewed terrain pair · Iceglass + Ashen Crown

This is one integrated world for private review, not a map-only HTML
comparison and not the public/default world. It combines the already
reviewed Articuno calving shoulder and Moltres cooled lava-tube collapse.
It does **not** include Galespine or any other optional terrain, item
preview, puzzle, reward, boss, admission policy or progression change.
Galespine is a distinct Zapdos candidate and needs its own approved
native receipt and exact delta before a three-region review artifact.

Inputs: the exact hosted baseline (SHA-256 starts `865e134a`), the
canonical source root used for that hosted rehearsal, its exact current
Dungeon and six Wilderness Fields bundles, the bound Stage II catalog,
the official reference core and pinned Mojang 1.21.1 server JAR. The
named output directory must not exist. Run from the repository root:

```sh
python world-zero/qa/build_reviewed_terrain_pair.py \
  --hosted HOSTED_REHEARSAL_ZIP --evidence-root CANONICAL_SOURCE_ROOT \
  --dungeons DUNGEON_BUNDLE --fields CURRENT_SIX_FIELDS_BUNDLE \
  --catalog STAGE_II_JSON --core REFERENCE_CORE_ZIP \
  --server-jar OFFICIAL_MOJANG_JAR --output NEW_REVIEW_DIRECTORY
```

The composer enables only the two authoring flags for this output,
runs the official Anvil decoder and runtime parser, and creates a new
single rehearsal archive. It then independently decodes affected
chunks and refuses any original solid replacement, changes outside
the two approved regions, difference from either separately reviewed
region, changed runtime pack, path evidence, or non-geometry save
member, except the exactly pinned documentation-only note about the
limited JOIN/LEAVE observer. It emits `Private-Reviewed-Terrain-Pair-Proof.json`.
The build uses Java for parsing only: no gameplay listener, EULA,
client, existing save or realm deployment is involved.

The combined rehearsal must remain in the private candidate lane.
The default bot/gameplay entry points do not accept this dual candidate
and it is not a new entry in the ordinary reviewed archive allowlist.
If an explicitly authorized simultaneous walk is requested, use only
the candidate-specific runner rather than trying to admit this source
to ordinary/public modes. A successful combined parser does not by
itself verify an authenticated player, visuals, bosses or both walks
on the same live instance.


## Optional native follow-up (separate authorization)

The staged candidate-only runner checks the pinned source and native
geometry hashes before Java. It uses a single throwaway Minecraft
process to run the existing Iceglass and Ashen route/ray checks with
ordinary Adventure bots, one at a time, then shuts it down. This
signs no battle, account, room admission or production permission.

```sh
bash world-zero/qa/gameplay/test_reviewed_terrain_pair.sh PAIR_REHEARSAL_ZIP REPORT_JSON OFFICIAL_MOJANG_JAR --accept-eula-for-this-fixture
```
