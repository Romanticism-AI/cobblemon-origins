# Private Blackglass Hoist Level 6 mechanical trial

The older canonical test goes 115 horizontal blocks from the west road to Anchor Gallery and leaves through a separate east exit **at level 1**. The optional bearing afterward adds two copper sightline witnesses, not an interaction. The portal-less canonical dungeon already has three traversable chambers and a signed retreat. The older local balance lab has different coordinates, starts with disabled tags by default, and is not this canonical runtime.

This scoped candidate only borrows the older two-samples/total-four premise. It places five removable native interaction fixtures outside the existing movement path, with no world block changes. At the **Anchor Gallery**, inspect the bearing. At the **Counterweight**, select Slag (1) or Tuff (2) and test the basket without consuming items: an empty run refuses, two unequal samples can fail and clear, a third sample refuses, two Tuff samples prove exactly four. In this narrow fixture mass 3 is intentionally absent. At the **Hoist Cradle**, the inspected and balanced player can release their personal latch. The alternate overhead stair goes out to the original **east road**; it is never physically locked against other players, and no world geometry, loot, mining grant, damage, mobs or dungeon authority changes. The old road and both mouths stay accessible even if no one solves the mechanical task.

Inputs are exact old reviewed 865e, the canonical signed Hoist proof and their original Anvil/17 Vanilla-compatible packs, plus just the pinned OFF test pack. Draft native test requires:

- A separate normally joined Level 1 Moltres Mage physically pressing the bearing; the server must record the click while the player earns no private progress. OFF publishes no control.
- Ordinary Moltres Mage reaching genuine Level 6 exactly: canonical issued pick, canonical paid first service without console items, then the first three genuine Cinderline survey completions. The qualification helpers disclose existing private-test waypoint placements; no injected level, XP, wear or rewards. Survey authority is disarmed before the Hoist trial.
- One separately disclosed placement at the original western road, then 153 physically traversed dry edges to the three chambers and 128 through the distinct east exit. The native proof requires grounded stance/material, genuine bare-hand click packets and textual outcomes; zero forced movement during the route. Duplicate inspect/release cannot change state.
- A normal leave and rejoin at the same original east road, preserving exact personal latch stage and immutable inventory/progression. Original room/authority gates remain OFF and the separate test pack is disarmed/cleaned.

```sh
python world-zero/qa/gameplay/stage_blackglass_latch.py --archive "$EXACT_865E" --proof "$CANONICAL_HOIST_PROOF" \
  --server-jar "$PINNED_MOJANG_1211_JAR" --output "$NEW_DRY_COPY"
ORIGINS_BLACKGLASS_LATCH_DRY=1 node world-zero/qa/gameplay/run.mjs "$NEW_DRY_COPY" "$UNUSED_RECEIPT" --blackglass-hoist-l6-latch-only
ORIGINS_BLACKGLASS_LATCH_STAGE="$NEW_DRY_COPY" node --test world-zero/qa/gameplay/test_blackglass_latch.mjs
ORIGINS_BLACKGLASS_LATCH_EVIDENCE="$PRIVATE_EVIDENCE" python world-zero/qa/gameplay/test_blackglass_latch_pack.py
```

Only after authorization in a new disposable slot:
```sh
world-zero/qa/gameplay/test_blackglass_latch.sh "$EXACT_865E" "$CANONICAL_HOIST_PROOF" "$NEW_RECEIPT" \
  "$PINNED_MOJANG_1211_JAR" --accept-eula-for-this-fixture
```

No official Vanilla parser, live latch, real profile creation, sustained movement, reconnect, graphics or authenticated Cobblemon play is claimed by the offline test. A native Mob/Boss proof remains separate.

## Native attempts and next stop check

The official exact 18-pack Mojang 1.21.1 parser accepted the corrected
pack (747 functions / 7,068 commands / five advancements). Native V1
failed before any player on the older missing `function` literal and
was never counted. The corrected V2 and V3 reached earned Level 6,
followed all 153 west/interior and 128 east-grounded edges, inspected
the control, verified empty/wrong/overflow denials, set mass four,
released the personal latch, and rejected a repeat. Native V3 confirmed
the original east contact after same-profile reconnect, direct server
`Pos` and `OnGround`, unchanged class/XP and retained latch.

Neither attempt is an end-to-end success: comparing raw inventory
serialized the same component map in a different order in V3, and both
failed to confirm a clean save. The corrected comparator normalizes only
slot/component ordering, not identity, amount, names, tags, or damage.
V3's two actual snapshots were also independently compared offline:
their semantic contents matched. That review is not a new native run.

The next Linux attempt retains the 65-second stop deadline and actual
all-dimensions save + exit evidence. Only in this scope, an unfinished
save triggers a passive HotSpot thread sample after 30 seconds; no new
game command is sent. A missing sample, thread wait, timed-out kill, or
console silence cannot prove preservation. The public receipt includes
only recognized thread states and Java frame identifiers, not raw logs.
See [Oracle Java 21 diagnostic tools](https://docs.oracle.com/en/java/javase/21/troubleshoot/diagnostic-tools.html)
for the HotSpot signal. Preserve V3 separately; no Cobblemon,
authenticated play, or full dungeon-clear/payout result was observed.

## V4 native result and V5 stop experiment

V4 passed the native level-6 mechanical route and reconnect, including 153
inbound plus 128 separate east egress edges, 12 server-recorded control
presses, zero forced corrections, exact held/persisted inventory and the
signed grounded reconnect. **The full fixture failed**: vanilla stayed at
`Saving worlds`, never reported all dimensions saved, and the bounded
watchdog terminated it. The exact V4 receipt SHA-256 is
`6fe9ca39d3d5fb16a6b8b7d07032e4b1797fe5ae222d2a010442fe6a42d2dfa3`.
Its HotSpot dump places the running server thread in the vanilla
`chunk_unload` work queue; the snapshot does not establish the cause.
No authentication, Cobblemon battles, rewards, deployment or client art
was exercised.

V5 adds an independent read-only pre-stop checkpoint, after the last
bot has disconnected and all private authority gates are off. It requires
at least 120 normally elapsed world ticks, repeated native empty player
lists, no persistent Vanilla force-load tickets in the three dimensions
at both checks, unchanged selected offline profile/latch scores, and the
actual signed east chunk to report unloaded before the normal stop. The
chunk condition does not load the chunk; an initial already-unloaded state
is valid but is not recorded as observing a load-to-unload transition.
This does not enumerate transient internal chunk tickets; it checks
persistent Vanilla force-loads and the one relevant native loaded state.
There is no forced position, tick change, time edit, or `save-all flush`.
The polling is bounded and the existing SIGQUIT capture and 65-second
strict clean shutdown rule are unchanged. Passing a pre-stop drain alone
therefore cannot turn a save failure into a pass.
