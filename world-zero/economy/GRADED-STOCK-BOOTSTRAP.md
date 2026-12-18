# Exact graded starter stock and paid bootstrap

This extends the material-sink audit with compiled Q1/Q2/Q3 production,
fresh-bench paid prerequisites, exact optional Cook/Alchemist uses and
bounded whole-item bootstrap. All packs remain OFF.

- Ordinary Articuno Frostiron Brace costs one same-grade Timber and
  Frostiron Ingot; Tier II is required separately. Zapdos buys a Wrap
  for two Fiber, and a Poultice for one Wrap plus one Fiber. Moltres buys
  a Rivet for two Copper, and a Fitting for one Rivet plus one Copper.
  Zapdos and Moltres use the least qualifying grade first; a Q1 order
  can spend higher-grade raw inputs, not duplicate them. Each grade is
  one output. Q2/Q3 respectively require one/three genuine earlier
  orders in their own profession. A fresh Q3 Fitting or Poultice path
  consumes nine units at Q1-or-better and three Q3, including paid
  mastery and the Q3 intermediate. That is a grade-minimum whole-stock
  witness, not a viable optimal route from naked spawn.
- Paid private Cook uses exactly two authentic Q1 River Pith for one
  Cake and one Cake for 10-second native Water Breathing, with 900-tick
  cooldown. No default Fishing route is inferred. Canonical Alchemist
  uses one Q1/Q2/Q3 Poultice for 3/4/5 seconds of Speed. Exact separate
  Split Gauge uses one Q2/Q3 for 12/16 seconds of Slow Falling and
  preserves a usable Q1 repair reserve, with 800-tick cooldown.
- With 12 issued uses, three uses per full cut and no interrupted work,
  one initial issue can physically support four full cuts. Over 24
  modeled paid Q1 repairs from genuinely gathered supplies, Articuno
  makes 73 Timber and pays 48; Zapdos makes 65 Fiber and pays 48;
  Moltres makes 80 Copper and pays 72. From 0, 1 or 2 uses with empty
  stock there is no independent cut or repair. Surplus is sustainable
  only with renewed source nodes and work. Repair never outputs raw
  material; every recipe debits stock; no authored Gold tender.
  These are finite uninterrupted model traces, not rates, balance,
  speedrun routes, or immunity from interruption shortages.

## Independently pinned Moltres candidate

An Artisan can intentionally craft an authentic high Fitting at a one- or
two-use remainder. The verified canonical rules require zero for +12 but
a whole Blackglass cut costs three, so the last Rivet/Copper can be locked
in an unusable Fitting. The OFF alternative retains the original zero
path and allows a one-shot residual recovery **only** at the reviewed
Emberwell workshop: exact Q2/Q3 in offhand, genuine issued Ashford Pick
in main hand, original eligible ordinary Moltres profile/gates, one
confirmed debit, and set exactly 12. No new wear currency, item, upgrade,
craft, practice, swap, ore or mint. Q1 and all craft bytecode unchanged.
A healthy tool, missing/negative wear, wrong item/grade/class/court, off
gate or failed debit cannot use the new branch. There is no repeat at 12.

Inputs and reproduction:

    python economy/audit_graded_bootstrap.py EXACT_EVIDENCE_ROOT EXACT_COOK_ZIP EXACT_GAUGE_ZIP
    python moltres/private_residual_fitting.py EXACT_264116_WORKSHOP FRESH_OFF_OUTPUT

Tests use ORIGINS_EXACT_WORKSHOP, ORIGINS_EVIDENCE_ROOT, ORIGINS_COOK and
ORIGINS_GAUGE. The numerical model relies on authored output quantity,
not unverified probability. Official Java 1.21.1 parser verified 1,036
functions / 12,924 lines with zero rejects across the candidate and
dependencies. No install, game JVM or production scope was used.
