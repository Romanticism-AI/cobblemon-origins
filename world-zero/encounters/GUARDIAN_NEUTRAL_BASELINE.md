# Nine Guardian proposal comparisons (offline, not installed)

The pinned Cobblemon 1.8.4 class `CobblemonStatProvider#getStatForPokemon`
uses effective IV, species/form base stat, EV/4, level and effective Nature.
For **neutral Nature and zero EV only**, this report compares IV 0 and 31.
It excludes Shedinja's special HP formula and does not assign specimens,
moves, nature, direct damage, effects, buffs, or authority.

| Capstone proposal | HP, neutral EV 0 | Speed | Main lane index ×2 |
| --- | ---: | ---: | ---: |
| Whiteout Roost | 31–34 | 28–31 | 1,920–2,160 |
| Thunderhead Array | 36–39 | 19–22 | 2,880–3,240 |
| Ashen Crown | 34–37 | 13–16 | 3,120–3,480 |

The lane index is attack stat (physical/special as appropriate) × move base
power × its own-type bonus, doubled to avoid decimals. **It is not damage or
fight time.** It does not include defense, immunity/resistance, critical/roll,
terrain, ability, stamina, gear, party utility, or move selection.

- Whiteout needs a tempo review before an across-the-board buff: its lowest
  speed is already above the other capstones' highest, while its highest raw
  move lane is below their lowest. Validate initiative and counterplay
  independently from damage and completion.
- Moraine and Iceglass contain the only selected spread move, Powder Snow.
  Their ordinary solo/duo rooms should be tested separately in actual battle
  format. No automatic second-target damage or bonus is assumed by this report.
- Blackglass's low speed does not imply low pressure: its neutral main lane
  is already above either other L6 proposal. Compare physical and special
  defenders separately before any level/damage raise.
- Future authenticated baseline trial: record exact proposed moves/PP at full
  HP, no held item/status, actual stat vector, nature/ability, roster and
  native format. Establish first-action outcome, rounds completed and living
  participants before phase changes or rewards. Comparison alone is not proof
  of eligibility, readiness, boss selection or live balancing.

Reproduce with the exact Stage II catalog and jar:
```sh
python3 -B world-zero/encounters/guardian_neutral_baseline.py CATALOG.json COBBLEMON.jar
python3 -B world-zero/encounters/test_guardian_neutral_baseline.py CATALOG.json COBBLEMON.jar world-zero/encounters/milestones.json
```
