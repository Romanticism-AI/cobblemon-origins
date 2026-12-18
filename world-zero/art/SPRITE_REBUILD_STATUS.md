# Inventory sprite rebuild scope

The exact census separated **26 current/private item states**,
**299 archived item states**, **23 wayfinding/unclassified states**, and
one archived equipment item with a 3D model but no flat sprite. These
are review scopes, not live-client counts. Standalone textures, held
models, per-face textures, and flat item sprites must not be counted
as interchangeable. No complete shipped client pack is attested.

| Artwork checked offline | New candidate item states | Runtime treatment |
|---|---:|---|
| Frostpine Timber, Stormfern Fiber, Blackglass Copper | 3 | Exact optional flat material overlay |
| Stonefist, Pebble Guard, four Windfeather poses | 6 | Candidate art only; Pebble had no older flat sprite |
| Lullaby Microphone, Harmony Ribbon, Wraithsilk Mantle, Nightglass Visor | 4 | Candidate art only |
| Stillwing Axe, Stormkeeper Shears, Ashford Pick | 3 | Flat editable review art; keep held 3D models |
| Frostiron Ingot, Stormfern Wrap, Reedlock Poultice, Blackglass Rivet | 4 | Previously missing custom sprite; no new aliases or mount |

The 20 visual candidate states are not 20 independently shipped items,
and do not subtract neatly from the old census: four were missing and
one was 3D-only. Keep later audits by exact item, edition, and state.

A native 16 px silhouette must identify the object on a dark or light
inventory; text, tiny accents and warm/cool shading may only reinforce
the shape. Require transparent edges, clear negative space and an actual
previous comparator when present. Use authentic previous sprites, not
model atlases, synthetic thumbnails, or a current 3D render. A quality
review may reject an otherwise structurally valid sprite. Work on
currently referenced art and the confirmed issuance gaps first; every
archived item remains tracked for its own review/redraw decision. Do not
report removed, unexamined, role-unknown or inactive states as completed.

Resource-player context matters: on the pinned Java 1.21.1 legacy
predicate format, borrowing an existing 3D item's exact model alias to
show a flat sprite also makes that item flat in the held display.
The workshop proof only establishes name and CMD ownership, not a
published change. Existing models and defaults remain intact unless
a separately reviewed integration proves all intended contexts.

The consolidated current review now includes four additional carry
signatures, four workshop material/food revisions, and three workshop
gear icons; together there are 31 exact candidate states. The
`assemble_inventory_sprite_review.py` utility pins each approved review
archive, validates its transparent PNGs, and groups original source
pixels and before/after plates without copying any models, runtime
registries, resource overrides or pack metadata. This is a review ZIP,
not an installable pack. The 299 archived states remain an independent
review scope.
