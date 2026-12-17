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

## Level-10 branch acceptance in the private Vanilla rehearsal

```sh
bash world-zero/qa/gameplay/test_level_ten_talent.sh REHEARSAL.zip RECEIPT.json \
  PINNED_JAVA_1.21.1_SERVER.jar --accept-eula-for-this-fixture
```

A fresh unprivileged bot chooses Articuno and Hunter, earns Stillwing's
first service milestones and the reviewed Moraine/Iceglass survey, and
reaches level 10 at 45 XP. Test placement at surveyed waypoints is an
operator action, not proof of travel between them. Neither XP nor talent
points are initialized or edited by the operator. The bot opens the
canonical menu at Stillwing, selects level-10 B, and sees one point charged
(8 to 7). It then attempts level-10 A and repeats B: explicit refusals
must preserve both the earlier level-2 A choice and the remaining points.
Levels 4 and 7 stay available; they are not prerequisites.

A fresh client connection under the same disposable profile must see
level-10 B and seven remaining points in the actual menu and in the native
ledger. This proves selection cost, exclusivity, replay rejection and
reconnect persistence. It does not prove restart persistence, a combat
effect, authenticated Minecraft ownership, or Cobblemon gameplay.
