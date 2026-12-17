# Frostpine Hollow: private native reel boundary (OFF)

This isolated candidate is not a mod: no entrypoint, Fabric metadata,
listener registration, release artifact, fishing loot table, skill or
growth is present. `FabricFrostpineReel.candidateOnly(false, ...)`
unconditionally passes through. Even explicit construction still
requires a trusted private host on every click. The host must attest
the current exact reviewed Frostpine world/build, its active test
authorization, the authenticated invited Articuno player and their
reviewed bank stance. No such host is shipped here. The five-cell
hydrology is a map proposal and is not enabled by this patch.

The pinned Fabric 0.116.19 interaction mixin calls `UseItemCallback` at the
**head** of the server item-use path and cancels for a non-PASS result.
The exact 1.21.1 rod uses the player owner's current native hook to decide
whether to cast or retrieve. This callback requires an actual fishing rod
in the used hand, that exact living player's current hook, same Overworld
object, a living Adventure participant on an open non-local online-mode
dedicated-server play connection, and a genuine touching-water float
with no hooked entity. It requires all five columns to be loaded and
contain genuine still-water source blocks at the reviewed layer; it never
loads or generates terrain:

- Y 104, (X,Z) (-1288,-442), (-1287,-442), (-1288,-441),
  (-1287,-441), (-1286,-441).

After full proof, it discards just that native bobber and returns FAIL so
Minecraft never reaches vanilla retrieve for that click. The stock discard
path clears its owner's hook without invoking retrieve. A duplicate already
accepted float is cancelled without a second discard. Nothing interacts
with another angler's bobber, dry/unknown/foreign water, casts, or a
bobber attached to a living entity or item. Missing authority or unverified
scope returns PASS and does not alter stock fishing. No fish, other loot,
Meltwater Reed Pith, Pokémon, XP, or rewards are issued. This does not
change the separate historical Meltwater Bank cast probe.

## Real Vanilla baseline, not interception

On the exact five-source disposable fixture, two unprivileged clients used
plain fixture-given rods (not a verified player acquisition). The first
float fell from Y106.62 into source cell (-1287,104,-441), promptly stabilized
at about Y104.8584 and was not grounded. Spawn-packet owner entity numbers
matched both live player entities and the diagnostic server command
`execute on origin` confirmed both. The unrelated angler's reel left the
first float alive. The actual owner reeled after 22 ticks and the exact
float was absent within 3 ticks, before any bite, items or XP. This was
ordinary Vanilla behavior; it does not show that the scoped Fabric
callback can suppress a bite or award anything.

## Reproduce offline

```sh
python world-zero/fishing/native/check_reel_abi.py \
  --fabric /path/to/verified/fabric-api-0.116.19+1.21.1.jar \
  --server /path/to/pinned/local/server-intermediary.jar \
  --libraries /path/to/preinstalled/trusted/server/libraries \
  --jdk /path/to/jdk-21/bin
```

The tool verifies exact cached artifacts, inspects the actual Fabric injection,
rod retrieve and hook-removal bytecode, and compiles the typed callback and
pure gate cases. All compiled files are temporary; it starts no Minecraft
server or client and registers no callback. The intermediary cache itself
is a local build product, not a game-JAR download or deliverable.

A future signed-in private test must use the reviewed wet build and one
authorized Articuno observer; verify initial cast PASS, a genuine own
reel in a still source, correct hook removal without loot/XP, and a
second angler and an adjacent ordinary pool staying on stock behavior.
The exact bobber-height edge is intentionally conservative and not yet
known to be reachable from the bank in an actual client.

Reference: [Fabric UseItemCallback API](https://maven.fabricmc.net/docs/fabric-api-0.116.17%2B1.21.1/net/fabricmc/fabric/api/event/player/UseItemCallback.html)
and [1.21.1 mapped FishingBobberEntity](https://maven.fabricmc.net/docs/yarn-1.21.1%2Bbuild.1/net/minecraft/entity/projectile/FishingBobberEntity.html).
The exact version evidence is from the pinned installed bytes, not a claim
inferred from adjacent API documentation.

## Native bite is separate from a manual reel

Pinned 1.21.1 has no public bite-window getter. Vanilla retrieve checks
the private `hookCountdown` (`field_7173`) is **positive** before the
fish-loot branch. This is distinct from a hooked entity, water contact,
float motion, particles and a person's reel click. Vanilla sets this
counter to 20–40 ticks together with tracked `CAUGHT_FISH`
(`field_23234`), decrements it, and clears the tracker on expiration.
The ordinary `caughtFish` member (`field_23232`) mirrors that actual
tracker through the normal tracked-data handler.

The separately declared tiny getter-only Mixin accessor is **not
registered**. The read-only API `FrostpineNativeBite.readCurrent` verifies
the exact owner's current live unhooked native float on the same world
server thread, and classifies:

- `READY_TO_REEL`: 1–40 ticks remain **and** the native tracker mirror is true.
- `WAITING`: zero ticks and the mirror is false.
- `UNKNOWN`: missing accessor, stale/foreign/removed bobber, no water,
  invalid count, or conflicting native fields.

The private callback only inspects it after the existing pool/seat checks.
The actual discard/cancel selection remains separate from this observation:
a plain valid manual reel can suppress ordinary Vanilla retrieval in that
private trial without evidence of a bite. Replaying or failing scope yields
no bite witness through the callback gate. A live native bite fact would
still not be a custom catch, role/stock entitlement, item award or evidence
of a completed reel. No setter, reflection-based bite access, listener,
Mixin config, mod artifact, fish/loot change or catch path is shipped.

The offline checker inspects exact branch, activation/expiry and mirror
bytecode and compiles the getter-only accessor using the pinned cache. Its
pure tests separate manual/unknown/conflicting states, true native-window
shape, revoked scope and duplicate requests. No accessor was loaded
into a game; a real client bite remains a separate test.
