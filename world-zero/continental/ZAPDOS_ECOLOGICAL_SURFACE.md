# East Thunderhead ecological surface study — OFF

The raw detached substrate used elevation bands and a pre-named river line
to color broad cells. This review instead works from the exact decoded
Zapdos height field, preserving the authored neighbors and the Galespine
connection packets. It does not move a boundary, create a tree, load a
world, add any water, or activate gameplay.

The pass evaluates measured slope at 2.4 blocks, relative relief from
4.5- and 21-block weighted neighborhoods, and a strictly downhill
eight-neighbor contributing-area model. Elevation and terrain exposure
limit dark rock to relatively exposed high ground. Moist, sheltered
lower-gradient terrain receives a moss floor; narrow dry runoff lines
may read as light clay. The geometry is not biomes, actual drainage, or
a completed forest. Routing at the reserve edge uses nearest valid
terrain to avoid treating out-of-bounds cells as artificially deep
canyons. Depressions remain drainage endpoints.

The exact current output replaces 562,549 **existing top voxels only**
within 2,812 exclusive new-substrate chunks across nine Zapdos regions.
The explicit Galespine seam packets (one substrate packet, one old
packet), every prior authored packet, and all 46 other regions are
byte-identical. No support height, non-air coordinate, dry block count,
or vertical headroom changed. A separate graph replay checked all 21
signed destinations and all 42 corresponding distances. The full output
also rebuilt byte-for-byte. Review-only stock material palette:
andesite, tuff, moss block, clay, basalt, smooth basalt, blackstone.

**Hold for visual work.** Material zoning now follows the real slopes
and catchments instead of the large raw diagonal bands. The exact matched
standing-eye woodland view still resembles a flat moss carpet; the
exposed-slope view remains mostly bare. This is evidence for further
terrain sculpting and prop placement, not a visual approval. The
top-down paired PNG and Blender views use pinned 1.21.1 textures;
neither is a Minecraft client screenshot.

```sh
python3 -B world-zero/continental/test_zapdos_ecological_surface.py
python3 -B world-zero/continental/zapdos_ecological_surface.py \
  --old EXACT_LATE_REVIEW.zip --source EXACT_ZAPDOS_DETACHED.zip \
  --parent EXACT_FOUR_ACCESS_GEOMETRY.zip --out ZAPDOS_ECO_DO_NOT_INSTALL.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py ZAPDOS_ECO_DO_NOT_INSTALL.zip \
  --server-jar EXACT_MOJANG_1_21_1.jar
python3 -B world-zero/atlas/zapdos_ecological_compare.py \
  --inherited EXACT_LATE_REVIEW.zip --parent EXACT_FOUR_ACCESS_GEOMETRY.zip \
  --review ZAPDOS_ECO_DO_NOT_INSTALL.zip --substrate EXACT_ZAPDOS_DETACHED.zip \
  --client EXACT_STOCK_CLIENT.jar --out COMPARE.png --report RASTER.json
blender -b --python-exit-code 1 --python world-zero/art/render_zapdos_ecological_eyes.py -- \
  EXACT_FOUR_ACCESS_GEOMETRY.zip ZAPDOS_ECO_DO_NOT_INSTALL.zip EXACT_STOCK_CLIENT.jar EYES_FOLDER
```

Surface evaluation requires NumPy and SciPy; stock top-down comparison
also requires Pillow. The pinned four-access parent starts `bed78e7`,
not the earlier three-access review. The full offline output exact SHA256
is `b798b3f9646525b9fdcb5d6c89b68c482f742c0d4fb5a80b1b22faf9d6067997`.
