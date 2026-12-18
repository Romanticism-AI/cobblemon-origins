# Kettlecut Reach: a private Articuno midgame spur

The dry glacial wash sits inside the bend of the existing Hangingwater Shelves climb from **Moraine Intake** to **Iceglass Relay**. It is not another starter basin and doesn't replace either dungeon or the original climb. A lower trail follows clay deposition and spruce shelter up an old dry channel; the upper route follows the calcite shoulder and snow rim. Neither route crosses the other after the fork. The **Runoff Gauge** is a low dry masonry spill sill with paired calcite graduations on its visible face, not a door or a water simulator. A two-step spur from the channel gives a grounded inspection position.

- Older campaign witnesses: `(-2000,104,-1298)` and `(-1962,117,-1451)`, samples 378 and 793 of the preserved authored Hangingwater route. The signed connections from those points to the exact existing terrain shoulders are 22 and 19 cardinal dry steps respectively.
- New route: 26 steps from the Moraine-side shoulder to the fork; 219 lower or 287 upper steps to the far fork; 21 back to the Iceglass-side shoulder.
- Placement: only `r.-4.-3.mca`, exact reviewed-six host. Separate Slatewake `r.-4.-2.mca` is never an output. Every older occupied column and block stays intact. Three chunks already used by the old world's fringe contain new adjacent columns and are re-encoded; 172 old chunks retain identical packets. Four exact new columns share cardinal edges with old terrain near the two shoulders.
- Review: Python independently decodes emitted blocks, verifies deterministic geometry and all signed feet/headroom; Mojang's offline decoder independently opens the native region. This is not a player traversal, graphic-client review, release, or automatic install. No mobs, ore nodes, progression, world interaction, or rewards are added.

Build from the exact reviewed-six archive and reviewed continental masks using `PYTHONPATH=continental:qa:platform python3 continental/kettlecut_reach.py HOST MASKS NEW_OUTPUT_DIR` from `world-zero`. The native Anvil audit ZIP is printable to the existing offline Mojang validation tool.

### First isolated Vanilla attempt (not a traversal pass)

The exact compatibility archive started and the ordinary bot genuinely selected
Articuno and Hunter at level 1. The first native walk did not begin: the
pre-walk assertion wrongly required both canonical admission gates to be zero
although real onboarding deliberately holds them at one while the tester is
online. Every optional room, survey, and progression gate was zero. The
official `entry/stop` refuses while any player remains connected.

The corrected native verifier demands exactly the authorized canonical
`1/1` values and optional `0/0/0` both before and after movement; at logout,
the common runner still demands canonical `0/0`. Nothing was moved,
teleported to the local start, or viewed on the failed V1. Its server saved
all dimensions and exited cleanly. V1 receipt SHA-256:
`f72a9dfcb7d883aba6814af67f59085c65e71b962efb026d8633b5acc774c241`.
