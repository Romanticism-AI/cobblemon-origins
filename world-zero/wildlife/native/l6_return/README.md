# L6 exact native return observation (private, closed)

No L6 native victory authority is configured. The authenticated solo
Reedglass path is a different scope. This typed candidate has no
entrypoint, registration, activation, guardian assignment, or reward.
Iceglass has no independently approved native guardian seat. Fulgar and
Blackglass have proposed terrain positions, not approved native bosses.

| Signed exit | Original floor | Independent old geometry |
| --- | --- | --- |
| Iceglass (-1445,122,-1919) | Cyan Terracotta | Old contact (-1446,122,-1919), dry distance 1 |
| Fulgar (2425,113,238) | Tuff Bricks | Runworks floor marker (2426,113,227), dry distance 12 |
| Blackglass (-1175,101,2071) | Tuff | Old road join (-1175,101,2072), dry distance 1 |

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
--blackglass review ZIPs. Strict JDK21 compilation against the same
pinned Minecraft 1.21.1 intermediary types as the Ashen observer
passed. CapstoneReturn fixtures are separate. To test this module
with the pinned typed native dependencies in CP:

```sh
java -m jdk.compiler/com.sun.tools.javac.Main -proc:none -Werror \
  -Xlint:all,-classfile -source 21 -target 21 -cp "$CP" \
  -d /tmp/l6-classes L6NativeReturn.java L6ReturnEvidence.java L6ReturnEvidenceTest.java
java -cp "/tmp/l6-classes:$CP" origins.nativeproof.l6return.L6ReturnEvidenceTest
```

Six fixture modes passed (solo and duo for each L6 room), including
wrong realm/role, missing/old stamp, airborne/wrong stance, same-account
native identity change, duplicate session, revoked owner, expired and
reversed saved time, and retry. The actual compiled bytecode contains
the loaded-chunk, grounded and saved-clock checks; no registration or
mutation. Existing native Inbox and mailbox fixtures passed unchanged.
No real battle, callback, authentication, install, reward or authorized
server launch occurred.
