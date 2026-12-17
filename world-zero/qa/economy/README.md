# Starter repair loops

Run the offline audit against a generated, unmodified canonical rehearsal:

```sh
python3 world-zero/qa/economy/starter_loop_audit.py PATH/ORIGINS-Private-Rehearsal.zip
```

The audit checks the compiled node, tool issuance, repair and order commands
against the recipe registry. It models completed harvests with inventory room
and eligible private gates enabled. Values are deterministic commands, not
rates, client timing, route travel time, market prices or simulated combat.

| Realm | Raw per repair | Uses per completed harvest | Basic repair | Net uses from its ingredients only | Shared cooldown |
|---|---:|---:|---:|---:|---:|
| Articuno | 2 Frostpine Timber | 3 | 9 | +3 | 600 ticks |
| Zapdos | 2 Stormfern Fiber | 3 | 8 | +2 | 500 ticks |
| Moltres | 3 Blackglass Copper (2 to Rivet + 1 in Fitting) | 3 | 10 | +1 | 700 ticks |

Issuance is 12 uses once per account. No partial repair: the entire value has
to fit under the 12-use cap. Earliest Q1 maintenance uses a 3-harvest loop in
Articuno, a repeating 3/3/2-harvest loop in Zapdos and 4/3/3 in Moltres.
The first paid service in Moltres requires four completed harvests to consume
enough wear even though the fitting itself needs only three ore. Stocks for
routine maintenance must be kept aside. Q2/Q3 are not modeled as random: the
hit window chooses quality and workshop thresholds are completed crafts
(1 for Q2, 3 for Q3), not character XP. Harvest, craft and routine repair
give no character XP; separately opted-in first-service milestones do.

Each realm has three shared nodes. Two players starting with empty pockets
need 4/4/6 raw units, so in one sweep at least 1/1/3 nodes must regenerate
before both can even craft Q1 parts. The first-hit reservation renews for
100 ticks; a competing hit on a reserved node gives no resource. Frostpine
and Stormfern pay one use on each accepted cut even if the worker abandons
the reservation before the third hit; Blackglass charges at delivery. This
does not show that renewals can be acquired fairly by two players, and
reserving a paid repair part is not a substitute for native contention QA.

**Observed recipe trap and narrow guard.** At Stormlee, three completed
harvests can leave 3 Fiber and 3 uses. Combine 2 Fiber into a Wrap, then that
Wrap plus the last Fiber into a Poultice. The sole remaining successful cut
leaves 1 Fiber and 0 uses. The next Wrap requires 2 Fiber, the Poultice is
not a repair part, and issuance cannot refill that account. The canonical
Poultice guard now refuses the order before producing output or spending
materials if it would consume the last usable Wrap and even the maximum
remaining harvests plus retained authentic Fiber could not fund a replacement.
It does not change recipes, prices, quality, yield, other recipes or workshop
progress. The JSON separately identifies whether the audited rehearsal pack
contains the guard; the softlock trace represents the unguarded commands.

### Private candidate for interrupted Tier-I work

The numbers above still describe the stock pack. In that pack, five expired
two-hit reservations can leave an Articuno or Zapdos player with 2 uses
and no authentic ingredient, too few for a completed extraction and no
way to pay the ordinary repair. See
[the separate opt-in alternative](../../GATHERING-DEFERRED-WEAR.md).
Its native test kept all 12 uses after five expired reservations and did
not charge or deplete a node when output delivery failed. A real successful
extraction still consumes exactly 3 uses and gives exactly 1 item. The
private alternative preserves existing loot and workshop amounts. It is
not combined with the separate gathering-practice test or shipped as stock.
