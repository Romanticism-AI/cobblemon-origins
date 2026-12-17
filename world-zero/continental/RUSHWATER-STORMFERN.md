# Optional Rushwater Stormfern placement

The existing approved profile uses fern, **Stormkeeper Shears** (`423230`) and **Stormfern Fiber** (`423231`). Canonical Rushwater originally has no actual fern. This optional pack would place only three fern hosts and the three small dirt seats they need: all six cells were verified as previously unoccupied. Each seat is immediately above an existing full tuff/clay block. The adjacent old walking stand is left intact.

| Host | Existing player stand |
|---|---|
| `(923,70,567)` | `(923,70,568)` |
| `(929,71,580)` | `(928,71,580)` |
| `(943,71,570)` | `(944,71,570)` |

No registry binding, NPC, tool issuance, harvest triggers, economy changes, or content activation is included. The data pack has no load/tick tags. The manual placement function requires the canonical world-build-ready score, Overworld, no players, loaded target/stand chunks and every exact support/headroom check. It completes global preflight before any write, uses `setblock … keep`, and permits safe repeated use or retry after a partial dirt placement. It does not force-load chunks.

```sh
python3 world-zero/continental/rushwater_stormfern.py --mask build/continent/Continental-Masks.json.gz \
  --rushwater-job build/continent/Rushwater-Flats-Sparse-Job.json --out build/continent
python3 world-zero/continental/test_rushwater_stormfern.py build/continent/Continental-Masks.json.gz \
  build/continent/Rushwater-Flats-Sparse-Job.json
```

Outputs are `Rushwater-Stormfern-Placement.zip` and `Rushwater-Stormfern-Placement-Proof.json`. Tests are offline, and do not assert that any placement occurred.
