# Windfeather Bow | F004 weapon art review
Original 32px hand-keyed inventory art for the Pidgey-inspired Hunter
bow. The asymmetrical walnut recurve, muted blue-green horn lamination,
ivory feather inserts, saddle grip and flax string distinguish it from
an ordinary bow without relying on glowing particle decoration.
Historical CMD 423202 is reference evidence only. This source does not
alter current item selectors, use/pulling predicates or inventory items.

The editable Blockbench and Java model candidates have 23 connected
rotated cuboids at idle and 25 at full draw. The draw pose changes the
string and nocking point; the limbs remain static, not a real animation.
The separate 64px atlas is entirely hand-keyed. The original inventory
icon and exact stock 1.21.1 slots can be compared by supplying the pinned
client JAR. The new timber shape reads at native inventory size, but
detail is easier at 32px. Studio render evidence shows the actual idle
model; the stock-texture/client gameplay and draw animation are not
approved or installed.

```sh
python3 world-zero/art/windfeather-bow-review/export.py new-review-directory --client optional-exact-client.jar
blender --background --python world-zero/art/windfeather-bow-review/render.py -- new-review-directory new-studio-directory idle
blender --background --python world-zero/art/windfeather-bow-review/render.py -- new-review-directory new-draw-studio-directory draw
```
