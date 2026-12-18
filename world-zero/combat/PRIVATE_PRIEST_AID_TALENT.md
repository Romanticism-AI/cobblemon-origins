# Priest level-4 private aid tradeoff (OFF)

This optional variant **replaces**, never co-installs with, the
existing private Stillwing priest-aid pack. Normal Arrival, Class and
Talents, the exact Stillwing court and the original consent gates still
apply. Outside the separately armed talent mode the original aid and
200-tick cooldown are unchanged. It does not register an extra class,
spend points, award XP, add Bond affinity or grant custody of drops.

| Earned canonical choice | Private effect |
|---|---|
| A: Shelter Aftercare | Standard successful aid, then two seconds of Resistance I on the same mutually consenting wounded recipient. Existing Resistance is not replaced. Caster cooldown remains 200 ticks. |
| B: Steady Hands | Standard successful aid; only the caster's recovery drops to 150 ticks. No Resistance. |

Both branches reuse the original unique-recipient native instant heal.
The extra effect never looks for a second recipient or changes anything
on missing, ambiguous or expired consent. Scratch
selection is cleared on reload/disarm and after each result or refusal.
Only valid live canonical level and talent ledgers are read. No ability
numbers or names are declared approved alpha balance.

Build with the exact historical Stillwing Arrival proof:

```sh
python3 world-zero/combat/private_priest_aid_talent.py \
  --proof CANONICAL_ARRIVAL_PROOF --output NEW_PACK
```

Seven original/new tests checked exact scope preservation, tradeoff
ordering, no added item or XP writes, wrong-provenance refusal, and
byte reproducibility. The actual Mojang 1.21.1 parser with canonical
dependencies read 2,096 functions, 95,318 command lines and zero
rejects. No world or player was loaded for this new talent proof.
