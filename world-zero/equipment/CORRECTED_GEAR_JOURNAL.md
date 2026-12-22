# Corrected Woodland gear lane (review only)

The local SQLite journal is a new authority for the corrected Woodland43 scope.
It neither imports nor upgrades Stage33 titles, attachment names, permits, or
historical fingerprints. An ordinary correction-stage title has its independent
top-level marker; all signed visual stack content stays bound in its digest.

Workflow:
1. Reserve a strict native operation intent while the independent common owner
   fence has the exact plan in RESERVED state. Validate the local title and
   binding; a craft serial is globally reserved across owners.
2. Claim and begin through the common owner fence, then the native writer must
   use the frozen player's actual native inventory and durable marker.
3. Accept only the exact independently authenticated native receipt and forced
   primary-file readback while the common owner lane is STARTED or quarantined.
   Atomically settle the local receipt, title and binding. The common settlement
   is a separate operation and releases the shared owner revision.
4. Read APIs settled_receipt, settled_title, settled_binding expose only local
   rows backed by a matching independently SETTLED common receipt. A pending,
   quarantined, historically typed or unverified title is not combat authority.
5. Only common verified unstarted expiry can expire a reserved local operation.
   Never release a started operation on time alone.

Corrected visual craft additionally requires the independently reviewed loaded
visual profile and exact registry/resource/title authority; the 44 core data
pack roster does not imply an optional art/trim archive is mounted.

The checked-in canonical plan and receipt fixtures were emitted by the native
Java codec. Detached tests establish wire agreement, global serial exclusion,
local/common settlement ordering and restart; no authenticated client, real
player inventory grant, server mount or resulting gameplay is claimed.
