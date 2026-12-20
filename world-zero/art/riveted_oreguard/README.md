# Riveted Oreguard — editable signature item

Original Aron F033 Guardian / Blacksmith Q2 Zapdos chest concept, optional
and agent-reviewed. Asymmetric tall ore pauldron with a smaller leather
hinge, three distinct black-iron lamellae, copper rivets and two stock pips.
Manual 32px silhouette; on dark 16px it can resemble a shield before
resolving as armor. No stock custom texture pixels imported.

52 connected legal Java model cuboids, 27 open neckline and 27 torso hollow
witness points, all 312 face UVs and pivot rotations preserved in the
editable Blockbench version. The actual official 1.21.1 client model
parser accepted 52 elements and rejected angle/extent negatives.
Not a worn armor geometry proof, live render, selector, item grant or
Guardian activation.

```sh
python3 -B world-zero/art/riveted_oreguard/test_riveted_oreguard.py
python3 -B world-zero/art/riveted_oreguard/export_riveted_oreguard.py \
  world-zero/art/riveted_oreguard/riveted_oreguard_source.json JAVA_DIR
python3 -B world-zero/qa/verify_signature_item_model.py \
 JAVA_DIR/assets/origins_riveted_oreguard_review/models/item/riveted_oreguard.json \
 EXACT_OFFICIAL_CLIENT.jar EXACT_OFFICIAL_SERVER.jar
```
Exact model SHA256 6aa59ca2ad8a71cb922ceb1dfd1f0fa841a315a20fdc83926e2ebcf9408b8dd3.
