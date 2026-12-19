# Private Vanilla solo request regression

This is **not** a native Cobblemon battle test. Script syntax checked and
admission footprint decoded offline; connected-client runtime is not claimed.
Only use the already authorized disposable archive with SHA-256
`865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6`.
Do not accept EULA, enable offline mode or mount packs in any other instance.
The runner refuses to launch without an already configured loopback test
with EULA, a high port and the pinned Vanilla 1.21.1 jar.

Use a temporary sealed one-site test policy (Moraine only, nonce_low=100,
nonce_high ≥ 101, lease_ticks long enough for disconnect/close tests).
Test launch requires the private hooked canonical arrival, class, room
controller and solo-request pack. The compiler policy and staged profiles
are test fixtures only; do not copy their arms or key to any other instance.
Archive Anvil `region/r.-4.-3.mca` was read offline; at z=-1104, Y83/Y84/Y85:
- x=-1791: andesite, air, air
- x=-1790: andesite, air, air
- x=-1792: tuff, air, air

Run: `node verify_solo_request_865e.cjs /path/to/node_modules/mineflayer /path/to/already-authorized-server /path/to/local-receipt.json`.
The fixture teleports an Adventure character once to the entrance and
seeds profile/arm scores only. Tests use the ordinary `/trigger osa_enter`
and assert no nonce issuance while dormant, underleveled, in a foreign
realm or submitting an invalid amount. Only exact physical geometry
can proceed to stage zero (no victory); repeat cannot issue a second
nonce; after disarming the trigger is denied. It then stops the server
cleanly. If the entrance does not match the verified witness, only a
negative geometry result is recorded.

The historical compiled inert pack selects **center, east, south** at
Moraine, not center/east/west. The prior west-column observation above
was for the separate one-site harness selection. Both reviewed archive
editions contain all 81 block checks emitted by their own dormant gate
compilers (9/9 entrances, each with three supports and two clear blocks
above each support). Reproduce the independent Anvil check:

    python world-zero/qa/audit_solo_entrance_geometry.py EXACT_ARCHIVE.zip NEW_REPORT.json

A missing chunk is not assumed to be air. This proves the installed terrain
matches those archived predicates, not that any real account was admitted.
