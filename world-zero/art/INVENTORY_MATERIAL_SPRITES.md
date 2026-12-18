# Harvest materials · native pixel redraw

These are the first three redesigned custom **inventory** sprites in the
ORIGINS art pass:

- **Frostpine Timber**: pale sawn end, longitudinal grain and one cold rime edge.
- **Stormfern Fiber**: curling foliage, deliberately open gaps and tied dry strands.
- **Blackglass Copper**: angular dark matrix and one concentrated copper seam.

Each has a hand-authored 16 px base, shared directional lighting, transparent
margin, and selectively placed 32 px interior pixels. The Before/After tool
shows the exact older icons and the new silhouette at true scale as well as
nearest-neighbor enlargement. It does not substitute recolored 3D objects
or claim these are screenshots. The tool and equipment redraws are separate.

`inventory_material_sprites.py NEW.zip --underlay LOWER.zip [...]` verifies
the supplied same-version resource route. The optional ZIP contains only
format-34 metadata and exactly three same-namespace item models/textures.
It keeps the exact existing identities 423211/423231/423233. It never touches
vanilla model overrides, adjacent data values, packs outside the three
namespaced files, inventory, crafting, drop quality or a saved world.

When a reviewed user deliberately stacks the ZIP over those matching
materials, the same item aliases are shown as flat inventory-style
sprites rather than the older 3D pieces. In Java 1.21.1 this changes the
visual mesh for those three aliases in other item views as well; it is
not a GUI-only switch. The tool rejects absent or foreign model ownership
and requires exact-point routes on the tested lower stack. It does not
automatically mount a pack or change the branch's default client assets.
Real Minecraft visual verification remains separate.

`starter_tool_sprites.py` uses the same exact underlay validation for
Stillwing Hand Axe, Stormkeeper Shears, and Ashford Pick. It deliberately
ships 16 and 32 px art in a review-only ZIP with no models or pack metadata;
the current 1.21.1 held voxel tools are not replaced by flat sprites.
The axe's chopped frost bit, the shears' open jaws and separate loop
holes, and the Ashford Pick's asymmetrical dark head remain distinct at
native scale. A newer in-game context adapter can later select flat UI
art without erasing held models; this candidate has no such adapter.
