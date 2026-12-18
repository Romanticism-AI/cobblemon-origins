# Private reviewed six-region terrain candidate

This is an OFF-by-default assembly of the previous exact Iceglass / Ashen
Crown / Galespine terrain triple with three separately reviewed terrain
sources: Frostpine Dead-ice Fan, Whiteout Lee Baffle and Ashford Shale Bench.
It is not a release, does not change the default world, and is intentionally
absent from the gameplay allowlists. No data pack (including optional puzzle
packs), entity, spawn rule, player progression, or level metadata is added
or replaced. No server is started.

```sh
python3 world-zero/qa/build_private_reviewed_six.py \
  --hosted HOSTED_865E --whiteout-source REVIEWED_STAGE33_1A81 \
  --triple EXACT_TRIPLE_REHEARSAL --triple-geometry EXACT_TRIPLE_GEOMETRY \
  --frostpine FROSTPINE_REGION_ZIP --frostpine-native FROSTPINE_NATIVE_JSON \
  --whiteout WHITEOUT_REGION_ZIP --whiteout-native WHITEOUT_NATIVE_JSON \
  --whiteout-approach WHITEOUT_ORIGINAL_SIGNED_APPROACH_JSON \
  --ashford ASHFORD_REGION_ZIP --ashford-native ASHFORD_NATIVE_JSON \
  --ashford-plan ASHFORD_ORIGINAL_BENCH_PLAN_JSON --overlays FIVE_EXACT_OFF_PACKS_DIR \
  --server-jar PINNED_MOJANG_1_21_1_JAR --java JAVA_21 --output NEW_REVIEW_DIR
```

The revised Whiteout source must differ from 865e in the single exact
pre-reviewed protocol document. The tool requires literal source and
candidate region hashes, exact previously reviewed terrain and native-walk
receipts, unique coverage of the six regions, and no replacements or
removals. It checks existing chunk blocks against the original level,
retains all non-target native packet bytes, and rejects a changed chunk in
any buffered geometry witness of the five exact overlay packs. It also
compares the real authored Frostpine trail, Whiteout exterior and interior
support/ray witnesses, and all Ashford retreat paths and pad cells against
the final geometry. The original 29 waypoint and signed Stormlee stances are
compared against 865e. It does not rerun comparative traversal distances for
the whole continent.

The output comprises an independently Mojang-decoded 42-region geometry ZIP,
a private dormant rehearsal ZIP, and a separate exact lineage report.
Archive output is deterministic. Native-walk evidence is from the three
standalone fixtures only, not a combined play run. Compatibility here is
voxel/anchor/codec evidence, not simultaneous activation, authenticated
Cobblemon interactions, live economic or dungeon acceptance, or visual
quality. Do not use the archive as a deployment or production world.

## Explicit geometry-only native regression

The six-region candidate is still not eligible for any general runner mode.
This separate disposable Vanilla 1.21.1 test pins the exact rehearsal
`55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453` and
its independent composition proof. It checks the literal six changed region
digests, every region's manifest digest, the unchanged level metadata, and
all 18 unchanged canonical packs. Staging omits only Cobblemon Field Signs
as in other Vanilla fixtures; all 17 expected canonical packs must remain.
No optional gameplay pack can be loaded by this test.

```sh
bash world-zero/qa/gameplay/test_reviewed_six_native.sh \
  EXACT_SIX_REHEARSAL EXACT_SIX_PROOF EXACT_TRIPLE_REHEARSAL HOSTED_865E \
  WHITEOUT_ORIGINAL_SIGNED_APPROACH_JSON ASHFORD_ORIGINAL_BENCH_PLAN_JSON \
  NEW_NATIVE_REPORT_JSON PINNED_MOJANG_1_21_1_JAR --accept-eula-for-this-fixture
```

Only ordinary Adventure entry is enabled. One Articuno Hunter follows the
two Frostpine trails and the independent Whiteout exterior/interior loop;
a separate Moltres Mage walks both Ashford paths out and back. Each case
has exactly one declared operator placement at its own verified start.
Subsequent moves are real controls, and server-confirmed route ends and a
complete nonempty receipt are required. This is one disposable server, not
one player crossing kingdoms. No claims of graphical quality, live
Cobblemon, authenticated play, spawn registration, dungeon or reward play,
or deployment. Only use the EULA flag after approval for that exact fixture.

## Workshop repair on the exact combined geography

The separate combined candidate `d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296`
keeps all 42 regions, `level.dat`, and the other 17 canonical packs
byte-identical to the reviewed six-region source. Only the exact verified
Workshop pack and its one recorded digest change. This is not a default
promotion or an instruction to boot the world publicly.

Use `qa/gameplay/build_reviewed_six_moltres.py` with the exact six-region
archive, verified reserve pack, isolated repair receipt, and six-region
native route receipt, followed by two new output paths. It uses the
unmodified rehearsal doctor. The dedicated
`qa/gameplay/test_reviewed_six_moltres.sh` takes the exact combined ZIP,
new receipt path, pinned Mojang server JAR and either `--dry-stage`
or `--accept-eula-for-this-fixture`. The dry stage does not start a game.

On the same combined source, a real Vanilla profile earned its first
service, reached one pick use, and was refused at the genuine two-Copper
boundary. It recovered the third Copper, made and spent the Fitting,
and retained eleven working uses. No attached optional pack, live
Cobblemon, campaign reward, public server or authenticated account was
involved. The tested geography's earlier route receipts remain separate.
