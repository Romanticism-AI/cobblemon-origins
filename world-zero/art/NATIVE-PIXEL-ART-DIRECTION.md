# ORIGINS inventory art: native pixel workflow

Correct item IDs, good file exports and distinguishable colors are not
art approval. The initial atlas-style sprite batch and workshop routes
remain technical inputs, not the new visual reference.

## References and what changes

- [Jasper Boerstra's Mojang texture interview](https://www.minecraft.net/en-us/article/try-new-minecraft-textures):
  reduce excessive antialiasing; keep crisp, relatively flat forms; apply a
  coherent visual technique across the pack. This does not mean copying a
  stock sprite or reusing one diagonal silhouette in every item.
- [Cure's first-hand pixel art tutorial](https://pixeljoint.com/forum/forum_posts.asp?TID=11299):
  organize pixels as connected masses with intentional edges. At 16×16,
  tiny repeated details, long doubled contours, and smoothing between every
  value consume pixels the silhouette needs.
- Compare against the actual Java 1.21.1 client item assets, not images
  rendered at unknown resolution. Cookie, copper ingot and shears use
  differently proportioned silhouettes with few opaque color families.
  This suggests a small working palette for each material, not a rigid
  palette count imposed on every icon. Unrelated stock pixels never enter
  the redrawn PNGs.

## Review process

1. Choose a specific held/physical form and its most diagnostic edge or
   void. Draft that shape directly on a 16×16 grid before adding color.
   Timber is a split billet; the clasp points away from the throat;
   the fitting has an open jaw that is not an ingot or ring.
2. Paint 2–4 broad light/midtone/shadow groups that describe material.
   Use a shared light direction and discard details that only appear in
   zoom. Use transparent pixels deliberately, not as a decorative halo.
3. Review an original 1× slot on light and dark backgrounds with its
   likely neighbors and Minecraft references. Enlarge only to diagnose
   individual clusters. A written tooltip must not do the entire job.
4. Only after a small group meets that visual standard should replacement
   work repeat at catalog scale. Keep rejected drafts and generated
   exports out of the installed/default pack; where a retained held model
   exists, inventory art is a separate asset. Runtime/client QA is its
   own approval step, not evidence of taste.

The first round covers Trail Cake, Cistern Fitting, Hushbead Choker and
Frostpine Timber. The next studies make Stormfern Fiber's tied stems,
Blackglass Copper's fractured host and Frostiron Ingot's flat worked
planes distinct before coloring. Raven Down is an archived drop study
only. The equipment set separately studies Wickglass Lantern,
Ribshell Buckler and Concord Prism.

The optional `swap_native_inventory_studies.py` personal-review pack can
replace exactly five flat PNGs already routed by the earlier approved-
provenance workshop pack: Timber, Cake, Fiber, Copper and Ingot. It
requires the exact previous ZIP, replaces only those five art files and
the pack label, and is a substitute, never a stack. No equipment, Raven
Down or Cistern Fitting texture is swapped: their current identities or
3D context do not establish a safe flat sprite override. The generated
ZIP is unmounted, and neither it nor this larger set of studies is
catalog-wide visual approval. The stock files are references only and are
not part of the raw sprite exports.

The `--components` variant adds three exact flat routes: Blackglass Rivet,
Stormfern Wrap and Reedlock Poultice. Stillwing Repair Kit is drawn for
review but stays outside the pack: its current model uses a held atlas,
not an isolated inventory PNG. This version also replaces, never stacks
with, the earlier optional workshop previews.
