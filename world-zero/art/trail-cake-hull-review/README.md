# Trail Cake and Squirtle Hull: paired inventory silhouettes

Non-installable hand-pixel studies. Trail Cake is an iced cut slice:
warm sponge and two layers sit below pale icing and a small berry
cluster. Squirtle Hull keeps a cream lip, scute panels and an open
front notch rather than a fully opaque rounded profile. The two work
as different silhouettes rather than two recolored brown pieces.

The baseline is the previous optional art source, not an observation
of the installed item. Actual-size review used a stock Java 1.21.1
inventory slot in private and a modeled dark slot. The exported plate
uses neutral approximations and exports no stock pixels. The old pair
shares 100 of 140 opaque union pixels; the two new silhouettes share
86 of 141. That difference measures mask overlap at the same placement,
not visual approval or item correctness.

An independent reviewer using the blinded literal-16px deck read new
Trail Cake as a small triangular layered dessert and the prior as a hot
sandwich/burger. New Squirtle Hull read as an oval hollow shell or cut
bone, with a stronger hollow than the prior shell/honeycomb reading.
The turtle species was not independently identified; keep Hull optional.

```sh
python3 world-zero/art/trail-cake-hull-review/export.py review-out
```

The exporter validates a connected opaque silhouette, one-pixel
transparent border, and the recorded paired silhouette counts. It writes
the art and offline preview only. No model route, carried art, item trait,
drop, recipe, server setting, or active client resource pack is modified.
