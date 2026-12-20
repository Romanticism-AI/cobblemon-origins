# Frostpine Timber: split billet inventory study

Unbound visual study. The 16×16 grid is painted by hand. A large warm
crosscut now closes the lower-left end; short sapwood marks follow the
split; one frosted seam remains at the opposite end. Earlier drafts with
a continuous blue-gray streak were read as a metal bar in dark slots, so
that streak was removed. At native size the final blind read was a roughly
squared plank/log with a visible end; the prior optional-source sprite
read as a shorter, crooked wood scrap. This is an internal visual check,
not an installed or user-approved replacement.

The comparator is the literal-16 output of `inventory_material_sprites.py`,
not a production resource-pack observation. Exact Java 1.21.1 textures
were used only as independent private references. Exporting the artwork
stores no Minecraft assets, resource pack, selector, model, or installer.

Run `python3 world-zero/art/frostpine-timber-review/export.py review-out`
with Pillow. This generates an original RGBA texture and a comparison on
neutral light and dark slots at literal 16px and enlarged 4×; it does not
change item data, recipe, Frostpine Timber's issued appearance, or any
default client/server setting.
