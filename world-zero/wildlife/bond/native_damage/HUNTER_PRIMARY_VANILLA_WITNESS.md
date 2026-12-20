# Hunter: primary Vanilla attack witness (OFF)

The typed Fabric damage events now fail closed unless they are observed
inside the exact **primary** damage call in pinned Minecraft Java 1.21.1
`PlayerEntity.attack(Entity)`. That bytecode has one primary
`Entity.damage(DamageSource,float)` and a separate later
`LivingEntity.damage(DamageSource,float)` for a sweep secondary.
Matching a player-attack damage type and a player identity alone did not
establish origin at this primary call.

The optional, **unmounted** intermediary Mixin describes precisely
one redirect at the primary call, with one required/allowed match. The
same native target, damage source and float are passed to the original
Vanilla method exactly once, preserving its return value and exceptions.
A merged-handler/caller-frame check, exact identities and native server
thread constrain the synchronous proof window. No redirected scope
survives the return, exception, thread boundary or interference by a
recursive primary attack. Fabric's actual ALLOW/AFTER path must see
the same scope identity in both callbacks and still verify nonlethal
health loss. In pinned Cobblemon 1.8.4 the Pokémon override calls the
inherited Fabric damage flow before its own post-hit bookkeeping.
AFTER therefore stages only proof. Keen Eye delivery waits until the
outer native damage call returns true, before the redirect returns;
it rechecks exact HP, the approved operation and root eligibility.
False return, exceptions or ambiguous extra callbacks cannot mark.
Tag lookalikes, source reuse, delayed or secondary-hit callbacks do not
establish a Hunter mark.

The optional [private staging candidate](staging/README.md) has an exact
server-only Mixin descriptor and no entrypoint. It is not in default
bundles and does not register a Hunter host or open a server/player
connection. Offline transformation proves bytecode shape, not gameplay. Without the witnessed call, the prior complete
ALLOW/AFTER proof is deliberately insufficient and no mark is
produced. The existing independent private admission and actual Hunter
operation/bond/encounter authority are still required. No live Mixin
transformation, mod-order compatibility, authenticated Hunter hit or
in-game Keen Eye effect is shown by the [staging receipt](../../../qa/evidence/Hunter-Primary-Private-Staging-Offline.json).

Run the existing pinned official-reference offline compiler with
`--include-root-bond`. It inspects the actual Vanilla bytecode, checks
the typed redirect/guard plus the prior Fabric ABI, and runs pure
cases for nested and wrong-thread dispatch, stale scope, exact pairing,
and unmodified fallback behavior.
