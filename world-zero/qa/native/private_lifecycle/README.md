# Native private lifecycle observations (unregistered)

No Fabric initializer, callback registration, mixin, gameplay, auth change,
network sender, file logger, or public host is included. The disabled factory
returns inert callbacks, which are not evidence. The enabled factory returns
typed Fabric PLAY JOIN/DISCONNECT callbacks for a future authorized collector.
The adapter neither installs itself nor creates/verifies journal records.

The guard expects reviewed 865e hosted archive bytes and an independent trusted
preflight of the actual launched save, loaded ordered packs and pinned launcher
with no authentication-altering mods or proxy. Supplying those archive bytes
does not prove the installed live build. Runtime checks versions of Minecraft
1.21.1, Fabric Loader 0.20.1, Fabric API 0.116.19+1.21.1, Cobblemon 1.8.4.
The preflight must still establish exact binary, active world, packset and
source revision custody for any eventual signed OPEN record.

At start and on each event the native server must be dedicated and online, with
no single-player-owner fallback, effective secure handling from method_43500
(which checks trusted key availability, not just properties), loopback bind,
active enforced whitelist, RCON/query/command blocks/IP logging off. JOIN
requires the exact real play handler for that player, open encrypted non-memory
TCP with loopback peer, native whitelist admission, no native operator, and
explicit membership in the private bounded test roster. With active whitelist
and nonoperator checked, whitelist admission cannot rely on operator exemption.
Pinned native login calls Mojang hasJoinedServer; unverified name or service
failure is only admitted by the single-player-owner fallback, which this
profile rejects. This observes that known native path, not a separately
replayed Mojang ticket or proof of a per-player signed chat message.

Only the same admitted TCP channel can produce LEAVE; it need not remain open.
Actor pseudonym: first 16 bytes of HMAC-SHA256 over a versioned domain, run UUID
and real UUID with a random 32-byte pseudonym key separate from journal signing.
The session pseudonym is a fresh random 16-byte value on every join. Only
lowercase hex pseudonyms and allowed source flags leave the adapter. Native
Minecraft logs may independently print account names or UUIDs even with IP
logging disabled; keep those logs private and never use them as player proof.

No callbacks are registered and no client is accepted here. The legacy
lifecycle adapter is still pinned to its historical archive. Separately,
the [bounded arrival writer](../../PRIVATE_ARRIVAL_PILOT.md) now consumes a trusted lifecycle sink and typed
packet, transfer and readback observations for one Articuno selection. It
checks externally reviewed launch/preflight custody, one seat on one
thread and the canonical dispatch, and seals only after departure. The
Java-to-Python proof uses synthetic observations and has no launch,
client login, death, respawn, combat, or reward authority.

Still missing: actual runtime authority on the current build, independent
live preflight custody, and the genuine instrumentation that supplies
the exact packet / canonical transfer / next-tick stream. This library
does not mint those observations. The 19-case alpha journal is not
closed by the eight-record pilot, even after a real arrival.

The standalone check_abi.py accepts --server SERVER_INTERMEDIARY,
--fabric FABRIC_API, --libraries JAR_SEARCH_ROOT, --jdk JAVA21_BIN and
--archive HOSTED_INNER_ZIP. It only checks pinned bytecode, compiles and runs a
pure test; it neither registers callbacks nor starts Minecraft.

## Separate current exact build

The earlier historical 865e factory and its archive check still reject
all other inputs. A new explicit `currentCandidateOnly` factory binds the
current fresh rehearsal cbe3e092… to 42 exact native regions (7d97418d…),
the independently rebuilt 18-pack runtime d1be49b9… and the canonical
packset ca997ac5…. It also requires an independent host to attest the
same live saved-world, server/run and current tick, loaded pack contents,
pinned native stack and private scope. That decision is rechecked for
each callback and admission lookup; loss of custody invalidates the
lifecycle. Its factory never registers events and only returns typed
callbacks. The old historical writer is not silently repinned.
The exact official auth bytecode and new closed factory compile passed
offline. No authentic current host or login has been observed.
