# Optional native wild-drop end observer

`WildDropEndObserver` is not in any Fabric metadata, bootstrap or reward path.
Its explicit private-server factory accepts only the exact normal shipped 1.8.4
jar loaded by Fabric, not an arbitrary file supplied as proof. A modified,
remapped or differently sourced jar fails closed. Opening and closing require
the server thread and every native observation checks it again.

The end snapshot requires PvW victory, one live player actor, one remaining
wild entity, original/specimen identity and fainting, a base form and exact
faced-opponent participation. The host boundary still has to attest the durable
reservation and original live player and wild entities being present in the
same active instance. The end event can occur after the wild entity is gone;
such endings are intentionally discarded rather than replacing missing
evidence. Battle IDs do not replace the server's encounter identity.

Verification: compile the isolated Java source with JDK 21, then run
`python world-zero/wildlife/verify_cobblemon_drop_abi.py /path/to/pinned.jar --javap /path/to/jdk21/bin/javap`.
No actual listener subscription, Minecraft player, combat, inventory operation
or bridge to outbox/staging is exercised by these offline checks.

### Signed population exclusion

The evidence-capable factory requires the same independently approved
retained-world identity lease used by private capture inspection.
It excludes both the current entity UUID and exact original Pokémon
UUID before and after the host's durable admission lookup, including
identities burned by an interrupted insertion. The old private
two-argument factory remains available to the NPC negative fixture,
but it cannot consult drop authority or emit a defeat observation.

Cobblemon 1.8.4 emits the exact end event before closing its registered
battle. The observer requires that actual registered object, the native
participant's matching identity, and the exact original Pokémon object
rather than another object with its UUID. Observing a victory still
does not deliver an item or mark an entitlement paid. No real admitted
player or battle was used by the offline verifier.

### Separate private bound-victory observer

The only positive signed candidate is F008 Bergmite, Level 6 at
Split-Ice Wash. The pinned catalog marks that root user-approved;
Spearow, Swinub, Numel and Snowcap Snom do not gain a positive
defeat proof. On the proof worker, an explicitly approved run
must first join the exact retained site B and the matching pair
in the exclusive shared identity fence. Before an observer can
subscribe, a separate CREATE_NEW record permanently consumes
that binding for the exact encounter, participant, and battle.
A missing/retired P, swapped alias, replay, missed event or crash
does not fall through to ordinary drops and cannot retry.

The independent private host still has to approve that same
live participant, original uncatchable species, registered native
PvW battle, exact encounter and retained instance immediately at
the event. Any successful emission would be a one-use opaque
`SignedObservation` through a distinct method, not an ordinary
drop observation. No supported private production host, event,
positive receipt consumer, XP, reward dispatch or entitlement
paid transition was installed by this change.

A release/ABI preflight now resolves the exact pinned event and both
subscription methods before the in-memory proof arm is consumed. Two
missing-release preflights against a real scratch bound ticket preserve
its single arm for an otherwise legitimate later subscription on that
same held worker. This is not release or recreation of the durable
consumed marker. Once subscription itself begins, failure remains spent
and fail-closed. Reentrant host inspection, closed or revoked scope
cannot issue a stale computed snapshot. The host still sees actual
delivery failures, never a synthetic retry or ordinary drop fallthrough.
