# Existing native F007/F017 movement issuance audit (OFF)

The stock requestTeleport API sends a native correction packet and creates
a pending position/confirmation ID. An immediate server coordinate read
alone cannot distinguish an issued correction, an overwritten older
pending correction or actual client acknowledgement. The exact pinned
ServerPlayNetworkHandler fields are requestedTeleportPos field_14119 and
requestedTeleportId field_14123. Its confirm method compares packet ID and
only clears the pending pose for the matching request. These are read-only
proofs; no synthetic acknowledgement packet, field mutation or movement
override is added.

F007 Rift Ring Blink's **concrete native writer only** and F017 Tide Slide
now reject any pending native teleport, read the same exact idle handler/
ID across accepted scope/collision proof/current frame, and require the
single actual stock request to produce the expected native requested
destination and stock next ID in addition to immediate real server
position. The abstract F007 independently supplied movement host remains
unchanged. Prior reviewed movement/cooldowns/equipment requirements
remain unchanged. Mismatch after request conservatively retires rather
than retries. Earlier F007/F017 outcomes denote confirmed server issuance
only; no client confirmation is claimed, unlike the F022 escape receipt
which additionally waits for the matching native confirmation state.

The exact pinned official Yarn 1.21.1+build.3 ServerPlayNetworkHandler and
Entity requestTeleport mappings and native bytecode were verified.
Neither actual client movement nor possession of an authenticated client
was observed; the adapter remains OFF/unregistered.
