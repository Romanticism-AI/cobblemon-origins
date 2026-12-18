# Historical equipment sprite review, closing set

These five hand-edited 32px PNGs close the historical equipment-only census for
private review. Exact archive owner, carrier and CMD are retained in the register.
English names are review labels, not renames. Inspect same-scale dark and light
boards: large patch is native 32 enlarged, beside a nearest-neighbour 16 preview
and its literal 16-pixel crop.

| Historical item | Owner · carrier · CMD | Key silhouette difference |
|---|---|---|
| Anillo del faro / Beacon Ring | Ampharos · prismarine_shard · 421808 | Broad tilted opening, black enamel arms and a small raised red beacon instead of a huge round jewel. |
| Cayado de savia / Briar Staff | Roselia · stick · 421806 | Woody Y bifurcation, real gap, small muted garnet and slate-blue calyces at different heights rather than one flat bicolor bouquet. |
| Segur de muda / Molt Axe | Axew · stone_axe · 421810 | Canted single ivory tooth, short handgrip, hard green collar, asymmetrical blunt crown separated from the grip. |
| Garfio de cornisa / Ledge Hook | Sneasel · stone_sword · 421801 | Inward hooked nose and thin blue chalk light on the arch; simple copper wrap rather than jewel and thick drooping dagger blade. |
| Manto de las térmicas / Thermal Mantle | Charizard · leather_chestplate · 421812 | Readable shaped shoulder yoke across two long, ragged blue-green membrane panels; clay-orange ribs are trim, not two brilliant wings. |

The complete register joins this set to the two independently pinned earlier archived
sprite candidates. It enumerates **16 distinct dispatch states, 12 historical owners
(item CMDs), 15 distinct drawn RGBA forms**. Breakwater's idle and block share one
depiction under their unchanged separate transforms; Loom's four states are distinct.
No historical files were removed. No modern supersessions were invented; none is
active, installed or newly approved for issuance. This is raster art only: no
models, stats, hitboxes, controls, runtime aliases or resource pack metadata.

To regenerate, supply the four exact hashed inputs declared in the source:
```sh
python world-zero/art/archived_equipment_finish.py ORIGINS-3D.zip Inventory-Sprite-Audit.json \
  ORIGINS-Archived-Equipment-Pilot.zip ORIGINS-Archived-Equipment-Actions.zip NEW_OUTPUT_DIRECTORY
ORIGINS_ARCHIVE_OLD=/path/to/ORIGINS-3D.zip \
ORIGINS_ARCHIVE_CENSUS=/path/to/Inventory-Sprite-Audit.json \
ORIGINS_ARCHIVE_PILOT=/path/to/ORIGINS-Archived-Equipment-Pilot.zip \
ORIGINS_ARCHIVE_ACTION=/path/to/ORIGINS-Archived-Equipment-Actions.zip \
python -m unittest discover -s world-zero/art -p test_archived_equipment_finish.py -v
```
Candidate textures in this archive are only the five new ones; the register refers to
earlier files by exact source batch and receipt so those PNGs need not be duplicated.
No copies of the old PNGs are packaged except rendered crops on the evidence boards.
