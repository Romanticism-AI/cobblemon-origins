# Iceglass west-bank Frostiron workface (OFF)

A low glacial fault on the second connected Iceglass component, not an
isolated marker or an entrance to a new mine. The working bench is
cut into a stepped andesite/tuff toe. Pale calcite rubble leads into
a broken dark fracture with three discrete rusty lenses. The outcrop
occupies 1,156 previously empty, reserve-owned columns beside the
existing substrate; no old occupied column or tie packet moves.

The cleared approach uses the actual West Fan landing. The first
verified look is 128 dry edges from that landing and the work stance
is 141, with the same 141-edge return. An independent inland retreat
takes 19 dry edges both ways, without passing through the fault.
The actual first solid hit at both the advance and close stance is
the reserved terracotta face; looking away does not hit it. The 21
previous signed campaign distances and the 291/257-edge distances
from Iceglass Relay to its two landings are unchanged in the offline
navigation check.

## Why Frostiron

The existing design gives **Miner** a Tier II **Moraine Pick** and
uses **Frostiron Ore → Frostiron Ingot**. The existing Articuno
[**Frostiron Brace** order](../economy/GRADED-STOCK-BOOTSTRAP.md)
costs a same-grade Timber and Ingot and independently requires Tier II.
The separate [supervised Hangingwater Frostiron trial](FROSTIRON_TRAINING.md)
is the existing source of real Q1 extraction/forge evidence. It does not authorize a field node here or make its
owner-bound training items tradeable. This is a terrain reservation
for that design: the rusty face is plain stock terracotta and
granite, not vanilla iron ore and not an interactive block. There are
no placed nodes, cooldowns, item grants, wear, experience, workshop
rights or species registrations.

## Reproduce

```sh
python3 -B world-zero/continental/iceglass_frostiron_workface.py \
  --parent EXACT_TWO_SILLS.zip --mask-path Continental-Masks.json.gz \
  --out NEW_WORKFACE_REVIEW.zip
python3 -B world-zero/qa/verify_anvil_with_minecraft.py NEW_WORKFACE_REVIEW.zip \
  --server-jar PINNED_MOJANG_1_21_1.jar
python3 -B world-zero/qa/verify_iceglass_frostiron_workface.py \
  --geometry NEW_WORKFACE_REVIEW.zip --paired EXACT_TWO_SILLS.zip \
  --source EXACT_MATCHED_SUBSTRATES.zip --late EXACT_LATE_REVIEW.zip \
  --prior EXACT_LATE_ROUTES.json --mask-path Continental-Masks.json.gz
python3 -B world-zero/continental/test_iceglass_frostiron_workface.py \
  --paired EXACT_TWO_SILLS.zip --mask Continental-Masks.json.gz
```

**Visual hold.** Same-eye stock textures show the iron-stained seam
and a dry foreground where the old rim looked into blank space.
The approach floor and surrounding rock still read sparse, and the
comparison does not certify a graphical Minecraft visit or a finished
ecological area. No save, player state or runtime is included.
