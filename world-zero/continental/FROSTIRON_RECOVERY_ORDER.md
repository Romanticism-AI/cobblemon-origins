# Supervised Frostiron recovery order (private, OFF replacement)

The native-proved training pick spends three uses per Ore and smelts two Q1 Ore
into an Ingot. An Ingot repairs eight uses. A player who uses their last Ingot
before preserving the next repair path can stall at zero to two uses. This
one-time Lumberjack-to-Miner recovery order is a limited way out, not a second
routine source of wear.

At the same verified Hangingwater forge stance, with exact paid first service,
owned practical receipts, and the already issued supervised pick, order 3
spends two genuine Frostpine Timber **Q2**. At least two verified Timber of any
grade must remain for a basic axe kit. The player may therefore source the
Timber at Frostpine or acquire genuine stock without sacrificing the axe
repair budget. Refuse if the pick has three or more uses, the player carries
an own training Ingot or two own training Ore, or this order was already used.
Restore six uses only after a successful two-item debit. Six uses can mine the
two fresh Ore needed for the ordinary repair loop; no tool/item, XP, rank,
guardian credit, or commercial access is issued. No deposit or passive funding.
Stock checks cover carried inventory, not elsewhere in bank/storage.

The matching Timber predicate uses exact type, model 423211, stillwing compound
and grade. The forge's existing owner-derived storage identifies privately
issued Ore/Ingot; no client-supplied owner value. One Vanilla command turn
carries out inventory count/debit and scoreboard updates. The persistent
once-per-profile record and wear survive a normal save/rejoin in design,
but this candidate has not rehearsed that. Vanilla commands are not crash-
atomic across separately saved player data and scoreboard files. No guarantee
is made about interrupted/hard-kill persistence, cross-player economics, or
access to actual Q2 in the combined native route.

Build: `python3 frostiron_recovery_order.py EXACT_PROVED_FROSTIRON.zip OUT.zip`.
Drop no files into a world by default. This is an alternative replacement of
the exact bba08d… Frostiron OFF ZIP and must never be stacked alongside it.
The ordinary orders 1 and 2 are retained verbatim. The separate operator gate
starts OFF on load; it does not reset the once-per-owner record.

Offline: 14 source tests across replacement, original Frostiron, and exact
hosted Frostpine Field Reserve all passed. The pinned official Mojang 1.21.1
parser accepted 938 functions / 8317 lines and the project function-link audit
checked 1338 references. The parser-only test expanded the owner macro with a
dummy numeric owner, decoded the existing void preset, and used the exact
865e Vanilla-compatible companions plus Forge Sample and Training. Nothing
executed a game server, an economy interaction, or a new harvest.
