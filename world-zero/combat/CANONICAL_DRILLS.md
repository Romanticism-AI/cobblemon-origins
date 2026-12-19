# Frostpine canonical starter drills (private, OFF)

Real Minecraft commands adapt all six earlier private drills, preserving names, cooldowns, ranges, damage and self-buffs. They are practice effects, not Stage II Pokémon abilities or balance approvals.

The exact Frostpine proof and sparse source bind a small Articuno-only lane; start at the western bed `[-1294,105,-455]`, target at `[-1294.5,105,-446.5]`. The starter slot must be adopted through the canonical class pack. The overworld, room bounds, safe arrival, same home realm, live Adventure admission, canonical class/arrival arming, exact sparse installer completion and a separate drill arm are checked. The native wildlife trial must be off. Reload/disarm clears pending use; an active cooldown does not disappear when a player leaves the lane.

Once authorized offline-private testing permits boot, players use `/trigger owad_use set 1`. Damage drills require an operator-prepared, inert private husk with tag `owad.frostpine_dummy`, `NoAI:1b` and `DeathLootTable:"minecraft:empty"` in the target pocket. The pack does not spawn or grant this automatically. A ray hitting another entity or a moved fixture is not eligible for scripted damage. Hit feedback derives from the damage command's success; shield/heal effects only target the player. No attack path targets native encounters. No reward, Watcher XP, native victory, or costs are written.

To reproduce, pass the exact terrain job and proof to `canonical_drills.py --proof ... --job ... --out ...`. Use the normal sparse-installer path or the equally private `operator/arm_baked` path below.

Verification: four offline geometry and output tests, including every tested sample on the aimed line independently blocked and the same route too far for melee; exact combined canonical arrival, canonical class, Frostpine sparse installer and drill package passed Mojang 1.21.1 parser (2,348 functions, 156,613 lines, zero rejects). No server, EULA, manual fixture install, live cast or client session.


## Rogue ordinary-target boundary

Incision Drill is implemented only as the private, short practice strike.
The ray check, fixed target-pocket authorization and damage command all
require the same tagged inert, lootless Vanilla husk. A normal husk,
a Pokémon, a different mob, or a player does not qualify. Speed is a
secondary effect of successful damage, not an independent action. The
Mage Burst and Hunter Aim share the same target authority. There is no
ordinary-target Rogue attack adapter to test without a managed fixture;
a player standing in an empty lane or a mock result cannot establish a hit.

Check the packaged authority without booting or manufacturing a target:

```sh
python world-zero/combat/audit_rogue_practice_authority.py \
  Frostpine-Hollow-Proof.json Frostpine-Hollow-Sparse-Job.json DRILLS.zip
ORIGINS_HUNTS=/path/to/approved/hunts python -m unittest discover \
  -s world-zero/combat -p 'test_rogue_practice_authority.py'
```

This checks byte-for-byte source composition and refuses broader target
selectors, unchecked damage, a bypass of fresh cast authority, unconditional
Rogue Speed, and cooldown mutation. It does not prove ordinary-target combat,
measured native damage, or recast timing.

## Baked-terrain qualification and feedback

`origins_canonical_drills:operator/arm_baked` is separate from sparse installation. It makes no world edits, issues no fake installer score, and requires all 79 loaded block/material and clearance witnesses at the exact two Frostpine practice beds and aimed ray. The world operator must have privately armed canonical arrival and classes. Native wildlife and the drills remain mutually exclusive regardless of arming order. Each attempted baked cast rechecks geometry, and loss of authorization closes casts. Reload disarms both modes. No force-loading.

Use `/trigger owad_use set 2` for your current drill and cooldown in ticks. Cast feedback distinguishes a registered target hit, an applied self-effect, both, and no registered effect. Hit/effect flags come from the actual command success values, not target proximity or attempted damage. These are practice results only: no XP, Watcher progress, native victories, or reward are issued.

Six offline tests passed with regenerated canonical Frostpine source via the shared path-independent habitat proof checker. The exact new drill commands passed the Mojang 1.21.1 parser in a parser-only assembly with the canonical class add-on and source-derived arrival pad functions (2,312 functions / 145,847 lines, zero rejects). No live player, world launch, EULA, installs, or combat validation.

## Hunter Aim Drill: targeted bot scenario

Run on a fresh private rehearsal ZIP that contains the canonical Frostpine
drill and the baked practice lane, with Java 21 and the gameplay runner's
lockfile dependencies installed:

```sh
bash world-zero/qa/gameplay/test_hunter_aim.sh REHEARSAL.zip RECEIPT.json \
  PINNED_JAVA_1.21.1_SERVER.jar --accept-eula-for-this-fixture
```

Pass `-` instead of a JAR path to download and verify the official pinned server.
This opt-in does not add a drill to the standard rehearsal run or arm a live
save. The existing prepare step validates the ZIP and Mojang JAR, and excludes
the native field signs for Vanilla. The unprivileged bot selects Articuno and
Hunter through the canonical menus and waits out arrival protection. Operator
setup only moves the bot to the verified lane, waits for chunk delivery, arms
the existing baked witness gate, and places one inert, lootless, knockback-
resistant vanilla husk. It never grants eligibility, writes cooldowns/health
after spawn, or runs a damage command from the console. All shots are the
player-facing trigger and all health checks are native entity NBT readback.

The receipt checks a valid hit from approximately eight blocks, unchanged
dummy health on an immediate repeat, a second hit after server ticks exhaust
cooldown, and a no-damage rejection from three blocks; the operator disarms
the drill and the server is stopped and removed. The configured four-point
hit is subject to Vanilla armor calculations. This is an offline-auth test
client on Vanilla, not production combat, a Microsoft-authenticated
Cobblemon test, or validation of native Bond/Quick Attack.

## Priest Sanctuary Drill: targeted self-heal scenario

On the same validated private rehearsal, run
`bash world-zero/qa/gameplay/test_priest_sanctuary.sh REHEARSAL.zip RECEIPT.json PINNED_SERVER.jar --accept-eula-for-this-fixture`.
Two unprivileged clients select Priest from the Articuno class desk. Both
wait for arrival protection to expire and take nonlethal Vanilla fall
damage on the unchanged Frostpine pad; only one invokes Sanctuary Drill.
The disposable fixture turns off hunger-based natural regeneration to
isolate the effect. It does not write health, status effects, or
progression. The active cast must heal the caster by one health point
and leave the wounded Priest one block away unchanged through the
complete regeneration window.

The test is deliberately limited to the existing self-only drill.
It is not a party-healing implementation, a balance approval, a
Cobblemon battle or authenticated-native Bond proof.

## Warrior Front Guard Drill: targeted mitigation scenario

```sh
bash world-zero/qa/gameplay/test_warrior_guard.sh REHEARSAL.zip RECEIPT.json \
  PINNED_JAVA_1.21.1_SERVER.jar --accept-eula-for-this-fixture
```

The same grounded Frostpine pad and a controlled seven-block fall
separate actual mitigation from the profile's success message. The
unprivileged bot becomes a level-1 Warrior through the class menu and
takes an ordinary fall first. The private operator then arms the
existing baked-witness gate. A player cast must deliver Resistance I
(amplifier 0, 40 ticks) and reduce damage for the exact same fall.
An immediate cast must be refused during cooldown. Repeat the fall
after resistance expires while cooldown is still active to check
that the unmitigated damage returns, then confirm a new cast succeeds
after ordinary server ticks end the cooldown.

The fixture turns off food-based healing, uses no dummy/tag, and
does not write damage, health, status or profile scores. Positioning
above the pad is operator setup, not travel. This is a Vanilla
self-mitigation check only, not testing the Warrior strike, threat,
Bond, production effects, or authenticated Cobblemon.

## Mage Burst Drill: focused scoped target scenario

```sh
bash world-zero/qa/gameplay/test_mage_burst.sh REHEARSAL.zip RECEIPT.json \
  PINNED_JAVA_1.21.1_SERVER.jar --accept-eula-for-this-fixture
```

This accepts only the reviewed hosted Stage20 inner archive
`865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6`
and its byte-identical canonical drill pack. It uses temporary, local Vanilla
Java 1.21.1 bots with no Microsoft credentials, no OP clients and no edited
progression. The bots choose Articuno and their classes through the game menus.
The operator only stages the canonical arm gate, practice dummies, and
controlled test positions. For line of sight, one temporary stone is placed
off the baked geometry witnesses, the witness command must still succeed,
and the block is restored to air before replaying from the same stance.

Native entity NBT readback distinguishes damage from a success message.
A similarly inert but untagged husk, Priest at the practice point, Mage beyond
9-block ray reach, Mage behind the temporary blocker, and immediate repeat
must leave the target's health unchanged. Only the designated lootless husk
may lose health on the authorized Mage cast and on recast after normal server
ticks. After the fixtures spawn, no health, cooldown, or eligibility is set from the console; the
scenario verifies disarm and leaves the original ZIP unchanged. This is not
production balance, PvP, authenticated-Cobblemon or Stage II Bond evidence.

### Optional Mage Burst target qualification

The separate private replacement makes the existing 3-damage Mage Burst
spend no cooldown if the exact inert Frostpine fixture is absent, duplicated
or misplaced. A qualified cast traces only the one authorized fixture.
Its existing range, obstruction rule and 180-tick cooldown stay unchanged.
The pack is off at load and no other class code is replaced.

The [native Vanilla receipt](../qa/evidence/Frostpine-Mage-Exact-Target-Vanilla.json)
records two valid hits on the selected target (20 → 17.06 → 14.12 HP),
an untouched decoy, and no damage to participants. No cooldown was charged
for the missing/ambiguous/wrong-position target cases. The normal wall,
range, and cooldown controls still apply. This is the unmodified Mojang
game runtime with staged practice targets, not Cobblemon targeting, Bond
or visual verification.

The optional [Hunter midpoint replay](../qa/evidence/Frostpine-Hunter-Midpoint-Block-Vanilla.json)
keeps Aim Drill's original hit stations, power, minimum range and recovery,
and adds the loaded/passable check halfway between adjacent stations.
The real private Vanilla client no longer hit through the selected diagonal
obstruction; removing that exact test block restored the hit. Below-minimum
range and immediate repeat refusals still applied. Sampling more often
does not prove continuous, hitbox-exact line of sight; no native Pokémon,
authenticated client or production activation is claimed.

The separate [combined Hunter and Mage replay](../qa/evidence/Frostpine-Ranged-Coexistence-Vanilla.json)
compiled both audited changes into one exact private Drills pack while
keeping shared/default functions and every other class unchanged. One
Vanilla server successfully ran both roles' controls: Mage refused all
three invalid original-target cases without charging and left the decoy
untouched; Hunter refused the intermediate obstruction, then hit when
it was removed. The operator removed only the explicitly marked Mage
practice fixtures between roles. The exact pack stayed off outside the
test, and all dimensions saved; this does not qualify live Cobblemon or
authenticated combat.
