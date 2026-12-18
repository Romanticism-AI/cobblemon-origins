# Archived tailor components: cloth and cured leather

Only 434120–434122 exist in the requested 434114–434123 archive range.
The accompanying 434130–434132 complete the neighboring cured leather
family. All six are exact historic echo_shard forms, not present-day loot,
equipment, or workshop readiness claims. The receipt preserves original
Spanish names (Tejido I–III, Cuero tratado I–III) and carrier identity.

Cloth advances visually from a thin fringed swatch to a broad folded fabric
to a compact, layered bolt. Leather advances from an irregular stretched
skin to a diagonal fold with suede underside, then to a heavy broad cured
panel with a raised rolled hem. Different outlines and clusters do the work
at 16px, not just hue. Review boards use exact pinned old RGBA samples, a
large 32px preview, an enlarged 16px preview and a literal 16px inset.

Run archived_tailor_components.py ORIGINS-3D.zip Legacy-Catalog.json NEW_OUTPUT.
Tests: set ORIGINS_OLD_3D and ORIGINS_OLD_CATALOG to those exact inputs and run
python -m unittest discover -s world-zero/art -p test_archived_tailor_components.py.
No old textures shipped outside review board pixels; no mounts or gameplay.
