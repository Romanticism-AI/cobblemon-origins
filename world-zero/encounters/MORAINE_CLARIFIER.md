# Moraine Intake: Meltwater Clarifier (OFF)

An L3 waterworks trial on the existing copper Screen Lever, copper
Settling Gauge and cyan Runner Ledge, without changing terrain or
creating fluid. A simulated intake batch has one grit, one silt and
two clear measures. Use the coarse rack to remove grit, then skim the
basin's surface to remove silt without losing clear volume. A fine
cloth clogs if fed grit; without grit it catches silt but loses one
clear measure. The bottom drain stirs up silt and also loses volume.
The Runner needs both clear measures and no residue. Retry by drawing
a fresh batch at the screen. Neither failure nor success changes the
dry exit, inventory, health, economy, egg or guardian.

Solo players operate all steps. In a duo, role 1 draws/screens, role 2
performs the exact original run's basin work, and both meet at the
Runner Ledge for the test. A fresh batch discards old settings.
Both the room nonce and the successful settling actor's disconnect
snapshot must still match. The ordinary Runner control then reads
both seats' puzzle-result markers; arbitrary stage flags are not
victory evidence. No timer or eye-ray test participates.

Native floor and hardware checks agree between the original region
and Runner Wheel V4: 26 dry edges from Screen to Basin, 44 from Basin
to Runner, and 78 from Runner to the original dry return. Altering a
known gauge fixture fails its geometry guard. Offline tests exhaust
96 emitted batch state transitions, including correct separation,
clogging, volume loss and retry. They verify the distinct role and
disconnect guards, deterministic pack assembly and untouched other
room functions.

Export the reviewed puzzle with `moraine_clarifier.py --host … --wheel …
--proof … --output …`. Use the matching exact private Starter variant
with `--private-hooks --moraine-clarifier`; do not stack this controller
with the normal one. The variant changes the Moraine entrance cue,
two Moraine combine branches and paired combine guard, and preserves
the rest of the review pack. No activation or native client trial
occurred.
