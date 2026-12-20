# Signature pilot: ten-slot admission and revocation (OFF)

The existing SQLite slot/request ledger now has an optional, separate authority
for its reserved `origins_signature:` namespace. A row still represents a
requested slot binding, not an item, stats, an effect, or inventory transfer.
The public runtime opener still always refuses. No callback, action, provider,
pack, or automatic activation is registered.

- Trackplate Greaves (Articuno): authentic Q1 Feet, current Hunter, owned
  standard-root Swinub F028 Bond, species authorization and Ice or Ground affinity.
- Riveted Oreguard (Zapdos): authentic Q2 Chest, standard-root Aron F033,
  species authorization and Steel or Rock affinity, **Guardian reserved**.
  Canonical class 6 remains reserved and this admission refuses all current
  player classes for Oreguard. The recipe may be represented in the dormant
  proposal; this module does not pretend its intended class is playable.
- Pursuit Horn (Moltres): authentic Q3 Relic, current Hunter, owned
  standard-root Houndour F075 Bond, species authorization and Dark or Fire affinity.

The source proposal keys, exact shape, grades, role and possible elements are
checked against the compiled, runtime-pinned recipe book and Stage II rows.
The proposed pilot rule requires an authorized family and at least one
matching elemental affinity; neither is awarded or inferred from an item
label, a rank, or possessing a same-species Pokémon. The trusted host must
independently prove the current authenticated actor, profile revision, native
party custody/ownership, base standard form and active Bond. The proof treats
a family-only claim and an elemental-only claim as insufficient. The authority
is re-read synchronously and the issued instance must survive the observation.
The deterministic evidence digest is an audit reference, not a capability.
There is no realm comparison after authentic issuance/ownership; station
requirements are a recipe question, not an equipment permission.

The same durable unique instance constraint applies across all slots and
accounts. The dormant host may reconcile a confirmed affinity/Bond/role loss
or an independently confirmed custody revoke against an exact previously
accepted equip UUID. A timeout, vanished session, malformed/changed read or
missing provider does not silently unequip. An old revoke cannot remove a
later re-equip of the *same* instance. The slot deletion and standard
`unequip` history append commit under one transaction; replay of the original
equip request cannot restore it. Read-only profile views already hide unverifiable
slots without mutation. No cooldown, projectile modifier, attribute or identity
was granted. A future native path must independently authenticate, settle and
revalidate on its own event boundary; the test provider is not that path.

```sh
ORIGINS_STAGE_II_CATALOG=EXACT_STAGE_II \
ORIGINS_CURRENT_RUNTIME_ZIP=EXACT_RUNTIME \
python3 -B -m unittest discover -s world-zero/equipment -v
```
