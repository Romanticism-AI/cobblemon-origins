# Rimeglass Nozzle — F030 Mage visual candidate, OFF

Independent 16×16 icon and editable Java item model for the canonical
agent-reviewed Vanillite signature weapon design. The design is a compact
ivory ceramic cooling focus held in an irregular iron clamp with a matte
blue crystal needle. It does not resemble a sword or a copied stock item.
The icon was authored at 16px, not automatically reduced from the model.
The 20 cuboids are connected and have legal element rotations, with
authored nearest tile UVs. Both hands and the reverse were independently
projected outside Minecraft. No runtime ability or item is mounted.

```sh
PYTHONPATH=world-zero/art/pursuit_horn python3 -B \
  world-zero/art/rimeglass_nozzle_editable/export_rimeglass_nozzle.py \
  world-zero/art/rimeglass_nozzle_editable/rimeglass_nozzle_source.json NEW_DIR
python3 -B world-zero/art/rimeglass_nozzle_editable/test_rimeglass_nozzle_review.py
```
