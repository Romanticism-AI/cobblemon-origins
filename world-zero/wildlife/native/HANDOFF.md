# Private guardian handoff

This branch adds the contract between the pinned native callback adapter and the scheduler. It neither starts Cobblemon battles nor unlocks guardian, egg, or boon progression. The SQLite inbox constructor rejects its normal production mode and stores only `fixture=1` rows in explicit verification mode.

* The adapter rechecks the immutable scheduler run ID, native entity UUID and Pokémon UUID, exact world, active/enrolled state, role and level eligibility, respawn protection, and liveness before canonicalizing a receipt. It has an offline constructor and no registered Fabric integration.
* The Java output is a canonical ASCII payload + hexadecimal HMAC-SHA256. Event ID is `cobblemon:<battle UUID>`. An authenticated transport is a prerequisite, not a replacement for validating the real server state. Never reuse the generated test key for deployment.
* The Python inbox atomically stages at most one handoff per run and one per battle UUID. It checks the stage-3 scheduler record and registered entity+Pokémon binding, time/expiration, and party minimum from the dungeon catalog. The initial binding atomically freezes the present roster. Ingest requires every winning participant to belong to that cohort and still be present; the retry of a binding does not replace the cohort. Legacy bindings without a saved roster cannot mint new receipts by reconstructing their participants from current state. A byte-identical retry of an already staged fixture remains an acknowledgment, not a new claim. Retries with byte-identical content return repeat; different evidence for the same run or native event returns conflict. No read is treated as progression.
* Future activation requires a trusted Fabric game-world and player-seat authority tied to actual instance IDs, verified duel and multi-player native callbacks, protected secret provisioning and handoff authorization, and a transactional scheduler consumer that ignores fixture data. Do not use Fabric console spawns as victory evidence.

Tests: JDK 21 with `-Xlint:all -Werror`, Java exact-match/cross-world/protection fixture, four Python tests, canonical Java→Python HMAC interop, exact Canon `0a8d002d8a6c71a8d690c111189a1b606c4ad2c2` scheduler fixture across SQLite reopen (stage remains 3; victory event null; empty reward outbox). No server start, actual Pokémon win, live enrollment, progression, or reward was tested or enabled.


The frozen-cohort regression operates only on SQLite in fixture mode. Even
with a valid fixture HMAC and enough current participants, a later-added
player is refused after a bind or reopen. The remaining original members
can stage one non-progressing fixture if they still meet the minimum.
This does not imply admission, a participating native player, a real Alpha
kill, or egg/faction/reward credit.
