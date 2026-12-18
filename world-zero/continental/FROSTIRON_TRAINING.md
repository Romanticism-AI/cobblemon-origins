# Supervised Frostiron loop (private, OFF)

Work the three already reviewed iron faces at the private Hangingwater shelf.
The addon reads the claimant's exact issued profile, three owned practical
receipts and supervised-pick receipt. Hold the actual Moraine Training Pick.
Three properly spaced native strikes produce one Q1 Frostiron Ore, only after
delivery to an exact free main inventory slot. Then three working uses are
spent and the shared face regrows after 800 game ticks. Abandoned claims expire
after 100 ticks; reload abandons partial claims but preserves wear and cooldown.

At the exact forge, order 1 converts two authentic own Q1 Ore into one Q1
Frostiron Ingot. Order 2 applies one own Ingot for eight uses only at ten
remaining uses or fewer (18 max). It is an existing-stack debit, so it does
not require another empty inventory slot. Keep an Ingot for later maintenance:
the supervised tool cannot be reissued by this addon.

Ore and ingots use existing models 423213/423214 with distinct, server-derived
owner identity tags. A physical vanilla transfer does not give the recipient
the ability to process another profile's materials. The already issued pick
itself has no per-item owner; another fully qualified trained holder may
physically hold an equivalent supervised pick but uses only their own wear
budget, and unqualified players receive no authority. This pack has no Miner
rank, XP, rewards, guardian status, commercial metadata or old Forge changes.

Build with python3 world-zero/continental/frostiron_training.py EXACT_FIELDS_DIR
OUT.zip. Only consider in an explicitly approved private fixture already
running the exact shelf and supervised-pick trials; no default installation.

Exact disposable Vanilla 1.21.1 receipt SHA-256:
`965bdc95d686b572ec4c4103a91b746fec6191125e127d846655e218bf93d1c3`.
Three actual seams delivered owner-bound Q1 Ore. Two Ore produced one Ingot;
that Ingot returned wear from nine to 17. Wrong stance, unissued second
Hunter, full inventory, depleted source, insufficient stock and early/replayed
maintenance did not pay out. The pick survived rejoin, and no rank or class
progression advanced. Cross-player trading and Cobblemon were not tested.
The generator stays OFF; the simulation is not a default-world migration.
