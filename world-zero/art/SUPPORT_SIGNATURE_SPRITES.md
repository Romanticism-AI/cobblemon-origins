# Approved support signature sprites — art-only batch

These four icons are redrawn at native 32×32 RGBA, checked at incidental
16×16 sample size, and pinned to the exact historic names/roles and existing
art sources. The new bytes are the only PNG payload. No model, source atlas,
3D mesh, stock override, recipe, stats, spell, carrier, or mounting action is
included. The two loose PNGs remain loose (they are not silently given a
Minecraft alias). The 3D proper models and legacy inventory views stay as
they were.

| Exact identity | Why the prior flat PNG is retired for this art batch |
|---|---|
| F002 Igglybuff Priest — Lullaby Microphone | Rose ornament and bright floating dots competed with the opening between head and grip at 16 px. A large ivory grille, plum stem and physically open side yoke now read first. |
| F010 Chingling Priest — Harmony Ribbon | The prior punched ring worked but heavy saturated coral wings crowded the actual woven scarf. Keep that open loop, mute the asymmetric wings and keep the two folded ribbon tails distinct. |
| F012 Frillish Guardian — Wraithsilk Mantle | The prior image collapses at 16 px into a rounded material lump. The new mantle has an open neck, sloped shoulders, two quiet clasp highlights and split lower drapes. A restrained cold lining emphasizes the fold instead of becoming a second object. |
| F013 Hoothoot Hunter — Nightglass Visor | The old ruby lenses were clear but the too-round lower silhouette read as two separate coins. Angled panes, a shallow stepped brow, an unmistakable bronze bridge and bottom negative space establish one piece of optics. |

The old art is reproduced from the four pinned local source modules for
comparison only; no archived PNGs or duplicate sprite backups are added to
the repository. The blind sheet keeps names hidden with a separate answer
key and equal old/new native and nearest-neighbor scale checks. Separate
before and after strips are provided for review. No Minecraft UI rendered.

```sh
python world-zero/art/signature_support_sprites.py --world world-zero \
  --archive extracted-stage-ii.json --registry stage-ii-catalog.json --out optional-review.zip
python world-zero/art/support_sprite_comparison.py --world world-zero \
  --archive extracted-stage-ii.json --registry stage-ii-catalog.json --out unused-comparison
SUPPORT_WORLD=world-zero SUPPORT_ARCHIVE=extracted-stage-ii.json \
  SUPPORT_REGISTRY=stage-ii-catalog.json PYTHONPATH=world-zero/art \
  python -m unittest test_signature_support_sprites
```
