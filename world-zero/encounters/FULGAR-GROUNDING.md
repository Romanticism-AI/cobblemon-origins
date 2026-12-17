# Fulgar Runworks: Grounding Inspection

This is a standalone private Level 6 candidate for the **canonical
continental Fulgar Runworks**, not the historical Lab. It is not part of
any existing rehearsal, release or public runtime and defaults OFF.

| Move | Physical station | What the player learns |
| --- | --- | --- |
| Inspect Intake | Load Bay, tuff-brick deck (2381,113,227) | The intake can be isolated, but charge remains in the bus. |
| Ground Bus | Conductor Court raised catwalk (2402,115,219) | Select the blue **Ground Bus**, not the red **Live Bypass**. |
| Release Residual Charge | Runworks Chamber stone-brick threshold (2417,113,227) | With the bus grounded, record the private discharge inspection. |

The blue and red clickable ports sit one block either side of the
reviewed Conductor Court stance, at X2403 and X2401. Their labels and
collision-free hitboxes are temporary. Right-clicking out of order tells
the player the next station by name and by physical feature. Using the
red bypass at step two changes nothing and explains where to recover.
Repeated clicks after completion report the existing private acknowledgment
and do not transition or grant anything. Inspection state belongs to the
individual player, not all nearby players, and is cleared on reload or
operator disarm. It is not a guardian clear or dungeon attendance flag.

Only grounded Adventure players in the Overworld with bound Zapdos home,
an equipped canonical starter ability/class, no pending death, and class
level 6+ can interact. Both canonical arrival/class gates and this pack's
own private gate must be armed. Exact station supports/headroom and an
overhead geometry witness are rechecked on activation and click. Leaving
the marker's small range yields no state change. Labels are created only
near a loaded valid station. The pack supplies no XP, reward, boss, damage,
door changes, block edits, teleport, forceload, new trail or public hooks.

The central Runworks Chamber Guardian position (2426,113,227) is
reserved, untouched and never supplied with a marker. The release test
lives on the existing outer transfer threshold. The offline compiler
checks reciprocal dry access inside the reviewed Fulgar job and an
independent service retreat even with a simulated closed encounter
barrier. It also checks both alternate catwalk landmarks after
a proof-only closure of middle freight. These are only graph checks:
nothing closes a gate in-game or edits a floor.

## Rebuild and acceptance boundaries

Requires the exact approved continental mask, canonical sparse job
(d85c95e0…) and canonical geometry proof (4e993e54…). The compiler
rejects altered source bytes, binds each hitbox and label to reviewed
dry clearance, and writes a fresh deterministic ZIP. No shipping or
default migration.

    python3 world-zero/encounters/fulgar_grounding.py --mask Continental-Masks.json.gz --job Fulgar-Runworks-L6-Sparse-Job.json --proof Fulgar-Runworks-L6-Proof.json --output ORIGINS-Fulgar-Grounding-OFF.zip
    python3 world-zero/encounters/test_fulgar_grounding.py Continental-Masks.json.gz Fulgar-Runworks-L6-Sparse-Job.json Fulgar-Runworks-L6-Proof.json

In a future fresh private review copy, the operator would explicitly arm
origins_fulgar_grounding:operator/arm after the canonical dependencies;
operator/disarm closes clicks and clears private progress. Before
integration, test real right clicks in a clean, pinned Minecraft client:
locked player, wrong order, bypass negative, corrected positive, replay,
second player's independent state, disarm and restart. Check text-display
legibility on the narrow catwalk and physical retreat with an empty
chamber. Offline tests do not verify Java datapack parsing or client UX.


CI also runs `audit_fulgar_pack.py` beside the source-verified canonical
pack set. It checks the base pack hashes, uses the known syntax-only Field
Signs substitute, and writes the optional Fulgar ZIP and a Mojang 1.21.1
parser receipt. It never adds Fulgar to the default rehearsal. In
particular, an accepted parser result does not show who clicked the controls
or whether the route works with actual clients.


The optional two-bot runner only accepts its exact reviewed source
rehearsal and overlay, in a fresh disposable loopback fixture:

```sh
bash world-zero/qa/gameplay/test_fulgar_grounding.sh ORIGINAL.zip FULGAR.zip \
  RECEIPT.json PINNED_SERVER.jar --accept-eula-for-this-fixture
```

Both clients earn level 6 before shared testing. A separate early click
is refused at level 1. The test exercises wrong order, the red decoy,
individual progress, repeat completion, four server-side labels and the
covered rear retreat. Fixture placement at gameplay checkpoints is
declared; it is not a continuous route from Stormlee Sanctuary. A
changed input archive is reported as untested, not assigned a green
result from the previously reviewed save.
