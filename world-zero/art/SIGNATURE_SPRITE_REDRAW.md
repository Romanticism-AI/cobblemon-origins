# Native signature sprite pilot (art only)

Three signature silhouettes, six authored native 32×32 RGBA images. No
resampling, generation service, alternate image substitution, model
geometry change, new item registration or installation. The comparison
sheet derives 16×16 from the original 32×32 with nearest-neighbor and
shows both sizes over equal dark/light cards. The names/order answer key
is separate. All four Windfeather Bow draw states are shown at both sizes.

* **Stonefist Gauntlets:** The old duplicate silhouettes compete for
  height and merge into a large diagonal cluster at 16 px. The replacement
  uses one pronounced three-crest stone hand, larger shading groups and a
  warm compact wrist. It retains the exact earlier 2D alias, historical
  CMD 423200, and does not touch either editable or Java held geometry.
* **Pebble Guard:** No old flat icon exists in the approved source; the
  64 px UV atlas is not represented as an old inventory sprite. The new
  look has an asymmetric tapered face, one strong fractured chalk band
  and a darker right return with a sliver of the existing reverse grip.
  It supplies a new namespaced icon asset only; there is no CMD or item
  registration.
* **Windfeather Bow:** The prior idle native reductions lose much of the
  string and read as a detached crescent. Broad stepped olive limbs, ivory
  feathered tips and a distinct chord keep the negative space visible;
  the stable leather grip anchors the silhouette. All four new sprites
  retain their exact existing asset paths and 423202 remains unchanged.
  No bow model predicates, atlas tiles, skill, or gameplay logic change.

Reproduce from the repo root with these exact local input references:

```sh
python world-zero/art/signature_sprite_redraw.py --world world-zero \
  --stone Stonefist-Gauntlets-Final-Editable.zip --archive extracted-stage-ii.json \
  --registry stage-ii-catalog.json --equipment stage-ii-equipment.tsv \
  --out Signature-Native-Sprite-Pilot.zip
python world-zero/art/signature_sprite_comparison.py --world world-zero \
  --stone Stonefist-Gauntlets-Final-Editable.zip --archive extracted-stage-ii.json \
  --registry stage-ii-catalog.json --equipment stage-ii-equipment.tsv --out unused-review
```

This optional PNG ZIP is not an installable pack; it cannot change the
GUI used by an existing 3D model. It only delivers flat review sprites
for menus/guides or an explicit later integration. All six PNGs are
source-authored inside the Python module. Old files are not duplicated in
the patch. The comparison reads the original exact artifacts on demand.
No Minecraft client, Blockbench app, in-world display or server was run.
