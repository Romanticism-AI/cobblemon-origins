# Workshop lethal-tick proof

Disposable loopback Vanilla 1.21.1, one ordinary unprivileged offline test
client at a synthetic flat Stormlee court. Setup used console placement,
fixture Fiber, and a synchronous QA function to enqueue the exact slot-21
craft, optionally deal lethal native damage, and immediately call the real
emitted workshop tick. KeepInventory is deliberately enabled to distinguish
retained ingredients from ordinary death drops. This is not an earned economy,
official player account, authentic map route, or live gameplay integration.

| Case | HP / DeathTime before dispatch | Q1 Fiber after | Q1 Wraps after | Artisan after | Request |
|---|---|---:|---:|---:|---|
| Alive | 20 / 0 | 0 | 1 | 1 | 0 |
| Same lethal tick | 0 / 0 | 2 | 1 | 1 | reset / absent |

Server exited code 0 and saved all dimensions; temporary world removed. A
setup-position correction and recipe-book decoding warning are not movement or
recipe-book acceptance claims. No scope beyond Stormlee was played. Compiler
unit tests check the dispatch separately in all three realms; the official
offline parser accepted all 51 emitted functions (874 lines). Successful
private native log SHA-256:
1e61a7e09f38e3afa35dbf0c981fa449e1a0a77f3ef86bb9a46b7385dffbaa2a.

From this directory at the historical source revision `0771ee2`, reproduce
the exact dry input (later workshop changes must not change this receipt):

    env -u ORIGINS_EVIDENCE_ROOT python3 -B build_workshop_lethal_fixture.py "$FRESH_ZIP"

Only with separately authorized disposable-runtime consent and pinned official
Java 1.21.1 bundle plus repository-locked QA client dependencies:

    WORKSHOP_FUNCTION_FIXTURE="$FRESH_ZIP" node workshop_lethal_native.mjs "$PINNED_JAR" --accept-eula-for-this-synthetic-loopback-fixture

No game launch is part of normal CI.
