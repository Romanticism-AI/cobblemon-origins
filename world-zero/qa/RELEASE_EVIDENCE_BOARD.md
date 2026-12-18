# Scoped release evidence board

Run python3 world-zero/qa/release_evidence_board.py INPUTS.json NEW-BOARD.json.
The input manifest maps each stage below to a JSON object containing the
listed artifact keys. Values are local paths relative to INPUTS.json
(with no parent traversal). Actual raw bytes of every artifact and
receipt must match the source-controlled SHA-256 pins, independent of
filenames. The report omits local paths.

| Stage key | Required input keys | Witness |
|---|---|---|
| terrain-geometry | receipt, terrain | Seven Fields composition, no runtime |
| vanilla-traversal | receipt, source, terrain | Exact Split Spillway out-and-back |
| vanilla-combat | receipt, source, pack | Warrior/Hunter/Mage private Triad, not Pokémon |
| vanilla-profession | receipt, source, wet, pack | Private Shore Cook Practice |
| fabric-boot | receipt, source | Sealed Fabric/Cobblemon boot, zero players |

The same reviewed archive is hashed separately when it underlies
multiple claims. The Triad and Shore receipts do not encode every
overlay hash. The checked-in pairings for those rows come from their
existing exact exclusive harness pins and the reviewed receipts; they
are not inferred from a generic successful bot result.

Authenticated Fabric battle, real graphical client signoff and release
signoff remain explicitly unverified. There is no percentage or
cross-fixture release claim. No manifest can add a stage, grant
signoff, or alter the pins. Optional --require-stage can fail a build
request for an unknown or unverified *named scope*; it cannot make a
production approval or readiness decision. The output path must be
absent, and failure creates no board.

Run python3 -m unittest test_release_evidence_board from world-zero/qa
for the fail-closed unit tests. No tester or generator starts Minecraft.
