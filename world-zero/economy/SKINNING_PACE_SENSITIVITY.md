# Skinning pace: modeled alpha candidates, never an activation

The pinned Marsh Hide row is 75% common. No real Croagunk encounter cadence,
player completion rate or active paid craft throughput has been measured.
This audit varies **eligible victories** (not attacks, starts, or raw spawns),
drop rates and constrained paid-batch throughput as explicit independent
hypotheses. Comparing a fully supplied station or uninterrupted gatherer to a
transit/combat/drop/repairs loop is not an in-game benchmark.

## Candidate lane

Keep the original legacy_v1 at 8 XP per confirmed craft and 16 on first.
For a **new, empty explicitly opted-in private ledger**, recommend testing
local_alpha_low_cadence_v2: **64** XP per subsequent paid Q1 wrap, and
**32** on the first batch (24 introductory XP + 8 one-time discovery,
reaches Lv2 rather than Lv4). This reaches 576 XP in ten paid recipes. It
keeps the existing 16/40/80/132/196/272/360/460/576 threshold ladder. A faster
native hunt economy can instead evaluate the separate named 48 and 24 repeat
lanes, both with the same bounded intro. No default switches and no native
rate is selected automatically from observed combat. Unknown lane names,
retained-definition mismatch, or existing v1 pending/paid progression prevent
a rate switch. No prior receipt is reinterpreted or backfilled.

At the canonical 75% drop chance, expected hunt-only hours below assume
eligible wins evenly at the specified rate. P90 is the smallest whole
eligible-victory count by which at least 90% of modeled players have enough
common hides (fixed wins/time and independent Bernoulli drops). It is not the
90th percentile of real player time.

| Lane | Paid batches | 6 wins/h | 12 wins/h | 24 wins/h | 48 wins/h | P90 wins |
|---|---:|---:|---:|---:|---:|---:|
| Legacy 8 repeats | 71 | 15.78 h | 7.89 h | 3.94 h | 1.97 h | 102 |
| Proposed low cadence 64 | 10 | 2.22 h | 1.11 h | 33.3 min | 16.7 min | 16 |
| Alternate mid cadence 48 | 13 | 2.89 h | 1.44 h | 43.3 min | 21.7 min | 21 |
| Alternate high cadence 24 | 24 | 5.33 h | 2.67 h | 1.33 h | 40 min | 36 |

The low-cadence recommendation still takes 2.67 h at the modeled hunt-only
P90 with 6 eligible wins/h; this is not equivalent to 20-minute gathering
or 20–30-minute raw-saturated craft references. At 24 wins/h and 12 **ready
paid batches/h**, even ideal full overlap floors the mean at **50 min**
instead of 33.3; an explicitly serial scenario is about 83.3 min. At 48
wins/h with 30 ready batches/h, the ideal time floor is **20 min**.
At 48 wins/h but only 4 ready batches/h, it is **2.5 h**. These scenarios
are deliberately not measured capacity or upper bounds. At 6 wins/h, varying
the 10-batch lane's common chance to 50% or 90% independently moves expected
hunt-only time to 3.33 h or 1.85 h. The report carries all 144 combinations
(4 lanes × 3 probabilities × 4 win rates × 3 ready-batch rates).

How modeled: earning enough successes for N required crafts has mean
N / drop probability eligible victories; P90 solves the exact binomial tail
for the minimum qualifying integer victory count. Dividing by the hypothetical
wins/h converts counts to hunt hours. Paid-batch supply time is N / modeled
ready batches/h. The report uses max(hunt time, supply time) for ideal
parallelism (an expected-time lower bound), and the sum for a serial example.
Court travel, failure/capture, downtime, local hide and Fiber scarcity, renewal
and retention checks, and real host availability can change observed outcomes.
The optional common Hide OR canonical two-Fiber Wrap source and the
extra independently usable shears-repair reserve are unchanged.

Before any tune becomes active, first get a legitimate completed
battle→redeemed common→paid hide-specific craft sample; record eligible wins,
Marsh Hides, real paid batches and travel/stock waits per hour. Check duel or
party variability separately. Lower pace at demonstrated high sustained
throughput, not based on assumed fast spawns. The finite first bonus and
eligibility/receipt reconciliation are unchanged for every candidate, and no
rate affects a player before an exact durable native inventory settlement.

```sh
python3 -B world-zero/economy/skinning_pace.py --out ABSENT_SENSITIVITY_JSON
python3 -B world-zero/economy/test_skinning_pace.py -v
ORIGINS_STAGE_II_CATALOG=EXACT_STAGE_II ORIGINS_CURRENT_RUNTIME_ZIP=EXACT_RUNTIME \
  python3 -B world-zero/economy/test_marsh_hideworking.py -v
```
