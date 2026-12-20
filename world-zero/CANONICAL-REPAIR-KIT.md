# Stillwing court repair workbench (private, OFF)

The canonical Stillwing pad exposes the original basic recipe: **2 genuine Frostpine Timber, any Q1–3 mix → 1 Stillwing Repair Kit**. This reuses the exact original tags, names, vanilla item and CustomModelData for both ingredient and output. The preflight tests all six grade pairs and an empty main/hotbar slot before debiting anything. One output is deposited directly with no ground drop. The exact planned pair is debited in the same command invocation; if the debit unexpectedly returns partial, the generated output slot instead holds the exact grade of the one consumed timber. Abrupt interruption between commands is not crash-atomic. No free retry or duplicated ingredient. The craft is repeatable only with another paid pair.

At the proved Stillwing court, `/trigger owxk_input` opens the menu. The first kit can be taken into the existing canonical service circuit; this does not mark the circuit complete. After actual completion, a recurring local bench service may also spend one basic kit directly from the offhand to restore 9 working uses to the issued axe held in the main hand. This requires 9 missing uses, never spends a Fine Kit, and does not count another first completion. Account, dimension, exact court floor, approved class, Articuno realm, issued tool, and upstream private gates are checked. No extra professions, mobs, drops, XP or item identities.

Compile inert with `python3 world-zero/canonical_repair_kit.py out.zip`; use `--evidence-root` to bind exact canonical landmark/neutral proofs. The bound pack also disarms on reload. It requires the distinct canonical arrival, class, tool issuer and Frostpine gathering provider gates to be armed before a later authorized operator deliberately arms it. The service circuit companion is used for first-use completion, not bundled or activated by this compiler. No server launch, EULA or actual multiplayer playtest.

The separate `--fresh-private-requests` variant checks living court presence,
the immediately preceding tick and an unchanged native disconnect counter
before passing a request to the existing paid handler. Stale requests are
discarded, and arm/disarm purge all pending input and presence marks. It
does not change the ordinary pinned output or prices. Its exact-court
tests and Minecraft 1.21.1 offline parser run independently in CI;
no reconnect or paid operation in a live Cobblemon client is claimed.
