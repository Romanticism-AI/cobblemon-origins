# Moraine Intake runtime
Place this directory alongside the exported systems datapack in world/datapacks.
Requires the composed Shelterwood/Moraine world, established overworld preset,
`#build owz_state = 2`, and the player's Articuno realm score `owz_realm = 1`.
Do not enable against the earlier sanctuary-only export: coordinates are valid
only once Shelterwood and the dungeon overlay exist.

Right-click the intake valve and gauge interaction hitboxes; attack the ice
construct from a raised ledge when the green exposure cue plays. The visible
packed-ice construct is a test encounter proxy, not a Cobblemon or final model.
Return is optional and never changes geometry. Native XP is placeholder
personal payout, once per persistent player score; no classes or boss items.
The attempt is per player and pauses outside the boss volume. Actions validate
dimension, realm, proximity and order; the gauge and return are interactions
with no physical gate. This does not implement party participation.

Validation: the official pinned 1.21.1 registry decoded the void preset, and
Brigadier parsed all 14 function files on a temporary audit archive containing
the preset and addon data. The audit does not validate advancement events or
simulate connected player interactions. Before enabling live, do right-click
drain/gauge, same-tick dual strike, three raised-ledge windows, off-ledge surge,
return, second-player XP isolation, and restart replay on the composed world.
