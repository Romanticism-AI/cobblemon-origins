# Galescar Shelf, Zapdos levels 4–6

Reedlock Fen feeds out of the original valley at (184,72,424). The road rises gradually into a basalt shelf on the west side of the watershed, leaving the river and patches of wet mud to the east. The protected freight grade reaches Stormslag Foundry; optional Galecrest Spur climbs into exposed basalt joints and rejoins before the dungeon. Blackvein Cut is a short side yard off the freight grade.

Fulgar Runworks has a doorway and capped inboard receiving lane only. World-local feet are (108,84,550), inward west. Reserve x63–107, z529–571, y78–93. The forge stands at (153,79,501), furnace block (157,79,501). No world offsets or live Zapdos selection, mob spawns, harvesting, forge interaction, or dungeon mechanics are implemented here.

```sh
python3 world-zero/zapdos/galescar_shelf.py --reedlock Zapdos-Stormlee-to-Reedglass.json \
  --output Zapdos-Stormlee-to-Galescar.json --manifest Galescar-Shelf-Content.json
python3 world-zero/zapdos/test_galescar_shelf.py --reedlock Zapdos-Stormlee-to-Reedglass.json \
  --world Zapdos-Stormlee-to-Galescar.json
```
