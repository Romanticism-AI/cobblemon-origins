# Canonical talent choices: private and opt-in

The existing reference registry allows four **independent** A/B selections.
Levels 2, 4, 7 and 10 gate their respective nodes. Picking A or B costs one
earned point and closes only that node. Earlier nodes are not prerequisites
for later ones in the approved registry. These choices are stored on the
canonical profile and do not attach any combat effect, class skill, item or
XP. Talent definitions with actual effects require a separate approved and
validated integration.

After canonical arrival and class are armed, a private operator can use
`function origins_canonical_talents:operator/arm`. An eligible Adventure
player can open the menu with `/trigger owtal_tree`. Available branch buttons
spend one point; locked, already-chosen and unaffordable nodes have no active
choice button. The server revalidates every requested choice, regardless of
the button. It verifies the active class and realm binding, the exact XP
range for the character level, each branch value and lock, and the invariant
`unspent points + spent nodes = level - 1`. The system uses no invented
points, alternate profile or ability fallback. Requests are cleared on
reload and disarm, never the choices or points. No respec or refund is added.

Compile without installing or launching Minecraft:

```sh
python world-zero/canonical_talent_tree.py /tmp/ORIGINS-Canonical-Talents-OFF.zip
python world-zero/test_canonical_talent_tree.py
```

The pack is off by default and requires the companion canonical Class pack.
No player session or combat is implied by offline parsing.
