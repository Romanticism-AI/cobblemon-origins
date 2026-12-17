# Galespine Pasture

A late Zapdos side field on the Fulgar–Thunderhead ascent. The high basalt spine crosses a broad, irregular shoulder; the lower dry lee wash provides a separate, sheltered way into the field. Tilted volcanic ribs frame the exposed side without enclosing a square combat arena.

- **South contact:** existing `(2209,138,-586)` → new `(2210,138,-586)`.
- **North contact:** existing `(2252,143,-672)` → new `(2253,143,-672)`.
- **Physical breadth:** 166 X coordinates and 192 dry walking steps from `(2228,143,-581)` to `(2393,149,-608)` using the new terrain only.
- 18,953 reachable new columns and 392 offline habitat-point candidates. None spawn mobs or grant rewards. The northern road exit stays reachable if the south ingress is closed.
- 113,967 stable dry blocks in 95 private-test chunks. Existing routes and interiors remain read-only; Rushwater Washlands is geographically separate.

```sh
python3 world-zero/continental/galespine_pasture.py --mask build/continent/Continental-Masks.json.gz --out build/continent --prior-root path/to/canonical-job-artifacts
python3 world-zero/continental/test_galespine_pasture.py build/continent/Continental-Masks.json.gz path/to/canonical-job-artifacts
```

Passing `--prior-root` verifies zero column collisions against all existing realm and neutral sparse job artifacts in that directory. It must contain at least one staged job. The export is geometry only; do not install anything by implication.
