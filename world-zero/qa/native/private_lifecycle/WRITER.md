# Private journal writer: OPEN, JOIN, LEAVE only

The Java writer implements the typed PrivateLifecycle.Sink. Nothing creates
one automatically, registers callbacks, observes accounts, signs gameplay
records, or creates a checkpoint/seal. The authorized future host must supply
matching independent runtime OPEN witnesses and locally provision private RUN
trust values plus a fresh 32-byte journal HMAC key, separate from the actor
pseudonym key. Construction rejects missing/mismatched scope and false observed
security witnesses. It does not itself establish verified runtime provenance,
authenticate players, or create a trust file. A MAC only authenticates a
trusted recorder; callers must not pass synthetic data in authenticated mode.
The interop harness only produces synthetic fixture records with a test key.

A caller-owned local POSIX 0700 directory is required. The writer atomically
creates a previously absent regular file with CREATE_NEW/NOFOLLOW and 0600;
it cannot resume or replace one. Each bounded line is canonical for this
closed schema: ASCII-only fixed strings or validated hex, sorted keys at each
level, no spaces, verified integer range, lowercase literal booleans. HMAC
covers the exact Python raw(event) bytes. SHA-256 of the entire canonical
envelope becomes prev. Python checks the output byte-for-byte and with the
existing parser, which deliberately gives no completion credit to this prefix.

After any inconsistent lifecycle event, sink error, ambiguous short append or
sync failure the writer closes, erases its private key copy and refuses all
further calls. It never truncates, repairs or rewrites its file. A synthetic
test physically writes a partial second line and then fails; the verifier
rejects it and retry never adds bytes. If a complete line is present despite
a failure, the file is still an unsealed fragment and must be quarantined;
a valid prefix is not a successful run. Do not share private journals or raw
native logs. Payloads from this writer contain no names, raw UUIDs, addresses,
credentials or debugging fields; before releasing any future report, expose
only the verifier's coverage result.

The writer synchronously flushes to the channel, so it is not suitable for an
unbounded direct main-server-tick callback in a real deployment. A future
private host needs an ordered bounded collector queue and explicit handling of
backpressure and any interrupted writes before attempting the full live run.

Run check_writer_interop.py --jdk JAVA21_BIN for Java/Python canonicalization,
chain and negative controls including changed bytes, wrong key and partial
write. No test starts Minecraft, uses login accounts, or verifies a stage.
