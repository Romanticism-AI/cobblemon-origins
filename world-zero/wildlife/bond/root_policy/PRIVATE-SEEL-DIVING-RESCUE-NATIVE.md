# F020 Seel / Priest — native Diving Rescue candidate (OFF)

Exact immutable Stage II v0.22 F020 agent-reviewed draft: 7-tick cast,
300-tick cooldown, eight-block line-of-sight consenting party ally
(0.78H) or caster when independently verified no allies (0.55H);
remove one exact removable non-scripted slow. No user-ratified production
coefficient claim. The existing pure policy is unchanged.

The typed adapter reads actual current native standard owned Seel,
Water Priest, same authenticated caster and receiver life/session
(using the same NativeRootBondEligibility.PrivateAdmission provider),
party membership/consent and room, native loaded block ray, actual
receiver HP/maxHP, independently verified H in fixed-point milli-health,
and exact native stock Slowness instance with independently reviewed
status kind/source/removability/duration/completeness. No custom
MMO slow or unknown status is silently classified. Roots and boss
mechanics are not removed; no item/Rescue Line, no displacement,
no Thick Fat/passive proc.

Native HP is conservatively rounded up, max HP and heal down. One
stock heal(float) is bounded to actual missing HP and must produce an
observed bounded gain. A selected native Slowness instance is re-read
before one removeStatusEffect call, with an absent-instance readback.
If both effects are due, both are preflighted in the same server-thread
operation. This does not give vanilla two-write rollback: synchronous
callbacks can change proof between heal and cleanse. Any ambiguous or
partly applied result retires the controller and is never retried;
no health rollback or status sweep. No claim of atomic positive
native combat or scripted/custom control integration.

F020 is connected to the shared private typed input gate at exact 7-tick
aim/finish. Empty rescue is NO_CHANGE; still requires private accepted
cast/party/stat/status/room authority and actual native admission. No
listener, server/client activation, native HP mutation or status removal
observed. Tests check exact catalog policy and strict single stock
heal/cleanse ABI; they do not prove positive live gameplay.

Safety: vanilla Slowness can contain a hidden lower-potency previous
status. Its exact pinned StatusEffectInstance.hiddenEffect field
(field_21830, Yarn 1.21.1+build.3) is inspected read-only. A proposed
removable slow with a hidden chain causes refusal before heal/cleanse;
the candidate never clears the whole chain to remove one instance.
