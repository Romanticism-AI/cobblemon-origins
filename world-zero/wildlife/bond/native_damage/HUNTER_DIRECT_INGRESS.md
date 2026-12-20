# Hunter direct-hit ingress (unregistered)

The exact Fabric API 0.116.19+1.21.1 archive contains
`ServerLivingEntityEvents.AllowDamage` and `AfterDamage`. The official
[AfterDamage contract](https://maven.fabricmc.net/docs/fabric-api-0.116.17%2B1.21.1/net/fabricmc/fabric/api/entity/event/v1/ServerLivingEntityEvents.AfterDamage.html)
documents that lethal hits do not reach that callback and its float
values are not the actual hit-point delta. The compile verifier checks
the actual 0.116.19 mixin bytecode and both intermediary signatures.
In the pinned [Yarn DamageTypes mapping](https://maven.fabricmc.net/docs/yarn-1.21.1%2Bbuild.1/net/minecraft/entity/damage/DamageTypes.html#PLAYER_ATTACK),
`class_8111.field_42320` is the vanilla player attack type, distinct
from arrows and other indirect damage.

`NativeHunterDamageIngress` implements those two listener signatures.
ALLOW always returns true; it only captures finite pre-hit HP. AFTER
must refer to the exact native source, attacker, target, world, server
tick, connected player, actual unowned native Pokémon and unchanged
trusted Hunter operation. Both callbacks must also be inside the same
[exact primary Vanilla damage invocation](HUNTER_PRIMARY_VANILLA_WITNESS.md).
The callback must be unblocked and nonlethal,
and native HP must have fallen by no more than the reported damage
within float rounding. Armor, absorption, or cancelled swings are not
converted into successful-hit authority.

A supplied private host is responsible for real authenticated admission,
participant consent, the eligible controlled hostile and verified
primary target, encounter identity, and active Normal/Flying Pidgey
Bond. Online, enforced secure-profile and dedicated-server checks are
required but are not a substitute for that host. A nearby entity,
scoreboard, packet, owned Pokémon, battle clone, or native damage event
alone cannot create a permit. The host must supply an identical opaque
operation while current, increasing serials across sessions, and a
witness point from server-side evaluation, never a client ray. No
host or operation issuer is implemented here.

The correlator holds one pending pair on one thread, with at most one
eligible start per tick. A new tick drops unfinished callbacks. Duplicate
or interfering callbacks on the same victim or source fence that tick;
rejections burn the paired attempt. Replays with an old serial, replaced
session, network handler, target Pokémon or encounter cannot create a
second accepted hit. The resulting private capability exists only
during synchronous delivery to the existing `NativePidgeyKeenEye`
host bridge. Root eligibility then rechecks actual Pidgey ownership and
Hunter class; Keen Eye rechecks the loaded target and native collider
ray before any in-memory decision. The adapter does not handle projectiles, sweep secondary targets,
Quick Attack or damage-over-time.

This source does not subscribe to Fabric events, install a mixin,
establish a trusted private session, deal damage, add entity state, pay
a reward, or launch a server. OFF returns no listener. The [private lifecycle facade](PRIVATE_HUNTER_DAMAGE_HOST.md) is itself
only an explicit boundary. A separately authorized native provider
still has to attest and arm it. No real hit or authenticated cast was
demonstrated here.

## Tests

Run the existing pinned compile-reference recipe with
`--include-root-bond`; this also runs the pure correlator and
missing-authority closed-factory tests. The receipt is
[`Hunter-Direct-Ingress-Compile-Only.json`](../../../qa/evidence/Hunter-Direct-Ingress-Compile-Only.json)
under the world QA directory. It records strict compile-only evidence,
not an enabled control.
