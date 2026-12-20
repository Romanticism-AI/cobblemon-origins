# A usable Stormkeeper reserve after a Poultice order (OFF)

The exact V7 guard counts all Wrap grades as interchangeable after
debit. At two remaining uses, one genuine Q1 Wrap plus one genuine Q3
Wrap and exactly one Q1 Fiber passes the guard for a Q1 Poultice. Its real
lowest-grade debit then takes the only usable Q1 Wrap and the Fiber.
Q3 restores 12 and cannot be applied to two remaining uses. A full cut
requires three, so the remaining Q3 cannot save the player. Both the
V7 repair function and the starting service enforce the full cap;
this is reproduced against the actual previous guard, not an assumed
price model or a played native reproduction.

The optional successor checks all three grades twice: read-only quote
and immediately before paid placement reservation. It projects exactly
one lowest eligible Wrap and one lowest eligible Fiber consumed
(the original charge order, validated per recipe). It then admits
a remaining Wrap only if its full +8/+10/+12 can actually fit now or
after the remaining native full cuts. A stored or earnable two-Fiber
path to Q1 is the other permitted route. Whole-cut prospective Fiber
and wear reduction count only with the exact ordinary issued shears
in current inventory; otherwise no imaginary future cuts are counted.
For a legal paid shape the guard writes no inventory, prices, role,
grade, rank, recipe, wear, tool, output or XP. No refund, mint, or new
fallback is introduced.

Examples: with two uses, a remaining Q2 Wrap fits and a Q3 does not.
With six uses and the ordinary shears, two full cuts can reach zero and
make a previously unusable Q3 usable. With five uses and one remaining
Fiber, one possible actual cut can make a Q1 Wrap; without the shears
that one unit is insufficient. These use a theoretical complete-cut
budget, not an assertion about demand, player access to public
renewable stock, or lost-tool recovery.

Only six existing inspect/pay guard calls and the Workshop load
objective declaration change, with isolated projection helpers.
The same exact Shore Cook is rebound to the new Workshop through two
verification metadata fields; no Cook function, output or commands
change. The historical V7 composition and both exact Stormfern/Windfold
stock and in-field repair providers remain untouched.

```sh
PYTHONPATH=world-zero:world-zero/economy python3 -B world-zero/economy/stormfern_usable_repair_reserve.py \
  --workshop EXACT_V7_WORKSHOP --stormfern EXACT_V7_STORMFERN --shore EXACT_V7_SHORE \
  --out-workshop NEW_OFF_WORKSHOP --out-shore NEW_OFF_SHORE
ORIGINS_USABLE_STORMFERN_PACKS=EXACT_V7_PACKS PYTHONPATH=world-zero:world-zero/economy \
  python3 -B world-zero/economy/test_stormfern_usable_repair_reserve.py
```

Exact OFF successor Workshop SHA-256:
`75cd0c64644de79fa84bc9fe9487f9ef519c34d93f49b495dafe6790ad1eb016`.
Exact Shore peer SHA-256:
`75953b082928e9a742c781d2f3c2667530083017d117b36649712ac7c6792b45`.
Four regressions include 4,992 small emitted scenarios checked against
an independent full-cut repair model. The official Minecraft 1.21.1
parser accepted the otherwise exact V7 composition: 5,222 functions,
311,441 lines, 23,863 checked references, zero rejected. Field Signs
used its parser-only shim; no game, inventory payment or activation.
