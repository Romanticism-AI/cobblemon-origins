# Private Pidgey starter Bond provider (OFF)

F004 is the explicitly approved root Pidgey for Hunter. Swinub F028 is only
agent-reviewed and is deliberately unsupported. This is the ownership and
session-binding part of that path, **not Quick Attack or a combat build**.
The canonical class profile does not expose a verified elemental affinity
yet; no Normal/Flying affinity is granted or claimed here.

The separate Fabric callback only activates with
**origins.native.bond.private=true**, pinned Cobblemon 1.8.4, and an online-mode
dedicated server. The pack starts off; also arm its private operator gate
after canonical Arrival/Class, and enroll the single trial player with the
private tester tag **owbo.tester**. At their verified sanctuary court,
an Adventure Hunter of level 2–10 can request **/trigger owbo_offer set 1**.
Use **/trigger owbo_offer set 2** at the court to inspect trial status.
No default pack installs this module.

The provider checks the real connected player, genuine player party store,
and **lead party slot**. It requires both the store owner and the Pokémon's
current owner to match the requesting player, and the exact root identifier
**cobblemon:pidgey**. Binding stores the exact Pokémon UUID in memory; the
provider rechecks it each active tick. Changing lead, changing ownership,
disconnecting, losing the class condition, or disarming removes the provider
binding; it must be requested again. No world Pokémon selection, spawn,
wild kill, mutation, item, XP, damage, telemetry upload or invented owner.
The visible readiness tag is diagnostic only and is not a trusted persisted
proof or an action authorization. Do not consume it as victory or combat
evidence; any future action must be dispatched synchronously by a fresh
provider check and implement the approved affinity requirement.

Build two separate fresh artifacts:

    python world-zero/wildlife/bond/build_party_bond.py \
      --catalog "$E/catalog.json" --loader /path/to/pinned-loader.jar \
      --javac /path/to/javac --jar /tmp/PartyBond.jar --pack /tmp/PartyBond-OFF.zip

Tests cover pinned catalogue, provider auth descriptors in actual jars, and
deterministic wrong owner/slot/identity/root and no-credit cases. There was
no actual player, ownership session, server launch, approval migration, or
move behavior tested.

## Private affinity reference, not enabled

The separate affinity deck models the agreed one perfect base family per
player across F001–F090. A server-held deployment seed and verified character
UUID yield stable results across reload, realm or catalog formatting. A balance
floor is an explicit policy input, not a new approved default. No file here
contains a live seed or reveals the full deck to the client. This pure helper
does not trust, discover or mutate Minecraft ownership; a future native caller
must verify it before using the family-specific cap. The current Pidgey provider
and private Quick Attack lane do not read this model as live affinity.

## Connection continuity and practice effect

Each active lease is tied to both the exact native player object and open
play channel. Reconnection on the same Minecraft account never inherits the
old lease, even if it happens between consecutive server observations.
A deliberate new bond request can establish a fresh lease but cannot cast
in that same tick. Wrong exact lead UUID/owner, precondition loss, disarm,
or disconnect invalidates the lease before an attempted effect.
The Java offline state-contract test calls the very transition used by the
provider's server tick. It does not assert a network connection was made.
