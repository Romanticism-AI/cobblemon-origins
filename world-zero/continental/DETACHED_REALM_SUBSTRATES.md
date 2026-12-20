# Broad continuous dry substrate, not completed MMO landscapes

The three sibling authoring polygons cover large additions to the actual
native world, rather than hundreds of tiny POIs or a single huge square.
Their coarse relief is sampled from the exact continental mask/layout and
refreshed against actual occupied late-front median heights. Native
regions/chunks stream to disk without a whole-world voxel array; material
strata follow drainage, altitude and broad landforms. Each new column
has a fourteen-layer grounded dry section. No new water or gameplay
provider is included.

| Realm | Existing native columns | New substrate columns | Total in reserved land | Reserved cover |
| --- | ---: | ---: | ---: | ---: |
| Articuno | 360,275 | 875,941 | 1,236,216 | 17.73% |
| Zapdos | 359,698 | 807,366 | 1,167,064 | 18.17% |
| Moltres | 331,396 | 855,477 | 1,186,873 | 16.66% |

Total including neutral ground is 3,608,099 native top columns, not the
finished playable world. The 2,538,784 new columns lie in distinct
irregular regional polygons. Every old chunk packet (5,929) and every
new column's actual realm mask were independently checked; all 10,380
new packets/35,542,976 added material voxels decoded.
The actual combined official Mojang reader passed 55 regions,
16,309 chunks, 33,908 sections and 45,767,418 dry voxels. The sibling and merged codec archives matched independent full builds
byte-for-byte; the deterministic Zapdos repack has each region and
receipt byte-identical to the originally decoded emission.

The source base is the exact earlier late-front V1 review, not a silent
replacement for the Thunderhead terrace V2 review or historical
Twelve Fields. The detached authoring strategy deliberately keeps a
two-block side margin next to existing occupied chunks and a separate
inventory of 666 seams. It avoids changing original ordinary one-cell
dry walking graph connectivity. It does not prove a player cannot jump
the gap; no Minecraft player traversed these areas. Later manual
seam grading, drainage, ecology, builds, encounters and visual craft
remain required. This is a large authoring substrate, explicitly
OFF / HOLD, not a release, complete wilderness, active hunt, or visual
sign-off. The isolated source variants and codec fixture are not
server saves.

## Reproduce

    python3 world-zero/continental/east_thunderhead_substrate.py --archive EXACT_LATE_FRONTS.zip --mask MASK.gz --scaffold EXACT_SCAFFOLD.json.gz --plan world-zero/continental/continental_layout.json --out NEW_ZAPDOS_SUBSTRATE.zip
    python3 world-zero/continental/matched_realm_substrates.py --archive EXACT_LATE_FRONTS.zip --mask MASK.gz --scaffold EXACT_SCAFFOLD.json.gz --plan world-zero/continental/continental_layout.json --out NEW_OTHER_REALM_SUBSTRATES.zip --realm both
    python3 world-zero/qa/verify_detached_substrate_union.py EXACT_LATE_FRONTS.zip NEW_ZAPDOS_SUBSTRATE.zip NEW_OTHER_REALM_SUBSTRATES.zip MASK.gz NEW_CODEC.zip
    python3 world-zero/qa/verify_anvil_with_minecraft.py NEW_CODEC.zip --server-jar EXACT_OFFICIAL_BUNDLE.jar

The verifier refuses mismatched exact archive pins, changed old
chunk bytes, foreign-mask columns, missing/different per-region
counts, or any removed side margin. It outputs the standard region
codec receipt only; no parent save metadata or production runtime
is present. Generation does not imply a native client ran.


## One deliberately graded Galespine access

A separate optional Zapdos candidate connects the previously detached
eastern substrate near Galespine Pasture. The five adjacent manually
graded rows fill 33 previously empty columns (462 dry blocks) only.
Two chunk packets are rebuilt; no previous occupied voxel was
modified. Actual old and new footing are checked. The new endpoint is
57 ordinary dry graph edges from Galespine, and 806,933 of the 807,366
new substrate top columns are reachable from it. The remaining 433
have steep or isolated top surfaces. All 21 signed campaign waypoint
distances stayed exact in the actual 9,230-chunk Zapdos tie comparison.
Official Java 1.21.1 read 19,353 sections / 21,528,028 blocks. No native
walking, parkour, rendered scenery, resource or encounter authority is
claimed.

The exact detached three-realm union plus the separate Zapdos tie has
55 regions, 16,309 chunks, 33,909 sections and 45,767,880 dry blocks;
its full official codec read also passed. The untouched Articuno and
Moltres substrate regions remain byte-identical to the detached union.
Their walk connections are separate future reviews, not implied.
