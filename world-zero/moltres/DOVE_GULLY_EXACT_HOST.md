# Dove Gully: exact-host terrain join

The previous west-bank prototype was built against the standalone Ashford
corridor. This exporter checks the actual hosted private rehearsal Anvil
packets before adding the bank. It refuses both an unknown host and changed
job inputs. It emits a replacement region in a **separate offline ZIP**, not
a save. Nothing is installed or moved to the runtime. The other 41 regions
remain in the untouched source archive; no game, encounter, sign or spawn is
started.

The result adds 14,964 dry columns to Moltres in `r.-4.1.mca`: 63 new chunks
and 19 additions to pre-existing chunks. The latter preserve every old
voxel and canonical metadata; the 72 untouched original chunk packets and
the region timestamp table remain byte-identical. The exact local Anvil
decoder, then Mojang's 1.21.1 reader, check the result.

A 3×3 solid landing at `(-1626,114,820)` has two cardinal dry retreats to
the existing road, measured on the decoded blocks:

| Return | Road feet | Steps both ways |
| --- | --- | ---: |
| North | `(-1540,99,806)` | 104 |
| South | `(-1586,95,872)` | 94 |

Each route still works in both directions with the other route's entire
footprint blocked except their shared landing. This is an offline standability
and route independence witness, not an on-foot session or approval of a hunt.
The main road remains unchanged across 49 checked distances; all 45 inward
eye rays retain their original hit and distance.

In the exact host, all five center west-facing rays now reach solid ground
without passing through unbuilt columns. Only 38/45 sampled west-side rays do
so, 31 hitting the new bank. Seven other bearings continue to point into
unbuilt space, including two horizontal and two downward edge views. Do not
claim a fully authored vista or promote the landing to a hunt.

## Reproduce, offline

After rebuilding the standalone corridor and bank as described in
[Dove Gully: west-bank terrain candidate](DOVE_GULLY_WEST_BANK.md):

```sh
python3 world-zero/moltres/dove_gully_native_join.py \
  --host EXACT_D1B8125B_PRIVATE_REHEARSAL_ZIP \
  --bank "$T/bank/dove-gully-bank-job.json" \
  --route "$B/ashford-corridor-proof.json" \
  --destination "$T/native-dove-gully" \
  --server-jar PINNED_MOJANG_1_21_1_JAR --java java
python3 -m unittest discover -s world-zero/moltres -p 'test_dove_gully_*.py' -v
```

The output folder is new, and the source archive hash is unchanged. The
proof lists both exact coordinate paths and all unresolved bearings; it does
not constitute a graphical client, gameplay, or authenticated-session test.
