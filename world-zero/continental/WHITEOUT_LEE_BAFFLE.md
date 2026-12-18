# Whiteout Roost · lee baffle

The canonical native loop begins at the lower lintel. Reaching it from
the end of the high cirque is a separate decision: the trail turns back
along a side shelf to lose 11 blocks of height before it meets the lee
court. The lintel's existing lights don't identify the first bend.

This private candidate uses eight attached blocks to make that exposed
turn read as the remains of a windbreak on the rock rib. The hand-laid
polished-tuff edge is visible from the final cirque trail and again at
the turn down. An exposed calcite face distinguishes the same rib on
the return climb. Nothing crosses the tread; the gap and the rock
remain the dominant shapes. There is no signpost, floating portal or
new route.

The exact 42-step old approach to the low seam, all 80 final signed
cirque tiles and the existing lower and dungeon routes retain matching
footing and clearance across 442 checked stances. No existing block,
gameplay anchor or state has moved; 98 other Anvil chunk packets are
literal copies. Three offline standing-eye ray hits and look-away
controls verify first occlusion, not on-foot discoverability, native
lighting or final artistic approval.

```sh
python -B world-zero/continental/whiteout_lee_baffle.py \
  EXACT_STAGE33_REHEARSAL APPROACH_PROOF WHITEOUT_L10_PROOF OUT
python -B world-zero/continental/test_whiteout_lee_baffle.py \
  EXACT_STAGE33_REHEARSAL APPROACH_PROOF WHITEOUT_L10_PROOF OUT
python -B world-zero/qa/verify_anvil_with_minecraft.py \
  OUT/Whiteout-Lee-Baffle-Anvil-Audit-Input.zip --server-jar PINNED_MOJANG_1_21_1
```

Use the existing `Iceglass-Whiteout-Approach-Proof.json` and
`Whiteout-Roost-L10-Proof.json` sources. There are no default compiler
changes. The candidate archive contains one region only and is not a
playable save on its own. The reader does not boot a server.

## Optional native route proof

```sh
world-zero/qa/gameplay/test_whiteout_lee_loop.sh EXACT_STAGE33_REHEARSAL \
  OUT/Whiteout-Lee-Baffle-Private.zip APPROACH_PROOF REPORT_JSON \
  PINNED_MOJANG_1_21_1 --accept-eula-for-this-fixture
```

The wrapper changes only one region in a disposable loopback test save.
The bot adopts Articuno through real onboarding, stages once at the
original high Ridge trail, walks both directions through the original
72-edge approach and connects the already-authored interior circuit
without another setup teleport. The scenario checks grounded server
positions, positive and look-away standing-eye rays, the sheltered
return mouth, unchanged gates/profile and a clean server stop. This is
not a graphical-client or authenticated Cobblemon validation.
