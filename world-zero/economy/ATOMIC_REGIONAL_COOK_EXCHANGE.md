# Regional Cook single native inventory-slot exchange (OFF)

Actual old paid commands in all three realms debit via `/clear` before
placing food into a selected empty slot. In a bounded interpreter executing
the exact emitted commands, injected post-debit item-placement failure
consumes all paid material without an output; a partial debit consumes an
intermediate amount without a reward. A full inventory was already safely
refused before debit. This demonstrates the command failure window, not a
claim that a live Minecraft server interruption was reproduced.

The separate `f3337de1…` 29 review follows the sequential-certificate
candidate. All six single-ingredient regional Cook recipes preserve
exact material identities, costs (2 Articuno River Pith, 2 Zapdos Siltbud,
3 Moltres Sootcap), quality, output components, practice and paid XP.
The player supplies one exact-size same-quality ingredient stack in any
normal hotbar or inventory slot (36 supported). Larger or split smaller
stacks are refused with a scoped instruction to split exactly the amount.
No empty destination slot is required: one native `item replace` changes
the fully consumed exact slot into one finished item. The native exact
item predicate and serialized NBT `Inventory[{Slot:Nb,count:cost}]` are
rechecked immediately before the sole inventory write. Exact output/count
are observed before award; command refusal leaves the input intact, replay
with the finished item cannot pay again. The prior clear/debit order is
not reused. 24 prior pack archives byte-identical; only three Cook
providers and two exact associated metadata references change. Other
workshop professions, stock, harvest, certificates and scopes unchanged.

Official 1.21.1 full parser accepted 5,535 functions, 317,224 command
lines, 24,367 references, zero rejected. Independent official native
NbtIo + ItemStack codec + NbtPath comparison decoded all six synthetic
full 36-slot recipe pairs; count predicates match exactly, typed custom_data
roundtrips and 35 other slots remain exact. Five actual emitted-command
fixture tests pass: old post-debit and partial-clear failure, all six full
inventories, failed write preservation, wrong/oversized/split stack refusal,
replay, and explicit interruption boundary. The new item exchange removes
the multiple command inventory gap; **XP remains a separate scoreboard
write/save**. Interruption after swap can lose XP; restoring an old player
inventory while retaining newer score XP can permit XP replay in an
independent save-boundary model. Do not claim full crash atomicity or
actual native transaction observed. Multi-ingredient professions require a
separate atomic native inventory/durable ledger authority. No server,
player, actual craft, activation or install. Original staged 29 remains
unchanged.
