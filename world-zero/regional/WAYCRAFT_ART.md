# ORIGINS Waycraft art

Opt-in art for trails, dungeon thresholds, crafting stations, and quality. It does not place signs, create items, expose rare nodes, change gameplay, or enable any realm. It gives maps, construction and inventory the same visual vocabulary.

- **Route:** right-pointing arrow. Turn a physical facing along a route, not toward a coordinate behind a wall. Use at forks and after a bend, not every few blocks. Pair with an English destination label.
- **Shelter:** roof and hearth. Use near protected resting areas only; never call it a teleport.
- **Dungeon:** open lintel with dark throat. Put at a true threshold, with a lit return reference on the opposite face. A sealed decorative door should not have this mark.
- **Resources:** angular cluster. Use only for public common gathering areas; place beside the resource so the sign does not represent available/exhausted state.
- **Craft station:** anvil mark. Put beside the working face at eye level, not above the ceiling or standing in approach clearance. Furnish a reachable bench, material intake, and credible storage. A cosmetic plate by itself is never interactive.

For integration, use route facings about 1.25–1.75 blocks above dry support and visible at 6–12 blocks. Dungeon marker belongs beside a clear 3-wide, 3-high opening. Station marker belongs beside a two-block working frontage. These are visual placement guidance, not actual world coordinates.

| Realm | Distinct silhouette and materials |
|---|---|
| Articuno | Low wing spine and feathered ends. Cold slate, spruce brackets; one thin frosted edge. Warm materials only near working shelter. |
| Zapdos | Folded copper crest with gutter brackets. Wet basalt, old copper, reed-gold. Put plate behind lee cut, exposed enough to see next to gutter and repairs. |
| Moltres | Fired split crest and heavy sill. Ashglass, clay and spare warm forge highlights. Keep working apron separate from purely decorative hot material. |

Quality I/II/III uses one/two/three diamond pips, not color alone. Existing output items retain their stable item identity and origins_craft.quality. These are badges, not replacements for gear.

Run from the repository root with Python/Pillow:

    python3 world-zero/regional/build_waycraft_art.py --output build/waycraft
    python3 world-zero/regional/build_waycraft_art.py --output build/waycraft-combined --underlay /path/to/complete-existing-pack.zip

Use namespace-only default on top, or use the Combined ZIP in place of the supplied complete underlay. Default Combined leaves every underlay entry byte-identical. The asset contract lists exact namespaced references. Vanilla 1.21.1 needs a compatible adapter for selectors and world placement; this default pack has no vanilla item aliases. Facing models are flat-backed, front is positive z (south) before rotation.

Optionally pass --bind-quality-paper with a complete underlay. In resulting Combined only, paper CMD 423236/423237/423238 select the Economy-reserved cosmetic Quality I/II/III badges. The existing 423212 Repair Kit still resolves. This never grants a badge or changes a quality roll. No new vanilla asset is touched without that explicit opt-in.

Editor ZIP: 14 grouped editable Blockbench facings with embedded texture and 17 separate transparent 32px sprites. Display transforms and UV parity are verified; Minecraft framing, entity signage scale and lighting are not.
