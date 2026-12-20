# Repeatable Zapdos Blacksmith: Lockbank Edge Shim (OFF)

The Zapdos foundation was useful once: 1 genuine Q1 Lockbank Silt Clay
and 1 Q1 Stormfern Fiber produce a sold-by-no-one Sluice Casting Mold and
one local Blacksmith practice. It remains exactly unchanged. This
separate Workshop successor makes the mold reusable: hold it at the
signed Stormlee court, retain one genuine Q1 Stormfern Wrap, and pay
**2 Q1 Lockbank Silt Clay + 1 Q1 Stormfern Fiber** to make one
nonstackable Lockbank Edge Shim. The output uses a distinct training
marker, not a reused ordinary brick identity or invented custom-model ID.
Only confirmed placement in a reserved main inventory slot earns one
local Blacksmith practice up to 3, and 8 global Blacksmith XP (16 for
the first paid order, if the existing XP lane is armed). This does not
unlock recipes or classes by itself. No Gold, market, automatic
refund, or reissue. A partial debit or failed output awards nothing.

One shim is an emergency repair **only at the exact active signed
Lockbank workface** (stance 1398,67,318 near the authored clay face), not
at Stormlee or anywhere in combat. A qualified living grounded Zapdos
player with the exact issued Stormkeeper Shears mainhand and shim
offhand may spend one shim for +3 wear uses, only with 0–2 remaining.
The native receipt consumes one offhand item first, then restores uses.
No repair XP or effect outside this site. Requests from another place,
after disconnect, another realm or a healthy tool do not consume stock
or restore wear. The ordinary full Q1 Wrap remains untouched and
continues to restore 8 uses at Stormlee.

| Service | Resource debit | Uses restored | Purpose |
|---|---:|---:|---|
| Existing Stormfern Wrap Q1 | 2 Fiber equivalent | 8 | More efficient normal bench repair |
| Edge Shim Q1 | 2 Clay + 1 Fiber | 3 | Emergency portability at Lockbank only |

Two repeat orders after the foundation reach local practice 3 for a
combined total of 5 Clay and 3 Fiber, still holding the Q1 Stormfern Wrap,
not counting the materials used to make that reserve. At one 650-tick
shared Clay pool, saturating perfect Q1 extraction gives a theoretical
65 seconds of Clay regeneration per steady-state repeat (excluding
travel, gathering, other players, stock, grades and successful clicks).
This is not observed rate or a commercial market. This optional
workshop does not provide the required native Lockbank Miner authority,
issued pick, stage or geometry. It cannot be played from the untouched
default bundle; it never pretends its inputs already exist.

Reproduce:

```sh
PYTHONPATH=world-zero:world-zero/economy python3 -B world-zero/economy/lockbank_edge_shim.py \
  --workshop EXACT_V5_WORKSHOP --clay EXACT_V5_LOCKBANK --stormfern EXACT_V5_STORMFERN --out NEW_OFF_ZIP
ORIGINS_LOCKBANK_SHIM_PACKS=V5_EXTRACTED_REVIEW_DIRECTORY PYTHONPATH=world-zero:world-zero/economy \
  python3 -B world-zero/economy/test_lockbank_edge_shim.py
```

Output SHA-256 is
`1d9bf81b4137ee18cca7d1055acfa538c60a71efa2b36f57f0d70aa0fee836c5`.
Four emitted function harness groups passed. The official Minecraft 1.21.1
parser accepted 5,093 functions / 310,290 lines / 23,631 references with
zero rejects using exact V5 companions except for the standard parser-only
Field Signs shim and excluding fixed-predecessor Shore Cook. Do not mount
alongside original Workshop or claim Shore Cook composition without
separately rebinding and checking its exact Workshop dependency.
No live game, runtime authority, actual transaction or server launch.
