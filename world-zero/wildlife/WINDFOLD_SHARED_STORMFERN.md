# Windfold shared Stormfern stock (OFF replacement)

This candidate merges three visual workfaces into the **three existing**
Rushwater Stormfern pool rows. It does not create ferns, markers, material
IDs, new stock, separate cooldowns, grade tiers, rarity, profession XP or a
second issuer. The compiler requires the byte-exact canonical stock
Stormfern archive 544e058c…, exact survey report 35a46536… and exact
Windfold Anvil 10d9509c…. Replace the stock Stormfern member only in a
reviewed future trial. Do not co-install with another Stormfern variant
(e.g. Leegrass, Backwater or Rootweave Bank). An explicit alternative below
composes *from* the exact scoped deferred-wear/XP predecessor into one
replacement; does not co-install them. No original archive/source bytes are
modified.

| Workface | Shared original pool | Authoring survey only | Verified existing closer feet | Eye ray to fern |
|---|---|---:|---|---:|
| Runnel Shelf | Rushwater Shelf | 4.159 blocks | (2563, 98, −953) | 2.510 blocks |
| Split Rib Seam | Rushwater Clay | 5.128 blocks | (2538, 103, −968) | 2.302 blocks |
| Stonebraid Seep | Rushwater Bank | 4.002 blocks | (2502, 110, −961) | 2.240 blocks |

All three nearer work cells were read directly from the exact Anvil blocks.
Each is three ordinary dry walking edges from its survey stance, avoids
trampling ferns, has clean feet/head air, support, native fern over moss, and
an unobstructed grid ray. The old survey stances cannot trigger this resource.
The native seam additionally demands living grounded exact Adventure actor
within 0.30 blocks of the center of the chosen **close** feet, loaded
unchanged terrain, exact marker center, direct current visibility and
maximum 2.75-block live eye reach. No real native click or marker test was
run. A future host must independently verify the actual event destination,
marker registration and intended visible validation before mounting.

The existing Rushwater world score holders and stock expiry/wear/delivery
functions remain the only owners of stock. A worker which lands the first
accepted cut reserves the underlying pool, bound to its original or alternate
face; the same worker cannot switch face, and no second player at either
face can consume the lease. The new face's lease also records the native
leave counter; an immediate reconnect cannot inherit the old face's claim.
At the alias the actual pool's time is recomputed even if the original
marker's chunk is not ticking. Timing stays three clips, six ticks minimum
between accepted cuts, 8–14 ticks for a quality increment, 100 tick
claim window, 500 tick regen from successful output, and normal use loss.
Full inventory does not complete the final cut, consume its final wear or
start depletion. The original place/marker/clock/service and all three
delivery functions remain byte-exact in the replacement. Reboot disarms
the alternate provider and retires its partial lease, but not shared stock
depletion or previously paid tool wear. Original holder leases are marked
as original when loading the replacement.

The native adapter is OFF and unregistered: exact dedicated online main
thread/real TCP player, world and currently indexed marker, native attack
record naming that actor at the exact saved game tick; callback verifies
stand/terrain/strict reach and a separately trusted authority must prove
the original marker instance, active authenticated session and actually
issued held Tier I shears. A scoped command capability is wiped after the
one-way callback. No client packet, name, asserted score alone or mock
fixture can arm the pack. The companion does not install an arm authority,
spawn markers, mount terrain, add extra plants, issue tools, or provide
client-facing alternate face timing visuals. A future reviewer must verify
marker/cue quality and the living player can perform the real hit, as well
as exact host authority and advanced pack coexistence. No server or EULA
change was used.

```sh
python3 -B world-zero/wildlife/windfold_stormfern_lease.py \
  --stock EXACT_CANONICAL_STORMFERN --terrain EXACT_WINDFOLD_SURVEY_ZIP \
  --survey world-zero/qa/evidence/Windfold-Stormfern-Survey-Offline.json --out ABSENT_OFF_ZIP
ORIGINS_WINDFOLD_SURVEY_ZIP=EXACT_WINDFOLD_SURVEY_ZIP ORIGINS_CANONICAL_STORMFERN=EXACT_CANONICAL_STORMFERN \
  python3 -B world-zero/wildlife/test_windfold_stormfern_lease.py -v
python3 -B world-zero/wildlife/native/windfold/verify_windfold_authority_abi.py \
  --pack EXACT_WINDFOLD_OFF_PACK --typed-inputs PINNED_REMAP_INPUTS
```

## Integrated scoped option: deferred wear and Herbalist XP

With explicit **--scoped**, pass the exact current scoped Stormfern member
9bd6dba4… (the Integrated Candidate and scoped Herbalist folders agree);
the original stock input is explicitly refused in that mode, and vice versa.
The sole output is the **618fa4f0…** optional replacement. The previous
**31501cdd…** stock-alias artifact independently rebuilds byte-identically.
Never install both outputs, or install either over a live world as an addon.

This alternative keeps the current resource protections rather than
substituting the stock per-hit debit: 3–12 genuine available Tier I uses
are required at both the initial attempt and completion, the first two
accepted clips cost **zero** uses, and the third debits **three** only
after the actual single successful output. It preserves two timing windows,
the original lease/cooldown and the single existing **+5 Herbalist XP**
award. The new paid marker is set only *after* the original paid debit,
shared depletion, release and throttle. It is consumed before evaluating
the unchanged XP gate, including if the gate is disabled. A previous
positive slot result alone cannot replay XP. Failed capacity, cross-face
competition, lost budget from another workface during an open request, or
a partial/cancelled claim award no unintended items, wear or XP. Actor
progression remains capped by the existing Herbalist subsystem; no tier,
rank or class changes are introduced.

Original lease migration binds still-valid old pending leases to the
original face. Reload drops an unfinished alternate lease and stale paid
latch only, not the shared cooldown, earned XP or original active ownership.
The scoped explicit native adapter mode is pinned to **that** pack SHA and
requires at least 3 authenticated issued shears uses, rather than 1 for the
unchanged stock lane. No new marker is planted or enabled by this addition.

Use the existing compiler invocation above with **--scoped** and the exact
scoped predecessor in **--stock**. Also set **ORIGINS_SCOPED_STORMFERN** to
the exact predecessor and run:

```sh
python3 -B -m unittest discover -s world-zero/wildlife -p 'test_windfold_stormfern*.py' -v
```

The combined current Integrated Candidate with this replacement and the
existing Field Signs syntax-only substitute passed official Java 1.21.1
parsing: **5,154 functions, 309,612 lines, 23,721 static references, zero
rejects**. Both source modes passed ten exact compiler, geometry and actual
emitted-command interpreter groups. The scoped native seam separately
type-checked against freshly remapped pinned official 1.21.1/Fabric inputs.
None of those checks started Minecraft, set an EULA, issued inventory, proved
an authenticated hit, or enabled Windfold, XP, or a new ecosystem.
