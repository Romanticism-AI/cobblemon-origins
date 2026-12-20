# Embercrust Lee — Moltres tier-7 habitat review

An off-trail volcanic shelter 32 dry steps from the upper bank of
Rhyolite Saddle. A fractured basalt cap catches the prevailing ash
above a sheltered tuff floor, with a detached flow fragment as flank
cover; neither is a ruin, roadblock, artificial arena, or gate.
The den gives the regional Fire form of **Vulpix F086** a siting
proposal for a level-7 skittish encounter. Its Stage II Mage role is
still a proposal. There is no spawned Pokémon, level grant, combat,
aggression implementation, loot, harvesting, or boss assignment.

The pocket is hand-authored in irregular native block cross-sections:
484 additive basalt, tuff, blackstone and terracotta blocks across 103
existing substrate columns. The shaded 3×3 den has three blocks of
headroom and a dry, standable floor. The approach stance sees the bed
at 6.882 blocks; the separate eight-edge dry retreat turns east behind a
lower basalt fragment. Mutation tests remove the roof and obstruct the
standing eye ray, verifying the geometry proof fails closed. No block
of the substrate or saddle was replaced.

```sh
python3 -B world-zero/continental/embercrust_lee.py EXACT_RHYOLITE_SADDLE.zip \
  Continental-Masks.json.gz EXACT_STAGE_II.json EXACT_COBBLEMON.jar \
  EMBERCRUST_REVIEW.zip --codec EMBERCRUST_CODEC.zip
python3 -B world-zero/continental/test_embercrust_lee.py EXACT_RHYOLITE_SADDLE.zip \
  EMBERCRUST_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py EMBERCRUST_CODEC.zip \
  --server-jar EXACT_MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_embercrust_lee.py -- \
  EXACT_RHYOLITE_SADDLE.zip EMBERCRUST_REVIEW.zip EXACT_STOCK_CLIENT_JAR REVIEW_IMAGES
```

Uninstalled geometry review only. Stock-textured studio views use exact
1.21.1 textures and no launched Minecraft client. They show the physical
shelter and retreat, not actual light levels, Pokémon navigation or combat.
