# Canonical starter seat mode (private / disabled)

Client, Minecraft world, and Python scheduler behavior do not change. The Fabric sidecar now separates `duo_lab` (the existing default private binding contract) from an explicit `canonical_starter` binding. The startup guard and opt-in requirement still apply.

The canonical seat is solo only and restricted to the Reedglass guardian pocket around feet block `[1499,69,673]`. The two exact reviewed terrain source documents must be present and hash-matched. The sidecar checks the actual assembled Guardian, Return and Combine floor and headroom blocks from already-loaded native chunks, plus the current canonical Arrival, Class and room-authority gates. It does not require the legacy Lab build marker or the installer score absent from precomposed worlds. No block reads generate or force-load a chunk. Trusted run, group, nonce, expiry, frozen role/size/realm and current death snapshot must agree. `ocs_stage=4` means the controls are ready, not that a guardian lost. The native callback, bound UUIDs, live physical presence and true faint + winning participation are still mandatory. Cinderline/Moraine and canonical duo are rejected, not silently downgraded.

The sidecar emits no gameplay reward or open-world spawn. A solo spooled observation cannot override an approved dungeon party minimum; a live scheduler consumer does not ship here.

Verified: Java 21 compilation against pinned real Fabric Loader; exact Reedglass source hashes checked and existing sparse installer compiled to its expected score; original private/default tests passed; canonical seat tests negate individual score fields and independently corrupt or unload each of the nine live block witnesses and reject fake additional seats/off-pocket bounds. Build SHA-256 `78dbb99e611e30fd2a1310c90fe8de173e6bca5e6a3416cb412470801c002012`. No launch, installation, EULA acceptance, native solo or native duo battle test.

## Read-only audit after a real private trial

Given the preserved **operator-owned** binding, 32-byte receipt key, and
spool from that same private trial, verify one existing receipt locally:

```sh
python3 world-zero/wildlife/native/verify_reedglass_receipt.py \
    --private-dir <private-guardian-config-directory> \
    --run <trusted-existing-run-id> --opened-at <trusted-opening-epoch>
```

The trusted opening timestamp comes from the private trial record, not the
receipt. The opening/expiry interval cannot exceed one hour. The verifier
checks the read-only 0700 directory/0600 file contract, safe direct children,
the sidecar's exact signed payload and one-seat Reedglass binding, and the
event time. It reports a digest only, not the IDs or key. It neither adds
evidence to a scheduler nor decides admission, victory, rewards, or progress.
The holder of the private key is trusted; by itself an authenticated file
does not replace independent evidence of who ran the trial. Keep the key and
spool private, never run this on a production save, and never present unit
fixtures as actual gameplay.

### Bind a real solo attempt without restarting the world

For an explicitly authorized disposable server only, start the sidecar with both
`-Dorigins.native.guardian.private=true` and
`-Dorigins.native.guardian.binding=canonical_late`. Prepare the exact two room
source files, mode-0600 32-byte receipt key and mode-0700 inbox as before.
`binding.properties` must **not** exist when the sidecar initializes. Without
these startup switches nothing is enabled. The original static modes are
unchanged.

After the authenticated tester earns stage 4, read the actual live solo
`ocs_nonce` and `ocs_group` and the fresh reviewed guardian's real Minecraft
entity UUID and underlying Pokémon UUID. Use an independent authenticated
player UUID. The authorized operator must deliberately provision that eligible
guarded encounter; the sidecar does not spawn or relabel entities, modify
scores, or let players install a binding. Before the battle, atomically rename
a mode-0600 temporary file from the same private directory to
`binding.properties`. It has the existing exact 18-field
`canonical_starter` schema from `verify_reedglass_receipt.py`, an independent
run ID, and an expiry within one hour. Record the real run-open time for the
offline verifier, separately from the signing key.

The sidecar queries only a real native wild encounter candidate. It latches
the first trusted matching file only after the bound seat and guardian
occupancy pass. The accepted binding is frozen until JVM restart; replacing
the file cannot switch encounters or extend expiry. Keep the file unchanged
for the offline verifier. A real winning battle with an eligible contributor
is still required. There is no payout, grade change, or egg.

### Record the authenticated observation, not a player clear

After a real battle has generated the signed spool file, an authorized
operator can explicitly record the strictly verified receipt (no live
connections, not part of server startup):

```sh
python world-zero/wildlife/native/record_reedglass_observation.py \
  --private-dir <run-config-dir> --run <exact-run-id> --opened-at <trusted-epoch>
```

The writer touches only `verified-private-observations.sqlite3` in the
private intake directory. One transaction records the verified run, battle
UUID and digest; identical retries keep the original record, conflicting
run/battle reuse is refused. The previous read-only verifier remains
available. This intentionally does **not** feed the legacy fixture inbox or
update a dungeon stage, scoreboard, payout, egg, faction bonus, or XP. A game
clear consumer still needs a separately authorized policy and integration
test with a real authenticated participant, not just a receipt verifier.

### Acknowledge the exact fresh observation for review

The authorized operator may select the exact run and verified digest
(explicitly, not the most recent receipt):

```sh
python world-zero/wildlife/native/ack_reedglass_observation.py \
  --private-dir <run-config-dir> --run <exact-run-id> \
  --opened-at <trusted-epoch> --receipt-sha256 <verified-native-receipt-digest>
```

This re-reads and verifies the original signed receipt and the private
binding. It accepts only a recorded observation from the same sealed binding
bytes, for up to five minutes from the native event and strictly before the
binding expiry. Successful repetitions do not refresh the deadline or create
a new row. Old ledger rows without an intake seal are not backfilled from
replays. The optional acknowledgment is private bookkeeping only: it emits
no game command, run clear, key, reward, XP, egg, or progression authority.

### Optional native solo completion flag

On a separate, expressly authorized dedicated online-mode rehearsal only,
`-Dorigins.native.guardian.completion=canonical_flag` permits one fixed player
tag, `origins.reedglass_solo_clear`. It requires strict `canonical_late` and
the private sidecar switch; default receipt-only behavior is unchanged. Only
the verified native battle callback can reach the writer. The current solo
seat, expiry, authenticated open non-memory server connection and Adventure
mode must be valid before spooling, after spooling, and when applying the tag.
An ordinary authenticated TCP connection to 127.0.0.1 is supported.

A new byte-exact receipt must be file- and directory-synced first. Pre-existing,
duplicate, conflicting or failed receipt writes never grant the flag. There
are no server commands or reward side effects. The tag is a fixed, idempotent
vanilla player property saved with normal player saves. A crash before player
save can leave a receipt without the tag; no startup replay, backfill or
re-mint is performed. The operator can retain the signed receipt separately
for diagnosis. This is a private solo completion marker, not public raid,
loot, XP, egg or faction progression.

### Earned private return debrief

In the existing opt-in `canonical_flag` rehearsal, a real, freshly receipted
solo clear queues an in-memory return debrief for that exact participant.
The debrief records `origins.reedglass_solo_debrief` and shows a short system
notice only when that authenticated Adventure player is standing inside the
exact reviewed return block **(1503, 69, 681)** in the Overworld. Loaded
support and headroom, alive state, Zapdos allegiance, no arrival protection
and current canonical Arrival/Class/room gates are rechecked. Merely reading
a journal, changing a tag or step score, loading a historical receipt, or
walking past that socket without such a victory does not queue a debrief.

The tag survives normal player saves and makes a second notice impossible.
An interrupted pending debrief is not reconstructed on restart. A later real
newly receipted solo victory in an authorized private rehearsal can queue it
again if the player has never completed it. This is a return recognition
only: Reedglass's catalog has no approved reward policy or egg, and the
proposed Fulgar unlock is not enabled.
