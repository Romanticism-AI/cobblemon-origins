# Lockbank V6 private review: paired dungeon stations

An exact V5-to-V6 replacement of the canonical room-authority peer, not a
new loader, save, server, entitlement or native party issuer. The base has
20 review packs. The builder pins V5, core, canonical room manifest, old room
authority and every peer digest. It regenerates the standard room variant
(without adding Blackglass Balance), checks that all 36 paired commands add
only the independent partner station radius, and refuses all unapproved
changes. The other 19 ZIPs, inner room resources, geometry and prior V5
metadata remain exact. The standard's actual Iceglass observation pack is
unchanged. This artifact stays OFF and must not be installed.

All 20 original-format addon packs plus the pinned core are statically
inspected, including exact Cobblemon Field Signs. For a separately labeled
Vanilla command parser run only, use the prior pinned no-hooks Field Signs
registry substitute. This does not exercise authentic Cobblemon behavior.

```sh
python3 -B world-zero/qa/build_integrated_paired_stations_review.py \
  LOCKBANK-V5-DO-NOT-INSTALL.zip Starter-Placement-Manifest.json \
  ORIGINS-World-Zero-1.21.1.zip LOCKBANK-V6-DO-NOT-INSTALL.zip
```
