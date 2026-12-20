# Ashen Crown Rekindling Apse (review only)

The continental L10 Egg Observatory was a broad dark caldera with a low,
detached pale dais. The Rekindling Apse gives the empty dais context: a
layered corbel tied to the old volcanic roof, a broken fired-clay and
copper frieze, and a pale light nested into the stone. The corbel is shorter
toward the nearest walk. This is dormant ritual masonry, not active fire,
an egg display entity, a new click control, or a guardian assignment.

Only the exact late V1 continental interior is touched by the proposal.
The older local capstone's open twin ledges and fallback never changed.
The proposed geometry adds 123 dry blocks and replaces no old voxel.
The original 5,254 reachable positions **and every original movement edge**
are unchanged. Both paths and their independent returns are still dry:
405 signed step samples, 1,801 protected cells and the same main-blocked
retreat distances (77, 104, 137 steps from the three chambers, measured
to the existing dry mouth and excluding the historic outside approach).
The original calcite dais is the first visible block from all three actual
standing eyes. Both cooperative hold/read physical bearing first hits
are preserved, including the Roof Rib above Feather Vault. The original
grounding blocks and headroom at all three traverse seats are unchanged.

Mojang 1.21.1 offline Anvil readback: 49 chunks, 93 sections, 47,690 dry
blocks. The archive rebuild is byte-identical and all five exact-geometry
tests passed, including four geometry refusal cases.

The archive is geometry-only and **must remain unmounted**. There is no
server or client run, Cobblemon guardian, entitlement, reward, route trigger
or installation. The standing-eye comparisons use exact old and new blocks
and stock textures, identical synthetic fill and a studio proxy located
at the real lamp. They do not establish actual in-game light or art approval.

From `world-zero/` using existing pinned files:
```sh
b=/path/to/exact-review-inputs
j="$b/terrain/dungeons/ashencrown"
p="$b/ORIGINS-Late-Three-Realm-Review-DO-NOT-INSTALL.zip"
python3 -B continental/ashen_crown_rekindling_apse.py "$p" \
  "$j/Ashen-Crown-L10-Sparse-Job.json" "$j/Ashen-Crown-L10-Proof.json" \
  "$b/terrain/continent/Continental-Masks.json.gz" /tmp/apse.zip --codec /tmp/apse-codec.zip
ASHEN_APSE_NATIVE_TEST="$b" python3 -B -m unittest discover \
  -s continental -p test_ashen_crown_rekindling_apse.py
python3 -B qa/verify_anvil_with_minecraft.py /tmp/apse-codec.zip --server-jar /path/to/pinned.jar
blender -b --python-exit-code 1 --python art/render_ashen_crown_rekindling_apse.py -- \
  "$p" /tmp/apse.zip /path/to/stock-client.jar /tmp/ashen-apse-review
```
