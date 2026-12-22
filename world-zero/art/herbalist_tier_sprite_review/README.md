# Stormkeeper → Rootweave Herbalist tool studies (OFF)

The source proof retains exactly two existing item identities:
Stormkeeper Shears, minecraft:shears 423230, Tier I, with
origins_realm_harvest realm:2/tier:1/tool:1b; and Rootweave Shears 423274,
the separate OFF Tier II owner-bound qualification, with
origins_herbalist_tier2 realm:2/tier:2/issued:1b and original owner.
Neither issuing path, durability nor held model is changed.

The earlier 16px Tier I had clear closed handles but the right blade read
as a loose diagonal hook. The new hand-drawn 16px variant keeps the two
finger holes and compact merged pivot with the two blade edges closer
together. The reference is actual stock shears (official 1.21.1 PNG and
generated item-model route), not a screenshot. Earlier 16px and 32px Tier II
drawings looked like an X; the new 16px and separately authored 32px
bypass shapes have one longer curved blade, shorter counter jaw and
open rootwood grips. The 16px Tier II may still read as curved pliers;
the 32px candidate better indicates secateurs in enlargement and native
32 pixels. The 16px projection of the 32px source is explicitly a
nearest-neighbor diagnostic, not a separately authored texture.
The separate hand-authored 16px remains available.

Retain earlier artwork and all model code. The new art is an alternative,
not a replacement: its curved tip needs a congruent future held model
review, and there is no authenticated client approval. The current
existing axe/pick studies were clearer in direct comparison and are not
redrawn just for turnover. The two tier shears deliberately retain
different grips, pale steel edge, brass pivot and distinct open/compact
forms. No copied vanilla pixels or stock art enter the review ZIP.

```sh
python world-zero/art/herbalist_tier_sprite_review/export.py \
  EXACT_JAVA_1_21_1_CLIENT.jar REVIEW.zip EXACT_COMPARISON.png ORIGINALS.png
ORIGINS_STOCK_CLIENT=EXACT_JAVA_1_21_1_CLIENT.jar \
  python world-zero/art/herbalist_tier_sprite_review/test_review.py -v
```

Exact source and old-comparator SHA pins, official Java 1.21.1 asset SHA,
three native connected JSON-drawn images, original-only archive, and three
focused tests including deterministic rebuild. No runtime selector, pack
metadata, item registry or gameplay activation. No server/EULA/client launch.
