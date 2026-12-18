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

## Three expansions edition
The optional expansion mode substitutes only the independently pinned
Rimefold Basin, Splitreed Backwater and Kilnward Fumarole Basin regions into
the atlas raster. Select an English marker to see both authored trail traces.
The atlas totals 683,332 saved columns, including 29,337 new ones. Measured
reserved-realm columns are 204,744 Articuno, 220,136 Zapdos and 240,506 Moltres;
17,946 more are outside the realm reservations. The largest authored footprint
is 1.175 times the smallest. Each is only a small fraction of its modeled
reservation, not a measure of reachable or completed playable area.

Add `--expansion RIMEFOLD_ZIP SPLITREED_ZIP KILNWARD_ZIP` and
`--realm-mask EXACT_CONTINENTAL_MASK.json.gz` to the base command. The exact
dry candidate packs replace no runtime data. Coastline/space absent from the
saved export stays unfilled. No visual client, ecology or production
release is implied by the interactive terrain edition.

Extract the resulting ZIP to a fresh folder. With the Chromium binary
available, run
`node world-zero/atlas/test_expansion_browser.mjs EXTRACTED_ATLAS [PREVIEW.png]`.
Set `ORIGINS_CHROMIUM` to the exact local executable if it is not on PATH.
The probe loads the index via `file://` with HTTP(S) blocked, checks all three
new markers and the mobile realm filter, and verifies exact footprint totals.
