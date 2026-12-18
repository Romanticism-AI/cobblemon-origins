# Frostpine Hollow · Lower Meltwater Pocket

This is a suggested watery micro-place beneath the south side of the glacial
tooth in the authored level-1 side pocket, not a relocation of the old
Meltwater Bank laboratory. The current canonical save is dry. The audit
decodes the exact Anvil for all **1,018** published Hollow column tops and
checks the bounded footprint at full block resolution. No naturally enclosed
depression, source water, or plant pith host was found. The dry export format
explicitly rejects fluids and sugar cane; do not weaken it for this task.

## Minimal future terrain edit, not applied

At Y=104 only, replace these five dry tuff blocks in a separate authorized
wet-terrain change: `(-1288,-442)`, `(-1287,-442)`, `(-1288,-441)`,
`(-1287,-441)`, `(-1286,-441)` (X,Z). This creates one shallow, bent
collection pocket fed narratively by the adjacent exposed ice; no fake
flowing stream is needed. Keep the existing five stone blocks directly
under it at Y=103 and nine same-height solid tuff rim blocks; preserve
air above. Adding water atop the current floor instead has a horizontal
outlet, so no overwrite-free installer is emitted.

Dry bank stances `(-1289,105,-441)` and `(-1287,105,-440)` are 39 and 42
steps from the existing mouth. The proposed wet cells are outside the
author's mapped paths, habitat beds and timber; moving to the rear dry turn
still takes 48 steps each way in the dry graph with the proposed wet cells
blocked. None of this is in-game fluid observation. Any reviewed wet fixture
must be independently checked for fluid changes after load, player reach and
escape, source renewal, and no contact with trail, structures or habitats.

```sh
python3 world-zero/continental/audit_frostpine_meltwater.py \
  --hunts PATH/TO/REVIEWED/hunts \
  --rehearsal PATH/TO/ORIGINS-Private-Rehearsal.zip > frostpine-meltwater.json
```

## What fishing and Cook still need

- The dormant fishing laboratory uses `execute on owner` to recognize a
  nearby bobber, then awards on the tick scan and kills the bobber. That is
  neither proof of an intentional reel nor atomic interception of the
  vanilla reward around a simultaneous input/tick boundary. The lab's
  optional Pith also requires a separately gated exact cane host. No such
  host is present here; dry tuff is not an excuse to fabricate plant loot.
- For a later native private experiment, fail closed unless the exact wet
  volume, solid floor/rim, loaded bank and a normal eligible Articuno player
  are proven. At the genuine owner's rod-reel action, verify the physical
  bobber and remove or cancel the exact vanilla retrieval before any payout
  **at this marked spot only**. Elsewhere leave vanilla fishing alone. A
  bobber disappearance or player-trigger command is not a reliable reel
  receipt. No new fishing equipment, Pokémon, spawn, evolution or XP is
  approved or emitted by this audit.
- Once a source/byproduct is actually approved, grant at most one exact
  existing Q1 River Pith per verified successful catch, after checking room
  for it. Use a shared persisted renewal and one-shot consumed cast identity
  cross-checked against the bobber owner so a second actor, reconnect or
  repeated input cannot double-award. Test wrong rod/owner, outside marked
  water, reeling before the verified catch condition, inventory-full retry,
  two real players against the same depletion window, natural renewal,
  and vanilla reward preserved outside the pocket. No fake console loot.
- `Meltwater Trail Cake` is already a dormant tier-1 Cook order for **2**
  Q1 River Pith; `observed_fishing` gates it. Canonical workshops currently
  leave the fishing source disabled. Learn/catch proof and payload issuance
  must precede enabling that single private route; do not arm the old Lab
  scoreboard or activate the full Cook line based on this dry proof.

## Separate private hydrology fixture

The dry archive above stays unchanged. The optional **Lower Meltwater
Pocket** pack is a five-cell operator-only wet fixture for that exact archive,
not a new source format or production initializer:

```sh
python3 world-zero/continental/frostpine_meltwater_fixture.py Lower-Meltwater-Pocket-OFF.zip \
  --hunts PATH/TO/REVIEWED/hunts --rehearsal PATH/TO/FIVE-ROLE-REHEARSAL.zip \
  --mask PATH/TO/REVIEWED/continent/Continental-Masks.json.gz
```

The compiler rechecks the untouched bank, five stone floors, nine tuff walls,
and full clear headsheets, even above the standing tiles, against both the
exact exported Anvil and the territorial mask. The pack loads with placement
OFF. An operator alone can run `origins_meltwater_fixture:operator/arm` and
then `origins_meltwater_fixture:operator/place` in the Overworld. Both require
no logged-in players and all read-only witnesses before any block write. A
successful placement writes exactly five `minecraft:water[level=0]` sources
and disarms. There is no draining routine, chunk-load handler, ticking
function, ore/catch, tool issuance, reward, or installed target. Test only on
a fresh disposable copy and never coerce the expected dry blocks into place.

The optional QA wrapper pins the exact dry archive and exact fixture pack
before Java, observes water settle and survive datapack reload, releases only
its own temporary chunk ticket before joining a normal Articuno client,
checks the final eleven dry bank steps, and inspects the water again. It
does not initiate a cast. The first actual fishing QA must use genuine
rod/bobber ownership and a separately reviewed native reel hook before
asserting vanilla payout suppression, not a periodic bobber kill.

The optional native fixture accepts only its exact reviewed local or hosted
dry rehearsal with that rehearsal's own exact fixture ZIP. Both pass the
same physical audit and compare byte-for-byte on commands. The two fixture
ZIP digests differ because the JSON keeps the actual base archive identity.

### Actual natural bite, no payout after expiry

The exact historical private Vanilla world plus its exact five-water-cell
fixture passed a genuine random bite on the ordinary player's own bobber.
The native owner was corroborated by both the spawn packet and a server
execute-on-origin witness. Bite state and ripple/dip evidence remained
independent, the 26-tick bite expired naturally, and an ordinary reel one
tick later generated neither item/XP entities nor inventory/XP payouts.
There was no injected bite, interception, suppression hook or Cobblemon.
The test does not establish what an active-window reel would grant or
prove real Pokémon placement. Clean stop and all dimensions saved.
Receipt SHA-256:
`230b793d75c6bf52f572daba2dbbaff5cf69f1f7ed9de48bcdc4a11300d94d54`.
