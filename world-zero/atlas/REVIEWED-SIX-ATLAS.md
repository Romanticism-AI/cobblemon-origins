# Field Atlas · private six-region review
Unzip the complete export to one folder and open `index.html` in a browser.
No internet, server, or Minecraft client is needed. The field survey uses
north-up Minecraft X/Z, one pixel per exported top block, exact per-column
Y/material inspection, and transparent pixels wherever the export has no
surface. The NW relief colors are an original atlas palette, not textures.
Cave roofs may conceal underground floors. Map bounds are not a published
play area. All location markers come from the exact signed English waypoints.
The optional peer Frostpine inset is a separate Anvil render with its own
walked trail evidence, not an overlay that labels unverified routes.

```sh
python3 world-zero/atlas/reviewed_six.py --geometry EXACT_SIX_GEOMETRY_ZIP \
  --rehearsal EXACT_SIX_REHEARSAL_ZIP --frostpine-inset EXACT_PEER_FROSTPINE_PNG \
  --output NEW_FIELD_ATLAS.zip
```

The inset may be omitted. In `file://`, a data URL for the exact probe raster
keeps coordinate readback independent of browser local-file canvas policies.
Controls: pointer drag, wheel or +/−, Fit, focused arrow keys / Home, realm
filter and place search. The viewport also supports touch drag and its zoom
buttons. No application deployment, runtime, or in-game visual claim.
