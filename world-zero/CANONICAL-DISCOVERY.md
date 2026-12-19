# Trail Journal

The terrain archive now supplies a real footing, floor material, and shortest
dry approach from its own sanctuary and from Threshold Archive for each of 21 destinations. That is three
sanctuaries, three starter hunt grounds, six wilderness fields, and nine dungeon
entries. The creative review ZIP contains `RECORRIDO.txt` for use with the F3
coordinates. These are positions on actual terrain; they are not a teleport
list or a claim of a playable dungeon.

The optional canonical discovery datapack is disabled after install and every
reload. In an approved private trial, after canonical arrival is armed, an
operator can use `/function origins_canonical_discovery:operator/arm` or
`/function origins_canonical_discovery:operator/disarm`. The player needs an
assigned realm, Adventure mode, and the Overworld; they may explore other
realms. Discovery requires proximity and the exact loaded floor with clear
standing space. It announces a location only the first time and keeps it in
`/trigger owdsc_journal`. The journal lists only discovered places. It grants
no XP, items, teleportation, hunt spawns, or dungeon authority.


### Expedition Brief
Open **Expedition Brief** from the Trail Journal, or use
`/trigger owdsc_journal set 2` after canonical discovery is enabled. It reads
the active class and supply desks, your realm, whether a tool was issued,
the real first-service stage, existing tool wear and the dungeon level
thresholds. It links to the owning menus and only shows the class and supply
buttons on the physically verified court. Checking a level requirement does
not give battle admission, credit, tools, materials, or XP.

The assembled private survey build also shows the character level, actual
earned XP, and the owner's reconnaissance tally after the starter service.
If the survey is armed, the brief links to the next exact checkpoint before
level 10. An inactive survey or a completed 7/7 route replaces that link
with the actual state. The link only opens the existing survey guide; the
brief never assigns a checkpoint, changes profile state, or records a win.


The Zapdos brief can display a locally recorded native Reedglass solo clear.
It reads the fixed completion tag only; it never sets a completion tag, uses
it for eligibility, or unlocks rewards, levels or exits. Authenticated native
battle validation remains separate from the survey log.

### Stormlee First Hunt Trail

On the same private trial with Discovery enabled, bind Zapdos and stand on
the Stormlee Sanctuary arrival pad. Open Trail Journal and choose **Stormlee
First Hunt Trail**, or enter `/trigger owdsc_journal set 4`. It opens only at
the real arrival pad on first use. Walk into the centre of each highlighted
checkpoint in order (use F3 for your feet position). Reopening the guide
shows your next stop, not a teleport. Arriving at a checkpoint only advances
the trail when its floor and two air blocks still match the authored map.

| Checkpoint | Feet (x, y, z) | Dry steps from last stop |
| --- | --- | ---: |
| Levee Desk | 678, 79, 301 | 17 |
| South Court Gate | 672, 76, 320 | 25 |
| Freight Road | 672, 78, 336 | 16 |
| Upper Freight Bend | 730, 74, 452 | 174 |
| Lower Freight Bend | 785, 72, 547 | 150 |
| Rushwater Junction | 893, 71, 617 | 186 |
| Rushwater Roadside | 919, 69, 615 | 28 |
| Rushwater Entrance | 919, 69, 614 | 1 |

This is one verified 597-step dry walking itinerary, not the shortest
uninterrupted path or a hunt unlock. It does not give XP, combat credit,
tools, items, spawns, or workshop access. Existing saves are not modified.

The pinned disposable vanilla rehearsal also walked all 597 edges from normal Stormlee arrival and the same 597 edges back, confirming all eight physical stops and journal stage 9 on the original home tile. There was no operator setup, recall, forced movement after admission, or change to ordinary XP/profile/inventory. Native movement receipt SHA-256: `4399b2e6eddeb0cdf8efc60a04f9c4125a64776337fd0fba9412b8acf3a31e83`. Not authenticated Cobblemon or live spawns.
To verify the route against the compiled native terrain:

```sh
ORIGINS_STORMLEE_TRAIL_REGION_ZIP=/path/to/Geometry.zip \
  python3 world-zero/test_stormlee_first_hunt.py
```
