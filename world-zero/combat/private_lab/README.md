# Private class fixture, never auto-enabled

**Not the production class kit.** Five directions follow the historical base-role table (Warrior Guard, Rogue Cut, Hunter Shot, Mage Burst, Priest Sanctuary); Guardian Ward is only a fixture. Numbers, A/V, Mage's single-target pulse and Priest's self-only form are not offered as complete role mechanics. Existing Stage II Bond identities, effects and approval notes remain unchanged.

| Class ID | Fixture | Demonstrable intent |
|---:|---|---|
| 1 | Front Guard Drill | Short self mitigation and first visible tagged husk in short reach |
| 2 | Incision Drill | Short first-hit and self speed only after a target |
| 3 | Aim Drill | First-hit ray requires roughly 7–12 blocks; a nearer obstacle or dummy stops it |
| 4 | Burst Drill | Mid-range ray and first-hit feedback, not the live multi-target spell |
| 5 | Sanctuary Drill | Self regeneration. No fabricated party healing behavior |
| 6 | Ward Drill | Self absorption (fixture only). No taunt/aggro claim |

The ZIP has no spawn, teleport, world-edit, loot, progression or Bond handlers. Pack load is OFF by default. It reads `owzp_class` and `owzp_lv`; if those authorized progression/class-gate objectives aren't installed, bindings are unavailable. No silent fallback to realm or old class state. A real private test also needs World Zero built state, Articuno realm and the platform's landing protection score. After admission, cooldowns, ray counters and damage attribution are per player. The only damage selector is a nearby explicitly tagged vanilla husk. A 48×48 outer lab with actors restricted to its inset separates casts from any surrounding zone; no commands escape the current dimension.

## Operator acceptance, on the existing private instance only
Do not accept another EULA here. Do not preload the lab into a public or normal ORIGINS pack. Before arming confirm no other datapack/world uses these coordinates. Build the reserved empty void fixture under safe test procedures; default origin is 1200,120,1200, floor Y119, actors x1214–1234/z1214–1234, eligible target dummies must be manually tagged and contained inside the lab. Test import only if the current instance already has the legitimate class-gate and Articuno progression objectives. Arming is explicit console `function origins_class_lab:arm_private`; player command `/trigger owzca_use`. Disarm and remove the optional addon after the session. Never use arena commands to change real player profile scores.

Two enrolled test users A and B: give distinct class assignments through the approved private class gate; test immediate simultaneous trigger, ensure independent cooldowns and actor-only effect state. For offensive fixtures check unstaged husk, tagged dummy, intervening stone wall, distinct player aligned between caster and dummy, and rerouted input outside box/overworld. Neither user receives damage as an ability target and nobody heals the other by proximity. For protection checks set A into a real entry grace window and confirm A is refused while B can still cast; test level gate and reconnection. Log before/after health, statuses and cooldowns separately. This matrix is mandatory before claiming multiplayer execution, not performed by the offline parser.

```sh
python3 world-zero/combat/private_lab/test_class_action_lab.py
python3 world-zero/combat/private_lab/class_action_lab.py world-zero/combat/private_lab/private-fixture.json ORIGINS-PRIVATE-CLASS-LAB.zip
python3 world-zero/qa/verify_with_minecraft.py path/to/ORIGINS-World-Zero-1.21.1.zip --addon-pack ORIGINS-PRIVATE-CLASS-LAB.zip
```
