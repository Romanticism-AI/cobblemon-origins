# Split Weir Silt Verge — direct physical Cook V3 / L1 review V2 (OFF)

The former survey's Rattata L1 bed and observer were absent from the final f410 native geometry; their old coordinates are not transplanted. Direct V1 re-author established a coherent rooted east-bank branch from the actual Emberwell Cistern east ledge. V2 is directly authored on exact physical Cook V3 parent 9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b, not a region replacement or blind sibling overlay.

The common f410→Cook actual native delta was independently decoded as 14 new physical cells (four podzol/mushroom and three moss/fern pairs). In shared native region r.-2.1 Cook changed packets 163 and 224; the actual silt authored change set 297–299, 329–332, 361–364 is disjoint. V2 retains both exact Cook packets and all 14 actual plant cells across their three regions. The prior Cook composition receipt and all 54 unrelated native regions are retained.

V2's broad runnel uses irregular narrow clay/terracotta sediment stripes on darker ash/tuff/basalt shoulders, not a uniform orange sheet. A grounded split masonry ruin includes connected timber sluice crossbeam, stepped side walls, a dry channel rim and trace, and clustered fallen stone. No fake water or new resource production authority. The new F006 Rattata L1 review bed and observer are (-837,91,687) and (-843,93,685): 3×3 clay support and clear volume, 7.097-block eye ray, dry travel 73 home→bed/65 home→observer/8 bed→observer; independent reciprocal old-north/south retreats 51/60. 1,124 new columns, 1,103 reachable, 14,667 native added blocks; 29,765 existing Cook-aware local home stance distances preserved and all 42 signed global route distances exact.

Mojang 1.21.1 native change packet codec: 11 chunks / 24 sections / 15,602 dry blocks. Combined changed-only codec from common f410 contains all 14 Cook plants and all 14,667 L1 additions, exactly 18 chunks / 37 sections / 25,975 blocks. Full global route verifier uses explicit cook_plants decoding; brown mushroom non-solid, podzol supporting solid.

Visual improvement is modest: matched old north approach no longer pure orange, actual sluice crossbeam and dry trace visible; observer still boxed in generic material banks and unfinished skyline. Visual HOLD. Native geometry, not approved hunt, ecology runtime, drops, inventory, or authenticated client. V1 and disjoint V1 composition are comparison evidence only.

```
python -B world-zero/moltres/split_weir_final_silt_verge_cook_v2.py PHYSICAL-COOK-V3.zip MASK.json.gz CATALOG.json CANDIDATE.zip Silt-CODEC.zip
python -B world-zero/qa/verify_split_weir_final_silt_verge_cook_v2.py PHYSICAL-COOK-V3.zip CANDIDATE.zip SIGNED-ROUTES.json --common F410-COMMON.zip --combined-codec ALL-CHANGED-CODEC.zip
python -B world-zero/qa/verify_anvil_with_minecraft.py ALL-CHANGED-CODEC.zip --server-jar SERVER.jar
```
