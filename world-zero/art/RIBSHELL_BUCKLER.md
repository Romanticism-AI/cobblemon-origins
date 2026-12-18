# F016 Ribshell Buckler · unbound editable art

Exact Stage II v0.22 SHA 4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2
specifies **Oshawott / Warrior / Shield**, not Relic. The design was agent-reviewed;
no player approval, runtime feature, balance, issued item, binding or default is inferred.
The Broad Reversal entry is retained as identifying catalog evidence only.

The shallow, cream asymmetric shell has three editable voxel ribs and a raised wooden
reverse with two leather loops; no guard hardware on the cream surface. Grouped Blockbench,
Java item JSON and atlas carry the same element geometry and UVs. Both flat sprite resolutions
are independently authored and included but not pointed to by a vanilla carrier.
Java display transforms are starting previews only, not approved client poses.

- Build: python world-zero/art/ribshell_buckler.py PINNED_STAGE_II_CATALOG.json NEW_EDITABLE.zip
- Tests: set ORIGINS_STAGE_II_CATALOG and run:
  python -m unittest discover -s world-zero/art -p test_ribshell_buckler.py
- Offline Blender studio: blender --background --threads 2 --python
  world-zero/art/render_ribshell_buckler.py -- NEW_EDITABLE.zip NEW_RENDER_DIRECTORY
- Sheet: python world-zero/art/ribshell_buckler_studio_sheet.py NEW_EDITABLE.zip
  NEW_RENDER_DIRECTORY REVIEW.png

The official offline studio is the model from the exact exported Java JSON,
texture nearest-filtered; it is neither an actual Minecraft render nor a native
worn/shield test. No resource-pack metadata, override ownership or hook is present.
