# Regional provision item art — OFF

Six new original literal 16×16 studies cover the current missing visual
identities in the regional Cook and Alchemist source. They are not tiered item
issuers, recipes, a resource pack, a selector proposal, or a replacement for
the original 3D tool/node assets. Thirteen exact grade variants share six
drawings; actual component markers, food values, quality, stock, cooldown, and
names remain unchanged. Native item and quality authority stays in the
specified pinned source. The neutral stock carrier has **no CMD allocated**.

| Region | Item | Carrier | exact custom_data fields | Grades |
|---|---|---|---|---|
| Zapdos | Rushwater Siltbud | fern | origins_rushwater.siltbud=1b | Q1–2 |
| Zapdos | Rushwater Trail Ration | bread | origins_rushwater.ration=1b | Q1–2 |
| Moltres | Sootcap | nether_sprouts | origins_ember_scrape.sootcap=1b | Q1–3 |
| Moltres | Cinder Cap Crumble | cookie | origins_ember_scrape.crumble=1b | Q1–3 |
| Articuno | Meltwater Lantern Salve | paper | origins_alchemy.recipe="meltwater_lantern_salve" | Q1–2 |
| Moltres | Blackglass Survey Chalk | paper | origins_alchemy.recipe="blackglass_survey_chalk" | Q2 |

A separate native `quality` field is kept on every variant. The two paper
carriers retain max_stack_size=1; the cooked outputs retain their respective
1.6s/2.4s native food duration, nutrition, and saturation.

The direct reference is the exact stock Java 1.21.1 client asset JAR with
SHA1 30c73b1c5da787909b2f73340419fdf13b9def88. The item model files independently
verify the carrier texture paths (fern is the untinted source block PNG;
nether sprouts use the item PNG). Stock wheat, torchflower seeds, dried kelp,
bread, mushroom, bowl, bottle, brick and ingot are visual references only:
Minecraft's broad light and dark masses, distinct form clusters, step edges,
limited swatches, and negative space inform the new original drawings.
There is no sampled palette or pixel copying. The comparative board shows the
actual stock assets only as references; the exported review ZIP explicitly
contains no stock pixels, pack metadata, item model, gameplay files or
overrides. It may not be installed. The stock-free board has original art only.

At native 1× Siltbud and Sootcap give the clearest physical first reads as
reed bulb and paired mushrooms. Ration reads as wrapped food, and Crumble as
a rectangular bake rather than a cookie. Their precise recipe ingredients are
not fully communicated from silhouette alone. The salve can still read as an
ordinary sealed jar. Survey Chalk may be called a pencil by a blind viewer.
These are honest visual holds; no independent user/read approval or
authenticated client display is asserted. All candidate/stock variants stay
unchanged in the runtime, particularly the prior Articuno Pith/Cake artwork,
which already had its own exact review. Grade readability is a tooltip
concern here, not a new undocumented set of recolors.

Generate direct stock comparison (Pillow):

```sh
python world-zero/art/regional_provision_sprite_review/export.py \
    EXACT_OFFICIAL_1_21_1_CLIENT.jar NEW_REVIEW.zip NEW_COMPARISON.png
ORIGINS_STOCK_CLIENT=EXACT_OFFICIAL_1_21_1_CLIENT.jar \
    python world-zero/art/regional_provision_sprite_review/test_review.py -v
python world-zero/art/regional_provision_sprite_review/stock_free_board.py NEW_ORIGINALS.png
```

Proof: 4 targeted tests, authentic stock model paths and renderer source art,
13 marker variants, six transparent connected native-size PNGs, deterministic
rebuild, invalid source/grade/carrier/CMD examples denied. No Minecraft server
or graphical client was launched. The stock-free comparison is distinct from
an in-client GUI screenshot.
