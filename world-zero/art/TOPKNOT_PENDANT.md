# F002 Topknot Pendant | isolated art candidate

The pinned Stage II v0.22 catalog explicitly retains **Topknot Pendant** for
F002 **Igglybuff, Priest**. The archived v0.07 F002 reference identifies the
Necklace slot and the chain/setting construction. The approved note does
not specify each design contour. This implementation interprets the topknot
as layered pink enamel tucked into a tapered brass setting; broad, sparse
gold links frame open air rather than filling the interior. The rear is
a plum backing plate with a small inset maker mark, not the same pink face.
This is distinct from the straight-grip Lullaby Microphone and unrelated to
any change of item name, recipe, healing, stats or effects.

The editable project embeds a 64 px atlas and has 28 named, connected
volumes in three groups. The Java model references the exact
`origins_topknot:item/topknot_pendant` asset and its matching material;
the separate `origins_topknot:item/topknot_pendant_icon` model refers to
a hand-drawn 32 px alpha sprite. This candidate has **no CMD, stock
override, mountable pack, recipe or runtime issuer**. Java item hand
transforms are supplied as display hints only. The necklace does not
implement an actual worn player armor layer.

```sh
python -B world-zero/art/topknot_pendant.py \
 --catalog review-input/catalog-v0.22.json --out Topknot-Pendant-Editable.zip
ORIGINS_STAGE_II=review-input/catalog-v0.22.json \
 python -B -m unittest discover -s world-zero/art -p test_topknot_pendant.py
blender --background --factory-startup --python-exit-code 3 \
 --python world-zero/art/render_topknot_pendant.py -- \
 Topknot-Pendant-Editable.zip NEW_STUDIO_DIR
```

The studio images render the exact exported Java cubes and atlas in Blender.
They do not establish Minecraft or Blockbench UI preview behavior or actual
accessory fit, display context or in-game legibility.
