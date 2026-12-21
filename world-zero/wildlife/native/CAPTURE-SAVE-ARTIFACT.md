# Native stopped capture save artifact validation (OFF)

The exact released Cobblemon 1.8.4 capture publisher first discards the
captured entity (BCI 28) and projectile (32), completes the capture future
(43), invokes PlayerPartyStore.add(original Pokémon) (141, ignoring the
boolean), then emits the captured event (263). The lambda itself does not
clear the projectile's capturingPokemon field. Its getter is a retained
reference read, not a live-alive or registered-entity guarantee. The
native observer must reject if that reference is unavailable or differs,
not require that a removed entity is still alive.

The default native NBT storage path is the world's
pokemon/playerpartystore or pokemon/pcstore class directory, nested by
the first two profile UUID characters, then its .dat primary. The
released factory snapshots its dirty set and clears it before asynchronously
queuing writes. Shutdown calls saveAll, shuts down its executor, and waits
30 seconds but discards the boolean return. The flat-file adapter writes
a .temp, copies the prior primary to .old, copies the temporary to
primary and deletes temporary. This is not an atomic durability receipt.
A backup load/fallback is not success. Vanilla itself saves players/worlds
and closes worlds on stop; level data uses a temporary file and a
replacement helper, and exceptions are logged. Neither the log nor the
native callback alone establishes a particular captured specimen on disk.

The capture_save_artifact.inspect function is a separate read-only function
for an already independently reviewed stopped owner-only export. It accepts a
trusted exact Scope and canonical manifest bytes whose independently
pinned SHA-256 must match. The manifest uses schema
origins.capture.stopped-export.v1 with exact scope UUIDs and the three
primary file digests. It does not read a live server, run a save, invoke a
native loader or fall back to .old. The root must be 0700, canonical and
owner-only; all exact paths use no-follow directory/file reads, regular
single-link files and stable identities. Leftover Cobblemon .temp or
Vanilla level<digits>.dat refuses the candidate. All three exact file
hashes and bytes are checked twice, against the independently pinned
manifest. Nothing is modified.

The bounded strict single-member gzip/NBT parser rejects duplicate keys,
trailing bytes, malformed lengths/types, and unexpected slot/box shapes.
The ordinary six Party slots, exact PC box indices with 30 slots each,
and backup store are checked for unique specimen UUIDs. Only the target
UUID is accepted in exactly one primary ordinary slot, never backup.
The known early roots F001–F013 are accepted under the approved exact
species only; require FormId=normal, alpha level 1–10, a native caught-
ball identifier, original trainer type PLAYER and the exact captured
account UUID (normal native player add sets these). The exact native
uncatchable and battleClone property encodings are refused. No raw
profile/specimen IDs, Pokémon details, file paths or content are returned.

The redacted result binds the externally pinned scope, manifest and actual
file digests to a location and witness SHA-256. It is only persisted
primary-artifact evidence. It cannot establish that a process exited
cleanly, that a particular retained world is independently authorized,
that a normal authenticated restart happened, or that rewards/capture
were granted. The V2 paid capture journal must still use independently
established SaveAuthority and the later genuine native owned cache
witness; no schema/callback/production approval is changed here.

Tests cover primary Party/PC, duplicate across Party/PC/backup, stale old
backup, malformed fields, wrong root/form/trainer, flagged bodies, invalid
gzip, temporary files, aliases to other files, exact manifest and changed
digests. A standalone fixture uses the exact released Mojang NBT writer
to emit synthetic binary files in a new private scratch directory and
passes the same validator. It is not a simulated or actual native
Cobblemon capture. The separate bytecode audit pins the release(s) and
source ordering. No actual account, world, native save or restart was
read or created during testing.
