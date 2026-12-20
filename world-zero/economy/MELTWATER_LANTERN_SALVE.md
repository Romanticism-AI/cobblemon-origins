# Articuno Meltwater Lantern Salve (OFF)

The exact profession graph has a personal River Pith shore-plant source
in Articuno, not a Fishing ingredient issuer in Zapdos or Moltres.
Neither realm gets a made-up catch, fish dish, or Cook XP from this
change. Zapdos already has its Reedlock Poultice Alchemist loop; this
separate paid candidate adds local Alchemist practice in Articuno.

At the existing signed Stillwing court, a grounded Articuno player with
a personal shore-plant observation may prepare one Meltwater Lantern
Salve paper packet. It takes **one exact Q1 River Pith and one exact Q1
Frostpine Timber**, but demands three revealed Pith and three Timber
before the order. After exact payment, at least two authentic Q1 Pith
stay for a Meltwater Trail Cake and at least two authentic Timber of
any grade stay for the normal repair kit. That is a craft-time
reserve, not an attempt to suspend later voluntary spending. No stock
is produced by crafting or by applying the salve. No raw materials
come from consuming a salve.

The packet can be consumed only from offhand on one of the two exact
grounded dry banks of the independent live-geometry shore trial:
18 seconds of Night Vision, then no repeat until 1,200 online ticks
have elapsed. It does not overwrite an active Night Vision effect,
heal, improve loot, grant Water Breathing, affect fishing, or
open a dungeon/recipe/class. Expired or pre-reconnect clicks cannot
apply it. No ordinary glass bottle can be filled accidentally here.
Six global Alchemist XP from verified paid delivery (12 on the first
if the existing XP lane is enabled) and at most three paid local
practice are awarded. Applying never awards XP. The operator gate
defaults off on every load.

An empty main slot is reserved before debits; a short debit or failed
delivery never produces output or XP. No automatic refund or
crash-atomicity is claimed. No original Cook, Workshop, or gatherer
member is changed. Current review archives do not activate actual
wet shore plants or authorize the player/world; the existing signed
OFF dependency remains required.

Rebuild:

```sh
PYTHONPATH=world-zero:world-zero/continental:world-zero/economy \
  python3 -B world-zero/economy/meltwater_lantern_salve.py --workshop EXACT_V5_WORKSHOP \
  --shore EXACT_V5_COOK --frostpine EXACT_V5_FROSTPINE --out NEW_OFF_ZIP
ORIGINS_LANTERN_SALVE_PACKS=EXACT_V5_PACKS \
  PYTHONPATH=world-zero:world-zero/continental:world-zero/economy \
  python3 -B world-zero/economy/test_meltwater_lantern_salve.py
```

Exact output SHA-256:
`700f1d386ef8d321af3bd47e338f860db018c92bbbb04a489e7144804cb51ae3`.
Four emitted-function test groups passed: exact pack composition,
payment and one-shot XP, both material reserves, and scoped consumption
including stale inputs and reconnect. The exact V5 Cook and Workshop
packs remained in the parser set; the Field Signs command shim was
parser-only. No live player, effect, mining, catch or native server
test is claimed.
