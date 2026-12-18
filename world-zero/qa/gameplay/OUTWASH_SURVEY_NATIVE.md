# Outwash Maintenance Survey: isolated native QA

The original Cistern Outwash only, never the Split Spillway variant. The
preflight requires the pinned Reviewed Six dry fixture, the original
Cistern Outwash ZIP, and the exact optional survey pack. The focused scoped
runner verifies all 42 region members (one allowed replacement), all 17
canonical pack bytes and the sole extra OFF pack. Its default/general path
does not admit this staging. The test does not alter the shared fixture.

From the repository root:

```sh
world-zero/qa/gameplay/test_outwash_maintenance_preflight.sh \
  SIX_DRY Cistern-Outwash-Private.zip Outwash-Maintenance-Survey-Private.zip \
  Cistern-Split-Spillway-Private.zip UNUSED_DRY_QA_OUTPUT
```

This runs no JVM. It checks the exact positive and fails before launch for
the wrong OFF pack digest, alternate region and generic mode. For an
authorized isolated native run, use an unplayed copy of the positive
`fresh` directory with the pinned Java/runtime dependencies:

```sh
node world-zero/qa/gameplay/run.mjs FRESH_ISOLATED_COPY OUT.json --outwash-maintenance-survey-only
```

The actual native invocation must include an unused output JSON and the
explicit flag `--outwash-maintenance-survey-only`. It runs only on
loopback, in a disposable Vanilla Java 1.21.1 server with an unprivileged
Adventure protocol client. It is not a graphical, Cobblemon, authentication
or production claim. The exact normal path is 520 then 316 steps, high rim
first. Both orders have offline independent-bit contract coverage; only
the high-first order is the native walk in this scenario.

### Failure retention and correction

V1 did not file: after the first reading and 520 + 138 physical edges,
its stock Mineflayer cursor witness did not find copper at Split Weir.
The observed landing (-863.3630, 87, 757.5437) does not have the exact
copper-center ray: adjacent stone is the first hit. The same copper's near
face is open. Its immutable failure receipt hash is
`ff0815b9ab45aea0ed7eb7893cce82fe12fdb7165c66eeebe7adaa7f77dc2e7f`.

V2's local standing-eye correction did not by itself settle the player's
server orientation. The server did not accept the immediate High Rim
trigger. Its failure receipt hash is
`a88bfd9e4cb5278e978ef822193ef0d3ce8874fab34f3261f861f7d66e6e7e1d`.
The saved pose eventually contained legitimate High Rim orientation; the
test now waits for that normal rotation and observes it read-only from the
server before the trigger. No player privilege, witness range, terrain,
profile, criterion, or pack byte changed.

The preflight landing audit probes six aim points inside each exact same
target and checks that dense geometry and runtime 0.20-block sampling share
a valid ray at all 1,653 sampled grounded positions per station. This is a
sampled offline check, not evidence of arbitrary player-camera acceptance.

### V3 status

V3 observed server rotation [-124.5°, 0°] at high rim, denied the attempt
with the reading flag still 0, then waited for server rotation
[55.5°, -12.6°], recorded the real target and read back flag 1. After
outbound edge 357 of 520 the Java child was externally SIGKILLed before the
Split Weir/court completion. There was no clean save and no filed survey;
the focused run remains red. Failure receipt SHA-256:
`bd59c4624e71f4fee0118e68ec9bcd558aa1906684372b930f1d38da7193fba3`.
No production policy, fixture, or launch behavior is promoted by these tests.
