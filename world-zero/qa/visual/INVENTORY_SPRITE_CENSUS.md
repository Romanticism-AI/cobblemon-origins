# ORIGINS before-art inventory census

The local census covered 40 selected retained release/optional/editable
exports and source-only regenerations across historical integration and
World Zero. Use the audit with a named archive scope manifest and an exact
legacy catalogue export; examples and reports accompany the audit run.
No live client was attached to the census. In particular, code capable
of issuing an item under an OFF trial does not mean its pack is mounted.

| Distinct semantic inventory states | Count |
|---|---:|
| Archived 0.12 material/drop/consumable sprites | 283 |
| Archived equipment incl. independent state keys | 16 |
| Art for current/private items and action states | 26 |
| Current 3D-only, no standalone inventory sprite (Pebble Guard) | 1 |
| Additional wayfinding/quality/signage/sigil graphics, not inventory redraw scope | 23 |

The 348 sprite/graphic slots (excluding 3D-only) have 354 distinct
semantic-plus-pixel cases and 353 globally unique RGBA images. Pixels
shared across different logical items do not collapse their item IDs.
The 26 modern sprite slots include two optional flats linked through a
carrier override, four optional runtime companion PNGs not dispatched
as flat inventory sprites, and 20 other unbound/private variants.
None is a mounted-default-client claim.

The exact historical 865e pack scan sees 13 literal carrier+CMD ingress
pairs. Four lack matching standalone custom inventory art in the selected
before sources: Frostiron Ingot 423214, Stormfern Wrap 423241, Reedlock
Poultice 423242 and Blackglass Rivet 423243. This is a literal writer
subset, not proof of the full dynamic item registry. River Pith is a known
private wheat-based tagged item that deliberately has no CMD. Do not
invent one or reuse an unrelated identity simply to bind a sprite.

Standalone flat PNGs, flat-generated models and actual legacy carrier
predicates are separate observations. An atlas, worn trim, sign plate,
or texture used only by an element mesh is not counted as a flat sprite.
An optional 1.21.1 override that evaluates a geometry model shows geometry
in inventory as well as in hand; an unbound separate icon does not change
that behavior. The audit recognizes the tracked 1.21.1 generated-item
model shape and explicit numeric override predicates; it does not
simulate threshold precedence or arbitrary later Java item-model formats.
Physical item IDs and source labels remain unchanged.

Run audit_inventory_sprites.py ROOT PACKS.json LEGACY.json NEW_REPORT_DIR
optionally with --runtime-archive followed by the exact historical ZIP.
PACKS is a JSON list of id/path/scope records. Each path refers to a local
folder or ZIP relative to ROOT; double-colon separates nested ZIP members.
Each scope is archived, optional, draft, or runtime_companion.
LEGACY is a JSON object with items and gear, indexed by the historical
material code and equipment CMD respectively. It comes from the retained
legacy tools/trades.py CAT and GEAR tables, not current family IDs.
All before sheets use the source pixels on a dark board; the small panels
simulate nearest-neighbor 16px sampling. No original texture is rewritten.
