# ORIGINS: archived equipment, first five studies

Five hand-plotted 32×32 pixel sprites for five exact historical equipment identities.
The English names on the comparison are translations for review, not runtime renames.
The experiment is **archive-only, unmounted** and does not silently reactivate legacy gear,
modernize an evolved form into an eligible bond, or change any item, alias, state,
model, registry, carrier, production route or resource-pack file.

| Historical item | Historical carrier / CMD | 16px cue and old-art retirement |
|---|---|---|
| Buizel / Botas de vadeo | leather_boots / 421802 | Staggered, wide-soled boots with buoyant ochre ankle cuffs; replaces the repeated front-on matches in this proposal only. |
| Chandelure / Farol de vigilia | blaze_rod / 421804 | Long angled staff grip, open silhouette of dark iron around one recessed violet flame; supersedes the heavy squared cane/light icon for private review only. |
| Magnemite / Aguja de veta | prismarine_shard / 421805 | Open copper cradle and a pointed red/blue magnet on a single pivot; keeps both pole colors but retires the opaque circular compass motif in this proposal. |
| Sandshrew / Coselete de duna | chainmail_chestplate / 421809 | High sided shoulder plates, distinct open collar, rows of ochre scales and a dark closing belt; replaces the overly bright glitter woven vest depiction privately. |
| Vulpix / Guardabrasa | prismarine_shard / 421811 | Iron suspension fork and paired curled ember tufts below a visible cord opening; replaces the chunky orange disc depiction in this study. |

The ledger covers all 16 slots (12 IDs). None can currently be counted as a proven
modern exact-owner, exact-role, exact-state replacement. In particular Buizel's
Floatguard Vest changed slot, Chandelure's staff is not Litwick's relic, and assets
for similarly named Windfeather, Pebble and Cistern gear are not cross-owner aliases.
The old Blastoise shield renders the exact same texture in idle and block; preserve
both dispatch states, but one prospective redraw is sufficient. The four Galvantula
bow frames are distinct; neither substituting Windfeather nor painting just the old
idle settles the three independently dispatched draw states. Eleven unchanged
state slots remain (seven uniques plus the three Loom pulls and a shared shield block).

The pinned historical ORIGINS-3D ZIP, and Inventory-Sprite-Audit JSON, are input only:
```sh
python world-zero/art/archived_equipment_sprites.py HISTORICAL_ORIGINS_3D.zip Inventory-Sprite-Audit.json NEW_REVIEW_DIR
ORIGINS_HISTORICAL_SPRITE_ZIP=/path/to/ORIGINS-3D.zip \
ORIGINS_SPRITE_CENSUS_JSON=/path/to/Inventory-Sprite-Audit.json \
python -m unittest discover -s world-zero/art -p test_archived_equipment_sprites.py -v
```
Use the exact hashes in the script. New output directory required. Scale views use
nearest-neighbor sampling and draw original pixels on a fixed neutral background.
Blind sheet order is the same as the comparison but names and original crops are
removed. The rightmost small inset per column is actual 16 pixels on the review
image. This demonstrates native-pixel silhouettes, not a Minecraft render or an
external blind player test. No copies of retired PNGs are shipped; only the
intentional side-by-side reference sheet contains those pixels.
