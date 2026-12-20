# Optional paid Shore Cook profession XP (OFF)

This replacement companion uses the **existing botanical Shore Pith** producer
and **existing Q1 Meltwater Trail Cake** order. It does not grant Pith, give a
Cake, change the output, add a harvest source or activate Fishing. It accepts
only the reviewed native predecessor practice pack `46d063a3…` or the
later field provision pack `df6859b9…`, together with the exact optional
Workshop Craft XP pack `bdaf94c8…`. Replace the previous Shore pack; do not
stack them. Replace the stock Workshop pack with its own XP companion if
testing the intended composition. Neither is installed here.

Player-facing progress is a separate global Cook Lv1–10, using the established
craft curve 0, 16, 40, 80, 132, 196, 272, 360, 460, 576. A successful paid
Q1 order awards 8 Cook XP. The first accepted Cake order under this option adds
one extra 8 XP and reaches level 2. This is global to the recipe, not local to
the realm, reset on reload, or inferred from the old capped practice tally.
There is no historic backfill, XP from eating or spending Cake at the field
provision, or grade/workshop/talent/character unlock. Existing local practice
remains independently capped at three and still gates the optional field sink;
paying for order four can advance Cook XP without altering that old cap.

The new award hook is placed after the source chose a genuinely empty
delivery slot, delivered exactly one authentic Cake, succeeded at clearing
exactly two authentic Q1 Pith and passed the existing rollback branch and
local practice step. It consumes a one-shot internal request before any
current gate check. It rechecks the living issued private Cook court, exact
successful output/payment receipts, overworld, realm, positive current order,
and global Workshop XP gate. No public trigger can call the award directly.
Invalid thresholds/bonus state, off-scope checks, reload and absent provider
never create a compensating XP grant: a genuinely paid order while XP is
disabled is still an ordinary Cake order, with no later credit. Synchronous
datapack commands are not crash-atomic custody/outbox storage.

Build only from exact inputs:
```sh
python3 -B world-zero/crafting_profession_levels.py EXACT_STOCK_WORKSHOP WORKSHOP_XP.zip
python3 -B world-zero/continental/shore_cook_profession_xp.py \
  --shore EXACT_PREVIOUS_SHORE_COOK_ZIP --workshop-xp WORKSHOP_XP.zip --out NEW_COOK_XP_OFF.zip
ORIGINS_WORKSHOP_CRAFT_XP=WORKSHOP_XP.zip \
ORIGINS_HISTORICAL_SHORE_COOK=EXACT_PREVIOUS_SHORE_COOK_ZIP \
  python3 -B world-zero/continental/test_shore_cook_profession_xp.py -v
```

Historical scripts and exact earlier archive pins are unchanged. Reproduce the
previous packs by rebuilding sealed 865e using
`world-zero/qa/history/rebuild_865e.sh`, then running the unchanged chain
`shore_pith_trial.py`, `shore_cook_practice.py`, and (if desired)
`shore_cook_field_provision.py`. Verify the expected hashes before qualification.
The earlier Vanilla proof establishes the prior Pith/Cake transaction and
field sink, not a new Cook XP session. Pure tests use original order functions
emitted by a geometry-unqualified fixture and verify fail-closed archive pins.
Do not use that fixture as terrain evidence, a deployable archive, or
authorization for a native test. No live server, native XP receipt, EULA
change or deployment is part of this candidate.

## Exact offline evidence

The recovered historical 865e archive matched byte-for-byte. Its immutable
producers consumed the already retained 7d97418d… geometry (byte-identical to
the original), and the new dry assembly matched `865e134a…` after Mojang's
metadata check. The untouched Shore regeneration then reproduced all three
predecessors: plant/recipe `ef3478f8…`, paid practice `46d063a3…`, and
field provision `df6859b9…`. Six tests passed without skips for each optional
XP replacement, including independent repeat builds with exact input bytes.
With the exact current runtime stock Workshop replaced by its optional XP
variant, and using the usual Field Signs syntax-only substitute, the exact
field Cook XP variant passed the official 1.21.1 parser: 5,076 functions,
308,780 lines, 23,607 static references, zero rejects. This proves source
composition only, not an in-game Cook XP receipt.

- Practice Cook XP OFF: `7e2fd4cb2ed78ccfb1fac4d40bfce67698bb8c53677c8ba4445692d74fec8542`
- Field Cook XP OFF: `1c5a7d43dd10960ac54e738058c45456f5483c97cea41791a12ec54b1f0092d9`

The exact scoped-workshop XP companion is also recognized when its entire
ZIP hash and curve/default-OFF semantics match. It creates a separate
historical field Cook replacement SHA
a9364af724896cd06fd17014bc50ac474d91eda48af79ba64b941599361b6e70.
The original practice/field variants above remain intact. The scoped
peer is included in the integrated candidate's complete syntax review,
not a live authorized Cook receipt.
