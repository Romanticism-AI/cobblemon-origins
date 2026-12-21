# Current canonical compatibility successor (OFF)

The exact current source `d1be49b9…` differs from the historical canonical
reference `c3980ea5…` in exactly one of its 18 nested datapacks: Room
Authority. Reusing the old 29-pack review would silently revert newer
party origin, actual character level and reconciliation protections.

`compose_current_regional_cook.py` requires both exact canonical archives
and the exact regional 29-pack review. It retains the latest Room
Authority byte-for-byte (`6cf40329…`), verifies all 36 prior physical pair
witnesses survive the execution-origin and exact character-level fixes,
and retains all 28 other reviewed regional packs. It refuses any stale
old Room dependency, changed source input or unrelated provider delta.
Ten current canonical pack payloads remain unchanged: eight are the
already reviewed optional V8 replacements, transparently enumerated in
the manifest. No current source or current install is modified.

Output SHA `def6adb9c6c41e7c9e140634b2f1d3ed16f85b102e5f2d9e5025f3d2812f8967`.
Actual official 1.21.1 parser: 5,528 functions, 316,631 lines, 24,340
references, zero rejected. Field Signs remains a syntax-only adapter.
Two exact tests verify current Room preservation, deterministic output
and refusal of changed inputs. No mount, server, authenticated gameplay,
visual approval or current release claim.
