# Sootcap cultivation and Moltres Cook (OFF)

New **candidate** edible harvest, not an existing native issuer, fishing
catch, or mob drop. One proposed Sootcap cluster uses two empty cells
along the sheltered basalt/blackstone flank of Ember Scrape. The mushroom
is at (−1015,87,631), on added podzol, worked from exact dry stance
(−1014,87,631). The only substances placed are podzol and brown
mushroom. The source read used exact native Anvil packets in both signed
region slices and independently matched the authored job. The existing
regroup ledge is seven dry steps away; the east and west road joins are
56 and 41. All 49 measured directed path distances among the seven old
and proposed waypoints are unchanged, and the plant footprint avoids the
signed trail buffers. It is an outdoor sheltered flank, not a cave, lava
route, or claim that the visual was reviewed by a player.

A qualified grounded Moltres player reserves the one shared node with an
empty-hand strike. A successful harvest takes three taps. Two exact
7–11-tick spark windows produce Q3, one Q2, none Q1; elapsed delays shorter
than five ticks do not advance. The short shared lease is 96 ticks and
stock regenerates 840 server ticks after actual successful insertion.
Unfinished leases reset on load, but the stock countdown does not.
Another player, a changed reconnect session, duplicate nearby marker,
stale attack, blocked shape, or full inventory cannot complete that
owner's work. No pick, tool wear, Stormfern, Copper, Cistern Fitting,
Meltwater Pith, or repair charges are involved.

At the exact Emberwell workshop, a player with their own authentic
harvest may spend **three Sootcaps of one grade** for one Cinder Cap
Crumble. It has genuine finite native food components and is eaten only
when hungry. Q1/Q2/Q3 have native nutrition 1/2/3 and saturation
1.0/1.2/1.4, with 2.4 seconds eating time. Thus this deliberately
slow, saturation-focused food differs from the lighter fast Zapdos
ration without magical buffs, immunity, gold, or item return.
The raw nether-sprouts carrier cannot substitute vanilla mushroom
ingredients. Actual concrete inventory delivery earns 8/10/12 Cook XP
plus +8 once, if the shared Cook XP gate is armed, and one local practice
up to 3. No practice, XP, or product on a failed debit/placement.
No guessed recovery or automatic refund. At one uninterrupted 840-tick
share, three successful matching-grade collections represent 126 seconds
of steady-state stock regeneration before travel or competitors.

The independent gate resets OFF. Operator placement requires the world
empty, exact loaded air/support and no occupancy. No automatic placement,
server or client launch, playtest, production issuer, or in-game food
consumption occurred. The original V5 workshops and Shore Cook remain
byte-identical. This package can coexist with the separate Zapdos
Siltbud trial, using the same global Cook XP curve but distinct local
objectives, stock, mechanics and identities.

```sh
export PYTHONPATH=world-zero:world-zero/platform:world-zero/continental:world-zero/economy
python3 -B world-zero/economy/ember_scrape_sootcap_cook.py --root EXACT_TERRAIN_EVIDENCE \
  --geometry EXACT_AUTHORED_HABITAT --workshop EXACT_V5_WORKSHOP \
  --shore EXACT_V5_SHORE_COOK --out NEW_OFF_ZIP
ORIGINS_SOOTCAP_ROOT=EXACT_TERRAIN_EVIDENCE ORIGINS_SOOTCAP_GEOMETRY=EXACT_AUTHORED_HABITAT \
  ORIGINS_SOOTCAP_PACKS=EXACT_V5_PACKS python3 -B world-zero/economy/test_ember_scrape_sootcap_cook.py
```

Exact archive SHA-256:
`32c5fdc6cfa660bdfa5cd84c0b1f81c7e87123f021ad119fdd742a3167531255`.
Four native-geometry/emitted-command test groups passed. The official
1.21.1 Java parser accepted **both** Cook candidates plus exact V5 packs
(5,205 functions, 312,043 lines, 23,805 references, zero rejects);
only Field Signs used its parser-only substitute.
