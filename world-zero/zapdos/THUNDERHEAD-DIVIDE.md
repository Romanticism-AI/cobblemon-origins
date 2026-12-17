# Thunderhead Divide, Zapdos levels 7–10

The west-bank approach from Galescar rises in the lee of a series of basalt joints. Take 104 authored steps round the protected freight grade or 88 via the Crown Traverse, whose exposed edge drops as much as seven blocks within two horizontal cells. Both reconverge before Thunderhead Span, a rock sill crossing the descending gorge, with real water running below. The Stormglass Lookout is an optional branch back towards the watershed. The west-facing opening to Thunderhead Array is visible from the final turn, and leads east into an open-air bowl.

All coordinates are realm-local. Realm activation and combat, hazards, and spawns are absent from this geometry branch.

```sh
python3 world-zero/zapdos/thunderhead_divide.py --galescar Zapdos-Stormlee-to-Fulgar.json \
  --dungeon path/to/thunderhead_array.py --output Zapdos-Stormlee-to-Thunderhead.json \
  --manifest Thunderhead-Divide-Content.json
python3 world-zero/zapdos/test_thunderhead_divide.py --galescar Zapdos-Stormlee-to-Fulgar.json \
  --world Zapdos-Stormlee-to-Thunderhead.json
```

The expected Galescar input is the original authored terrain with (optional) Fulgar geometry mounted, which will be preserved byte-for-byte at its terrain/overlay seam. The Thunderhead test requires the actual Array interior to verify all five anchors and the open sky. It does not launch Minecraft.
