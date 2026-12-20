# Rimecross Valley · Articuno terrain candidate

The long westbound Stillwing–Moraine road has a broad unbuilt flank to
the north of its glacial rim. Rimecross gives that slope a landform rather
than a row of roadside objects: a dry, meandering melt trough, two
unequal scraped walls, stepped rubble beds, and a deeper snowy head
receding behind them. Stock tuff, exposed andesite, a discontinuous
calcite seam, frost patches, and old ice show the terrain's drainage.
Spruce is clustered on low gravel-and-moss benches rather than exposed
walls; the rooting checks cover immediate and wider footing. Banks collect
separate groups of glacial rocks. Deeper old snow drapes the upper crest,
and broad oblique scree fans cut through the lower gray slopes.

From the old road, an existing dry rise leads to one verified seam
`(-1750, 100, -646)`. A low forested route and a higher route over the
moraine meet again in the upper valley. They are physically traversable
independently, with no signs, gates, mining, spawning, safety fields,
or altered road blocks. The alternative high route is supported by a
broad asymmetric mass of glacial deposits rather than a thin line of
blocks. All previous dry paths and structures still use their original
terrain; Rimecross is optional, not a new mandatory route to Moraine.

## Scope and reproducibility

- The exact canonical 42-region archive and compressed Articuno mask are
  required. This produces a candidate overlay for one native region, not
  an installation, playable save, carrier pack, or world border.
- Use either candidate revision by rebuilding deliberately; never layer
  terrain candidates casually. This compiler does not install or combine
  itself with a live world. Neither hunts nor profession nodes are assigned.
- The source verifies every old voxel on readback, all unaffected native
  chunk bytes, the signed old approach, the sole traversable old/new contact,
  and every old shortest dry distance in its connected regional component.

```sh
python3 -B world-zero/continental/rimecross_valley.py CANONICAL-REGIONS.zip \
    Continental-Masks.json.gz Rimecross-Valley-Candidate.zip \
    --codec-zip Rimecross-Valley-Native-Codec-Only.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py Rimecross-Valley-Native-Codec-Only.zip \
    --server-jar PINNED_SERVER_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_rimecross_valley.py -- \
    CANONICAL-REGIONS.zip Rimecross-Valley-Candidate.zip PINNED_CLIENT_JAR Review-Images
```

The native reader is used offline. The matched old-rim view and the
lower-gully/upper-moraine views are Blender renders of one-block native
geometry with exact stock 1.21.1 block textures; not in-game captures,
game lighting, player movement, or aesthetic sign-off.
