# L3/L6 exact native return observation (private, closed)

No native victory authority is configured for these five rooms. The authenticated solo
Reedglass path is a different scope. This typed candidate has no
entrypoint, registration, activation, guardian assignment, or reward.
Iceglass has no independently approved native guardian seat. Fulgar and
Blackglass have proposed terrain positions, not approved native bosses.

| Signed exit | Original floor | Independent old geometry |
| --- | --- | --- |
| Moraine Intake (-1785,81,-1110) | Andesite | Original return contact (-1786,81,-1110), dry distance 1 |
| Cinderline Quarry (-1788,99,1269) | Tuff | Original road join (-1789,99,1269), dry distance 1 |
| Iceglass (-1445,122,-1919) | Cyan Terracotta | Old contact (-1446,122,-1919), dry distance 1 |
| Fulgar (2425,113,238) | Tuff Bricks | Runworks floor marker (2426,113,227), dry distance 12 |
| Blackglass (-1175,101,2071) | Tuff | Old road join (-1175,101,2072), dry distance 1 |

Moraine requires both original ordered sparse jobs (rooms and return);
Cinderline requires its distinct proof and full single job. Both remain
geometry-only. Moraine Runner Wheel and Cinderline Dead Kiln preserve
the two exact exit/approach columns each. The actual observed native
seat uses the controller's signed IDs 1/3 and its L3 threshold, not L6.

Exact room manifest, original sparse job/proof and offline native
regions agree. Iceglass and Fulgar optional visuals preserve both
cells; Blackglass Crane changes a different region from the exit.
Occupying the signed return headroom causes each geometry check to
refuse. The corroborating old markers are not gameplay controls.

A future authorized host must derive the lease from validated native
victory and the original live owner, listener, connection, world and
death snapshot. UUIDs from a stored receipt cannot reconstruct those
references. The observer checks the same exact current Adventure
player and existing held realm/site/role/ticket authorization but
never accepts scoreboard flags as a source of native evidence.

Each solo or duo role arms in the same or next saved world tick after
a verified victory, when its normal current-ticket exit stamp is
absent. A stale stamp never qualifies. Only a later existing stamp for
that same ticket and a grounded owner on the true loaded dry exit
produce a memory-only observation. Wrong owner, altered world or
network session, stale/reversed clock, expiry or interrupted authority
cannot qualify. Each role records at most once. Two roles cannot
share an actor, listener or connection. No new stamp, receipt, mode,
inventory write, egg, ownership or mailbox effect is introduced.

The exact archived geometry and optional art are reproducibly checked
by verify_l6_return_geometry.py. Its arguments are the late V1 archive,
Starter-Placement-Manifest.json, and optional --iceglass, --fulgar and
--blackglass, --moraine and --cinderline review ZIPs. Strict JDK21 compilation against the same
pinned Minecraft 1.21.1 intermediary types as the Ashen observer
passed. CapstoneReturn fixtures are separate. To test this module
with the pinned typed native dependencies in CP:

```sh
java -m jdk.compiler/com.sun.tools.javac.Main -proc:none -Werror \
  -Xlint:all,-classfile -source 21 -target 21 -cp "$CP" \
  -d /tmp/l6-classes L6NativeReturn.java L6ReturnEvidence.java L6ReturnEvidenceTest.java
java -cp "/tmp/l6-classes:$CP" origins.nativeproof.l6return.L6ReturnEvidenceTest /path/to/canonical-dungeons
```

Ten fixture modes passed (solo and duo for all five rooms), including
wrong realm/role, missing/old stamp, airborne/wrong stance, same-account
native identity change, duplicate session, revoked owner, expired and
reversed saved time, and retry. The actual compiled bytecode contains
the loaded-chunk, grounded and saved-clock checks; no registration or
mutation. Supplying canonical-dungeons also runs original file checks
for both L3 rooms, including missing, reordered and wrong sparse jobs.
No real battle, callback, authentication, install, reward or authorized
server launch occurred.

## Signed return handoff (offline fixture only)

The memory observer can now feed `L6ReturnReceipt.sign` and the exact
`ReturnInbox` ledger consumer. The former writes no file and registers
no events. A distinct return key and an explicitly provided original
role/ticket/group/deployment binding are required; the latter is
immutable and accepted only with an already applied, signed guardian
receipt and its matching scheduler proof. The signed packet preserves
the exact site, guardian, Pokémon, battle, role and dry support of the
observation. Each seat can settle once; retry verifies the exact bytes,
MAC, scheduler proof and personal return witness after reopening.
The return receipt and scheduler stage/entitlement write are one SQLite
transaction. No capture or inventory write is authorized.

Two clocks are intentionally distinct: `GuardianEvidence` serializes
UTC epoch seconds, while `L6ReturnEvidence` uses saved world ticks.
The receipt transmits both the observer's saved tick and the host's
epoch-second stamp. The fixture applies chronology in the scheduler's
epoch-second domain and verifies the separately bound saved-tick
window; it never equates a world tick to wall-clock time. Tests include
saved ticks above 2^33 with low independent fixture epoch values.
A future authorized host must supply the original native role binding
and its trusted clock stamps at victory and invoke the observer on
the real server thread. Neither host nor production keys are provided.

Run the pure-JDK serializer test using Java 21 and the corresponding
Python integration:

```sh
java -m jdk.compiler/com.sun.tools.javac.Main -Werror -Xlint:all -d /tmp/l6-return-receipt \
 L6ReturnEvidence.java L6ReturnReceipt.java L6ReturnReceiptTest.java
java -cp /tmp/l6-return-receipt origins.nativeproof.l6return.L6ReturnReceiptTest
PYTHONPATH=world-zero python -B world-zero/wildlife/native/l6_return/test_return_inbox.py
```

The Java test takes a real output of the memory observer and checks
wrong-seat/stale refusal. Python checks the same canonical MAC and
runs solo/duo fixtures for all five sites, independent returns across
restart, exactly one entitlement per owner, malformed/foreign/stale
packets, and rollback when the receipt insert fails. This is an
offline handoff implementation, not installed native gameplay.

### Reedglass canonical solo continuation

The sixth L3/L6 candidate reuses the exact already-reviewed Reedglass
native debrief source: polished tuff exit (1503,69,681), stone bricks
fingerprint (1509,69,672), and the existing Reedglass proof/job SHA
pins. This closed observer does not replace or register the existing
native debrief. Reedglass's approved canonical scope is **solo only**;
both Java victory capability construction and durable fixture binding
refuse widening it to a duo. The source reader verifies both exact
inputs, and the memory observer now has eleven valid site/role modes.
No installed native Reedglass result is inferred.
