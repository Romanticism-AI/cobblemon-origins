# Stormlee Sanctuary: private weather-feather study

The original arrival eye looks north across the compact dry court. Stock
textures confirm the old altar reads as a dark crenellated pile; the actual
cyan weather band and copper still orient the player, but the bird itself
is indistinct. The broad shelter cuts across high silhouettes behind it.

This **optional**, non-default alternative hangs a serrated copper and
fired-ochre weather feather from the *existing* timber overhang, open
underneath and with no new posts or arch. The off-axis view near Rain
Gauge reads its downturned tip and scarred feather strips more strongly.
The horizontal arrival view shows the lower gold tip, but some upper
strips still sit high in frame. These are design-study observations, not
proof of a finished bird statue or subjective in-game art approval.

The isolated delta adds 33 full blocks with 17 existing contact points to
a single member, `r.1.0.mca`, of the exact ten-field geometry. The other
136 old chunk packets in that member match byte-for-byte, including all
Leegrass terrain. Every previous solid, the 5×5 spawn support plus four
clear levels, the precise reachable feet/distance map (17,749 cells),
service desks, original weather-altar focal marks and both Rainshoe exit
rays remain unchanged. No scripts, maps, pack defaults, protection, class
or realm state are added, and no live water is simulated. The official
offline anvil reader independently decoded the emitted region.

The matching two before/after Blender pairs reproduce the same signed
player-eye positions, camera and lighting. Faces use stock 1.21.1 texture
bytes under studio lighting, not an actual game framebuffer. At the
arrival stance the camera aims straight north horizontally; the side
stance has the same low look-up in both versions.

```sh
cd world-zero
PYTHONPATH=.:continental:qa:platform python continental/stormlee_weather_feather.py TEN_GEOMETRY NEW_OUT
blender -b -t 3 --python-exit-code 7 --python art/render_stormlee_weather_feather.py -- \
  TEN_GEOMETRY NEW_OUT/Stormlee-Weather-Feather-Private.zip OFFICIAL_CLIENT_BYTES NEW_VIEWS
```
