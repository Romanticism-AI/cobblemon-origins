# ORIGINS / Concept to hand-placed pixels (32×32)

Eight unmounted inventory art studies. First references: [FurfSky Reborn's artist spritesheet](https://hypixel.net/attachments/1654018899289-png.2999036/) in its [Hypixel release thread](https://hypixel.net/threads/furfsky-reborn-1-5-overheated.4101579/), and [ParakDraw's 32px item pack](https://www.curseforge.com/minecraft/texture-packs/medieval-tools-pack-32px/gallery), viewed as references only. None of their pixels are present in these files.

**Process:** original concepts were made with image generation for design and a 32×32 guide grid was drawn over each full-resolution concept. The final art was reconstructed by choosing every pixel (including alpha) in the editable glyph rows in `pixels.json`. The exporter serializes this grid; it doesn't resample, trace, quantize or correct an image. Rendered comparisons show the original concept beside the authored pixels, not an automatic scale conversion.

The Hypixel sheet shows distinct item families with interior highlights limited to a small focal material. The concept for Blackglass Copper uses black glass fracture planes around two connected copper masses, with dark oxide instead of emissive orange. The Ashford Pick has a cold bevel, a structural copper socket and a wrapped grip, three separate surfaces with different highlight treatment. Forge tool clusters were checked against actual ParakDraw inventory images.

The Lullaby Microphone concept uses new renders of the existing F002 held model under Blender as geometric reference: stepped ivory cap, rose yoke, dark plum grip and distinct brass collars. The generated interpretation is not the held texture. The Stillwing Repair Kit uses a cloth roll with exposed mallet and flat file; their profiles must occupy separate parts of the silhouette so it doesn't read like the abandoned closed-box draft.

Thermal Mantle uses a continuous cape opening rather than sleeve or armor outlines, with one broad wool fold and a warm exposed lining only on the turned side. Glacial Shard preserves two bands of cloudy ice on a chipped glacial slab, not a cut gemstone. These two studies neither add nor claim an item binding.

Raven Down uses a brightened rachis with a selectively visible cool rim so a dark feather remains distinct from ore. Rift Ring places oxidized bronze around a large transparent finger opening and keeps the single violet stone asymmetrical. These studies do not change loot, equipment or pose logic.

Unchanged game identities: Stillwing Repair Kit 423212 and Ashford Pick 423232 and Blackglass Copper 423233. This directory is not a pack and does not change carriers, issued items, held models, identifiers, world state or deployment. The failed earlier art is intentionally excluded.

Regenerate: `python export_pixels.py sprites` (Pillow). It rejects clipped, empty, malformed or disconnected authored art. Client appearance and approval are not asserted.
