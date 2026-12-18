# Private binding for exact workshop sprites

Build an optional client-only overlay for Minecraft Java 1.21.1. This
binds the four already-issued identities Frostiron Ingot (423214),
Stormfern Wrap (423241), Reedlock Poultice (423242), and Blackglass Rivet
(423243). It reads the literal canonical item grants from the exact
pinned workshop pack and the original 16px candidate art. It does not
issue items, edit files in a save, change the workshop or a model outside
these IDs, or enable a pack.

```sh
python3 world-zero/art/bind_issued_workshop_materials.py \
  --art EXACT_ART_ZIP --issuer EXACT_CANONICAL_WORKSHOP_ZIP \
  --lower FIRST_REVIEWED_LOWER_ZIP EXACT_SHA256 \
  --lower LAST_REVIEWED_LOWER_ZIP EXACT_SHA256 --output NEW_OVERLAY_ZIP
```

Use the original lower stack in this order below the overlay. Don't mix
with unreviewed carrier overrides. The reviewed Stillwing + Regional +
Cistern stack retained Stillwing Repair Kit (paper 423212), Cistern
Fitting (copper 423244), and all other signed ranges; 30 discrete boundary
probes passed, and two packs rebuilt identically (SHA
`90cc7ee306572837e7f8587c10bf2415f0805d35d35b51b8728263a2dbc7d4ff`).
If an item already owns a slot, or a base is not the known generated
model, the overlay fails without emitting a pack. None of the four
items has an existing 3D route in the reviewed stack. The custom flat
models apply to all contexts in 1.21.1. No actual client render attested.
