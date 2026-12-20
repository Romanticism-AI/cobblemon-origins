# Rhyolite Saddle — Moltres detached-bank review

A native grade over the existing break north of the Blackglass–Clinker
campaign segment, far from the Ashen Crown gate. Uses the exact west
Rhyolite Rim terrace already present in the three-realm detached audit.
The course has five side-by-side nine-edge lanes (including both old
and substrate bank stances), four transverse connections at each
cross section, and lower broken shoulders. Nothing was carved from
occupied terrain; 52 entirely empty columns received 677 new blocks.

From the existing bank at (-667, 141, 2262), the dry top-surface model
reaches the terrace bank at (-667, 145, 2253) in nine reversible steps.
A 64-edge continuation reaches (-641, 129, 2224), with 1,392 local
top stances reachable on the new side within the independently decoded
window. The remaining 54 region bytes are unchanged. No scripted block
collision, battle, boss, reward, XP or access policy changes.

```sh
python3 -B world-zero/continental/rhyolite_saddle.py LATE_V1.zip MATCHED_SUBSTRATES.zip \
  EXACT_55_REGION_UNION.zip Continental-Masks.json.gz LOCAL_REVIEW.zip \
  FULL_REVIEW_DO_NOT_INSTALL.zip
python3 -B world-zero/continental/test_rhyolite_saddle.py LATE_V1.zip \
  EXACT_55_REGION_UNION.zip Continental-Masks.json.gz LOCAL_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py FULL_REVIEW_DO_NOT_INSTALL.zip \
  --server-jar MOJANG_1_21_1_JAR
blender -b --python-exit-code 1 --python world-zero/art/render_rhyolite_saddle.py -- \
  EXACT_55_REGION_UNION.zip LOCAL_REVIEW.zip OFFICIAL_CLIENT_JAR STOCK_REVIEW_DIR
```

Stock-textured Blender views show a passable rocker instead of the
detached wall and gap. They also show unfinished nearby raw terrace edges;
keep off pending visual and campaign approval. These are not native client
screenshots or a live traversal. The 55-region comparison is geometry-only
and not a save or installation package.
