# Harmony Ribbon / Harmonic Ward · F010 Chingling
This visual-only candidate follows the explicit F010 approved Stage II note. Its hammered open resonance loop, compact satin knot and two asymmetric stitched tails call back to Chingling's resonance and fabric rather than copying its body. The reverse is backed in plum; the separate inventory sprite is hand-pixelled with a transparent opening.

    python3 world-zero/art/harmony_ribbon.py --catalog STAGE_II.json --out Harmony-Ribbon.zip
    python3 -m unittest discover -s world-zero/art -p test_harmony_ribbon.py
    blender --background --factory-startup --python world-zero/art/render_harmony_ribbon.py -- Harmony-Ribbon.zip NEW_REVIEW_DIR

Includes grouped editable Blockbench geometry with embedded atlas, namespaced Java model/UVs, and separate 32px icon. Reuses the existing optional art package/export and studio review conventions. The actual item frames and held poses are defined but not client-tested. No official model alias, recipe, effect, resource-pack mounting or server/rehearsal edits. Compare the front and reverse studio renders, not Minecraft screenshots.
