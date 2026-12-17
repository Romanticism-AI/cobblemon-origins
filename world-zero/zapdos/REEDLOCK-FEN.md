# Reedlock Fen (Zapdos, levels 1–3)

This sandbox extends Stormlee Sanctuary and Tollreed Exchange across the east bank. The freight towpath and dry shelter keep heavy traffic clear of the lower willow and reed loop. One bridge crosses the active channel; the road then turns over a retaining embankment into Reedglass Sluice. The Blind Forebay is an inspection stop reached through the sluice, not a shortcut from outside.

Coordinates are local x/y/z and the Y value for destinations is the player's feet. Stormlee spawn (132,88,113); Tollreed seam (249,76,248); Towline Shed (257,76,286); Reedglass Sluice (215,73,365), inward west; Blind Forebay (167,73,365).

Build with the exact Stormlee JSON and dungeon source at `22b67a91f45a6a5441a1518de5675f042f3706a4`:

```sh
python3 world-zero/zapdos/reedlock_fen.py --stormlee Stormlee-Sanctuary.json \
  --dungeon path/to/reedglass_sluice.py --output Zapdos-Stormlee-to-Reedglass.json \
  --manifest Reedlock-Fen-Content.json
python3 world-zero/zapdos/test_reedlock_fen.py --stormlee Stormlee-Sanctuary.json \
  --world Zapdos-Stormlee-to-Reedglass.json
```

The tests cover original geometry preservation, authored route and player-height approach sight, permanent bridge support over active water, five real resource voxels, dry hunt cells, and a blocked-inlet check for the Forebay. There is no live world insertion, faction activation, mob spawning, resource harvesting, encounter runtime activation, or Minecraft client/server validation in this branch.
