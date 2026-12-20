# Recovering the sealed Twelve Fields geometry

The historical geometry-only archive is SHA-256
`83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856`:
42 regions, 5,109 chunks, 835,406 authored top columns and 5,786,765 dry
blocks. The 820,505-column broad landscape comparison is a different
archive. Do not substitute it, the stock terrain review, the HTML atlas,
or a region-level receipt for the historical archive.

## Exact offline dependency chain

Paths are relative to `world-zero/`. Short digests below identify pins
whose full values are in the named composers or the next stage's input
validation. Start at any later stage only if its complete archive
matches the corresponding pin.

| Output | SHA-256 prefix | Composer and additional exact inputs |
| --- | --- | --- |
| Reviewed terrain pair, geometry + rehearsal | `300d1bcd` / `73ece1fc` | `qa/build_reviewed_terrain_pair.py`: hosted `865e134a`, pinned historical authored terrain, catalog/core and official decoder; rebuilds Iceglass and Ashen Crown from source. |
| Reviewed terrain triple, geometry + rehearsal | `fcffb836` / `b6f6a17b` | `qa/build_reviewed_terrain_triple.py`: exact pair, Galespine region overlay and native receipt, and exact Iceglass/Ashen Crown native receipts. |
| Original reviewed-six geometry + rehearsal | `c3397bf0` / `55cde72f` | `qa/build_private_reviewed_six.py`: hosted `865e134a`, Stage33 `1a817bbf`, exact triple, Frostpine/Whiteout/Ashford overlays with native receipts, Whiteout signed approach, Ashford signed plan, and five fixed OFF packs. |
| Rimefold + Splitreed + Kilnward | `a9b9f8f0` | `qa/gameplay/compose_private_three_expansions.py`: both reviewed-six outputs and the three exact overlays. |
| Add Slatewake | `bd5205af` | `qa/gameplay/compose_private_slatewake_extension.py`: exact Slatewake overlay. |
| Add Gustbreak | `1eaebc3c` | `qa/gameplay/compose_gustbreak_geometry.py`: exact Gustbreak overlay. |
| Add Cistern Outwash | `fd095768` | `qa/gameplay/compose_outwash_geometry.py`: exact Cistern Outwash overlay. |
| Add Leegrass Common | `379b0f35` | `qa/compose_private_leegrass_terrain.py`: exact Leegrass Loom overlay, not the later Wind Gauge. |
| Add Kettlecut Reach | `2c0826cc` | `qa/compose_private_kettlecut_terrain.py`: exact Kettlecut overlay. |
| Add Slagveil Ravine | `dcc93f93` | `continental/compose_slagveil_geometry.py`: exact Slagveil overlay. |
| Add Rainwake Scarp | `2ec22758` | `qa/compose_private_rainwake_terrain.py`: exact Rainwake overlay. |
| Add Firedrain Saddle V2 + Winnow Hollow | `83bac63c` | `qa/compose_private_twelve_fields.py`: exact Ten Fields archive and overlays `3d986332` and `e6e02ae3`. |

With the exact final three inputs, the last operation is:

```sh
PYTHONPATH=world-zero:world-zero/qa:world-zero/continental \
python3 -B world-zero/qa/compose_private_twelve_fields.py \
  --terrain EXACT_TEN_FIELDS.zip --firedrain EXACT_FIREDRAIN_V2.zip \
  --winnow EXACT_WINNOW.zip --output NEW_TWELVE_FIELDS.zip
printf '%s  %s\n' 83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856 \
  NEW_TWELVE_FIELDS.zip | sha256sum -c -
```

## What remains unavailable

No exact Twelve Fields, Ten Fields, or reviewed-six archive was found in
the inspected workspace, Library metadata, or the ordinary CI artifact
inventories for the three associated source commits. Those CI terrain
jobs build stock inspection geometry, not the private composition. The
old console/zero-client record documents a test; it is not a source for
missing Anvil bytes.

The earliest unresolved historical input, after the separately
recoverable hosted `865e134a` rehearsal, is the exact reviewed Stage33
archive, SHA-256
`1a817bbf0ca946ff3914dda89e1f6fae1ac0cd2b80fbe380d4f8d67716065d6b`.
The reviewed-six composer checks that it differs from the hosted archive
only in `PROTOCOLO-PRIVADO.md`, whose required replacement digest is
`7409302e683488715088ea51a90d23fb8e8708ccca1a451e69aabe3fabfd95b0`.
That gives a precise recovery route from the original replacement
document or its archive, not permission to guess equivalent wording.
The pair/triple/reviewed-six stages additionally require original signed
plans or native-play receipts that were not found with the artifacts.

The repository contains geometry authoring and deterministic composing
code. The pinned continental mask and official offline decoder are
recoverable, and later source-authored overlays such as Firedrain and
Winnow can be regenerated against their exact parent. This is not a
verified byte replay until each output matches its recorded hash.
Historical native walk receipts are distinct inputs: the compilers
cannot regenerate their original observations or prove that a new walk
is the old receipt. No new runtime is needed to compose available inputs
and no server was launched in this recovery audit. Keep broad landscape
reconciliation blocked until the complete exact historical input passes.
