# ORIGINS — Alpha I integration

Integration branch only. Do not merge into the production branch as part of a lane. The world baseline is `330451eed80c089ab6596c76138bf4676716b802` ([build 49924475324](https://github.com/Romanticism-AI/cobblemon-origins/actions/runs/49924475324)); the design baseline is [Stage II v0.22](https://github.com/Romanticism-AI/cobblemon-origins/tree/db6e4a11bef54f02b3838dcfdd11be0cc6a56882/design/stage-ii). Neither baseline is a signed-off playable Alpha I.

## First integrated route

Begin on an empty profile. Explain class and type before asking the player to commit. Bind the root-stage Pidgey, hunt its normal habitat, craft and equip Windfeather Bow with sprite and held model, exercise player-executed Quick Attack, and follow a legible path into the early Articuno dungeon. A player should identify the entrance from ground level without a label or waypoint. Do not flatten a route to satisfy a reachability metric.

| Gate | Evidence required before marking passed |
| --- | --- |
| Roots/progression | Verify fresh and existing saves; no evolved binding or evolution shortcut; distinguish canonical registry coverage from actually routable roots; no unimplemented Guardian selection or unapproved level/talent changes. |
| Battle | Bound player executes the skill, respects geometry, per-player cooldown and protected locations; normal/elite/boss and two-player tests; the user's Pokémon is not the cast executor. |
| Loot/recipe | Eligible defeat grants a material once; correct recipe components and profession unlock; no double grant on re-trigger/reconnect; created stack carries the exact asset ID. |
| Art | Transparent readable icon, distinct held silhouette, authored UV and editable Blockbench source; no missing model or texture; inventory and first/third-person review. |
| World | Exact coordinates; goal reachable and recognizable from player eye height at distance; terrain/flooding regressions; approach and return traversable. |
| Distribution | On one SHA, generate server+resource+world packs, check the offline viewer, then boot the documented Minecraft/Fabric/Cobblemon versions and exercise a clean client plus a second connected player. |

## Lanes

- `work/origins-runtime`: root-only policy, player action and data migrations.
- `work/origins-runtime-qa`: truly independent validation when needed.
- `work/origins-signature-art`: editable models, sprite and texture inputs, render specimens.
- `work/origins-crafting`: loot-to-recipe-to-equipment path; prototype values marked as such.
- `work/origins-dungeon-slice`: mine approach and entrance with terrain-aware QA.

Do not mark a gate passed on a generated preview or unit test when the gate requires a real Minecraft client. Record the exact tested commit and test output separately from visual acceptance.
