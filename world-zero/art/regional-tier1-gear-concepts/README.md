# Tier I regional equipment visual concept kit (OFF)

15 original native 16px designs cross-check the exact root proposed
126-row basic native identity index (source SHA
9d03b41b544b30779969c0d8b13b87dd9ff84ec381475beed6bc67737b1170c0).
That index is inactive; this review uses draft origins_equipment:
identities only and allocates **no model codes**. Exact labels, realm
(articuno, zapdos, moltres), slot, proposed carrier, Tier I
required level, role mask and offense-ring designation match.
No recipes, stats, issuers or actual worn model/armor skin are changed.

| Realm | Head | Chest | Feet | Ring | Weapon concept |
|---|---|---|---|---|---|
| Articuno | Frostpine Fur Hood | Frostpine Quilted Vest | Frostpine Mukluks | Frostpine Inset Band | Frostpine Runewood Staff (Mage) |
| Zapdos | Reedlock Brim Hood | Reedlock Lamellar Vest | Reedlock High Boots | Reedlock Braided Band | Reedlock Reedbow (Hunter) |
| Moltres | Ashford Forge Helm | Ashford Plate Jacket | Ashford Soot Boots | Ashford Copper Clasp | Ashford Headstone Mace (Warrior) |

Each region uses a shared material palette and deliberate silhouettes.
Coldblue cloth, pale fleece collars and strapped mukluks vs broad
storm brim, woven horizontal reed lamellae and high narrow waders vs
open squared forge cap, longer split plate jacket and dark low plated
boots. Ring apertures are real transparent holes: oval with pale
inset vs low horizontal braided band vs upright copper clasp. The
three simple weapon concepts are physical role forms (crystal wood
focus, curved reed bow, headstone mace), not signature equipment or
invented abilities. In armor inventory art, slot recognition still
requires a recognizable common underlying silhouette. The initial
chest comparison was almost identical (0.95–0.98 same-slot mask
overlap); revised narrower fur vest, asymmetric wider lamellar vest,
and split plate jacket reduce those shape comparisons to ~0.79–0.81.
All 15 same-slot pair masks remain distinct. This is only a
structural diagnostic; no native or independent visual approval.

The reference is exact stock Minecraft Java 1.21.1 armor, bow, mace,
axe, simple materials and crystal source assets. Only source hashes
are kept, no vanilla PNGs in the resulting review ZIP. The user
board contains true 1x dark/light and shape-only native slots plus
enlarged original pixels. Boot pairs have exactly two complete
connected groups. Reedbow's one-pixel diagonal taut string uses
8-neighbor connectivity; its two isolated 4-neighbor pixels are
intentional diagonally connected string pixels, not clipped fragments.
Other icon silhouettes are one continuous connected group. All
items retain a transparent border and binary alpha.

```sh
python world-zero/art/regional-tier1-gear-concepts/build_review.py \
 EXACT_JAVA_1_21_1_CLIENT.jar EXACT_BASIC_NATIVE_INDEX.json NEW_REVIEW.zip NEW_BOARD.png
ORIGINS_STOCK_CLIENT=EXACT_JAVA_1_21_1_CLIENT.jar \
 ORIGINS_BASIC_INDEX=EXACT_BASIC_NATIVE_INDEX.json \
 python world-zero/art/regional-tier1-gear-concepts/test_review.py -v
```

Three focused tests: exact concept grid, topology, ring holes, true
native size, same-slot masks, bounds refusal, exact 126-row index
identity checks, deterministic original-only package. Only these 15
of 126 proposed entries are drawn here. No native graphical client,
server, model binding or equipped/worn visual claim.
