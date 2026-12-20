# Guardian cast admission, cooldown and restart fence (OFF)

This is a separate native-host boundary for the five existing Guardian
prototype skill decisions. It never changes a class, effect, Pokémon, item
or save, and requires a separate private SQLite file, not the game's database.
`open_guardian_cast_journal` still refuses. There is no production host or
native callback. The prior Class replacement does not load this Python module.

The reviewed host must link the exact retained world UUID and *saved* long
world game time to the current world object (not server process uptime/daylight
time), supply current authenticated actor/session, canonical new Guardian
enrollment and honest target/party/native consent observations, and own the
payment/effect acknowledgement boundary. The cap/clock math is checked before
admission; a world-clock regression is refused and request IDs are global and
never reusable in this ledger. Source records the canonical skill plan, exact
actor/session/target IDs, saved admissible tick and receipt state. The journal
does not synthesize any of those observations or discover clients.

- A reservation is returned only after the pending row has committed. A partial
  unique index ensures one pending per account, even across independent handles.
  No live pending row or active request can be reconstructed from display text
  or an old token. An unconfirmed pending cast blocks that account only.
- For a positive acknowledgement, the same process-local token, owner, session,
  exact live target/state and same saved-world tick must agree, the resulting
  plan must match, and an independent host receipt must explicitly confirm the
  applied effect. A verified no-effect receipt settles without setting a
  cooldown. An unknown, late, misleading or missing receipt changes nothing.
- The effect receipt commits both the skill-specific and shared 20-tick fences.
  No exact request may be retried after a committed application or a committed
  no-effect settlement. A normal restart restores cooldowns and retains pending
  records; it never upgrades a pending record into a supposed effect, issues
  that effect again, or releases its target from stale authority. Reopening
  cannot acknowledge a predecessor's token. An ambiguous pending row stays
  quarantined until a separate reviewed reconciliation mechanism can
  independently prove the native end. Waiting, disconnecting or clearing a
  profile is not reconciliation.
- Uses SQLite rollback journal `DELETE` and `synchronous=EXTRA` (file/journal
  synchronization, plus directory fsync on creation) on a trusted local
  filesystem. Exact create-on-absent is an explicit, separate operation; no
  automatic recreation of a missing database. Do not unlink/rename an active
  database or resume from an earlier copy. The deployment must not hand an
  orphaned/replaced file to a second actor authority. Directory security,
  retention and rollback handling remain operator responsibilities.
- No in-tick I/O/latency readiness is claimed: current implementation does
  blocking SQLite (including recovery verification). Before real runtime,
  design off-thread forced commits with current host revalidation and a native
  evidence ledger that can distinguish applied effect from positively proven
  no-effect after a crash. There is no unconditional timeout, automatic restart
  recovery for unresolved native effects, application damage proof, or compacted
  accepted-request history.

```sh
python3 -B world-zero/combat/test_guardian_cast_journal.py -v
```

The Python subprocess suite actually reserves in an independent child that
immediately calls `os._exit` (no SQLite close or shutdown hooks). The parent
reopens the same file and sees only an unreplayable pending record. Other tests
reopen committed per-skill cooldowns at exact saved-clock boundaries above
2³⁴, verify retained state after an actual statement abort and rollback, and
reject wrong world, spoofed token/target/session, missing index and missing
file. This observes abrupt process loss, not a physical power outage or
live native effect/receipt.
