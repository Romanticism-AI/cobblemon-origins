# Reedglass Sluice · Diversion Gallery gangboard

This is an optional private mechanical affordance in the canonical level-3
Diversion Gallery, not the old Lab. From the original north stone footing
beneath the measuring works, a recruited Zapdos adventurer (level 3+,
legitimate home and class) can choose the **West bridge · Relief side** or
**East bridge · Intake side**. The shared winch physically rolls a weathered
dark-oak gangboard over one side of the originally dry settling channel.
The chosen bridge appears within sight of the winch; nothing changes fluid
or pressure. Both normal routes stay open. There is no inspection level,
ticket, battle, guardian, payout, or progress for touching a spot.

- West is a 4-block wholly level crossing instead of an existing 12-block
  wholly level detour between those two exact landings.
- East becomes a 3-block wholly level crossing; the previous route between
  those particular landings naturally changes height.
- Choosing an unbridged side is safe: the old floor is exactly one block
  lower, dry clay or the existing cyan trim. It can be walked across and
  left with an ordinary jump at either end. No bridge is required to reach
  the Relief Chamber, and the dry rear return remains separate.

The native candidate starts OFF. No player request writes anything unless
the operator opts into this private candidate, the player is physically
grounded at the original Winch footing, exact materials/headroom match,
the current board ownership is intact and neither deck nor either
landing is occupied. The 24-tick settling limit prevents accidental rapid
flips. An occupied or altered route is refused; it never overwrites another
block or locks a player in to make a puzzle. Visible plank blocks may be
walked on by others in the disposable fixture.

There are five reserved originally-air coordinates, never more than three
of them occupied at once. Disarm immediately disables new requests and
deferred stow waits until both footprints and landings are clear and loaded.
A reload uses the same default-OFF deferred stow logic. On a test server,
disarm and confirm **#laid owrg_ctl = 0** while the relevant chunk is still
loaded and clear before uninstalling the candidate. Do not remove the pack
while planks are still deployed.

The compiler verifies exact canonical Reedglass Job and Proof and exact
downloaded hosted rehearsal native regions. The Flood Datum and Relief
piston witnesses match literally. All signed lanes and old canonical
anchors remain reachable in both board states; the native-sourced voxel
graph also preserves an 83-step dry return from the Relief Chamber to the
entry with the encounter plane closed in an offline proof only.

    python -B world-zero/continental/reedglass_gangboard.py JOB PROOF HOSTED_REHEARSAL CANDIDATE.zip
    python -B world-zero/continental/test_reedglass_gangboard.py JOB PROOF HOSTED_REHEARSAL

Future native QA: exercise the exact optional overlay on a disposable copy
after normal Zapdos first service reaches level 3. Record real trigger
responses and first-hit rays to selected plank blocks. Walk the West level
length out and back, keep an ordinary unprivileged observer on the active
deck while the winch tries to switch, verify no mutation, then leave the
area and verify legitimate switch to East. Walk the East board and step
into the unselected one-block-dry catch, then jump out. Verify disarm stays
deferred while occupied and returns exactly five cells to original air when
vacant, with the original marks, exits, inventory and room authority
unchanged. Test setup positioning must be disclosed and never substitute
for those ordinary walks. No native server or graphical quality claim is
made by the offline compiler.
