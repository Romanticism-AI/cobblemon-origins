# Scoria Foothills, dry Moltres field

A broad connected field below Ashford and adjacent to Ember Scrape, not another narrow corridor. The western Basalt Shoulder rises above a lower Ash Bowl. Shallow clay marks the seasonally dry Scoria Swale; calcite shows through one rib to the south. Toward the east the Dry Fan spreads in visibly varied terracotta and tuff. The external dry scoria lip follows an irregular scalloped polygon rather than a square wall. Players can cross broad ground away from the annotated paths. The two real approaches meet the preserved Ashford Road and quiet ledge of Ember Scrape. No heat damage, fluids, spawns, gates, vendors, harvestable nodes or realm activation are emitted.

    python world-zero/moltres/scoria_foothills.py \
      --mask /path/to/Continental-Masks.json.gz \
      --ashford /path/to/exact/Ashford-jobs \
      --pocket /path/to/Ashford-Ember-Scrape-Sparse-Job.json \
      --output /new/path/scoria

This emits one bounded authored sparse input, a physical proof file, and an SVG material plan over actual selected block columns, not a Minecraft screenshot. The previous two inputs are exact and are not patched. The proof quantifies reachability across the full field, contiguous wide walkable rows, two independent old/new joins, and movement between gates on new geometry rather than shortcutting through the older corridor. It verifies the outer reachability boundary for slope/ordinary one-block step movement. The unbuilt terrain outside remains incomplete; the lip is not a promise against jumping, creative movement, falls or runtime AI escape. There is no installed world or client playtest implied by native binary decoding.
