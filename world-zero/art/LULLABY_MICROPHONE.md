# F002 Lullaby Microphone | optional visual candidate

Igglybuff's explicitly approved F002 Priest signature takes the form of a
warm ivory acoustic capsule with two open, staggered rose-enamel yoke ears
and a plum leather grip. A broad mesh patch and dark grip make the outline
read as a voice implement rather than a wand. It is an original Minecraft
RPG design, not a copy of Pokémon artwork. The design adds no spells, recipes,
drops, wear or game-issued item.

```sh
python -B world-zero/art/lullaby_microphone.py \
  --catalog review-input/catalog-v0.22.json \
  --editor Lullaby-Microphone-Editable.zip --preview ORIGINS-Lullaby-Private-Preview.zip
ORIGINS_STAGE_II=review-input/catalog-v0.22.json \
  python -B -m unittest discover -s world-zero/art -p test_lullaby_microphone.py
blender --background --factory-startup --python world-zero/art/render_lullaby_microphone.py -- \
  Lullaby-Microphone-Editable.zip new-studio-folder
```

The two outputs must be new paths. Open the editor ZIP's `.bbmodel` in
Blockbench; the true grouped voxel cubes and UV-mapped atlas are embedded.
The standalone Java 1.21.1 private preview ZIP uses ordinary stick as a test
carrier and CMD 923202 as a **preview-only non-production alias**. At 923203
and above, it resets to the vanilla stick model. Use the preview alone in
an isolated resource-pack profile; do not stack it over a pack that also
owns the stick model (for example, the Frostpine Timber resources). No
existing pack or default asset copy is written. The editable ZIP supplies
namespaced, stock-override-free assets for a later approved integration.

Legacy Java 1.21.1 dispatch renders the same selected 3D model, with defined
per-context transforms, in hand and in the GUI. The 32-pixel sprite is a
separate namespaced resource, not a claim of context-dependent selection.
Studio photos and small-size samples show the exact geometry/atlas under
offline lighting, but do not verify real Minecraft appearance, display
transforms, or Blockbench UI.
