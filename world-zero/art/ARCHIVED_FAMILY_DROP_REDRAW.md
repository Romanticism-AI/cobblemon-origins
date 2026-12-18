# Archived family drops, review batch two

This adds eight non-overlapping historical material slots to the first
eight reviewed archived slots (16 of 283 total, without counting the
32px detail artwork twice). Original names and numeric identities:

| Old item | CMD | Historical material interpretation |
|---|---:|---|
| Rolling Geode | 430012 | Opened rounded Graveler geode with crystals |
| Fault Core | 430013 | Angular Golem fault spall with exposed bright seam |
| Crest Pennant | 430032 | Forked bent Pidgeotto crest plume |
| Gale Pinion | 430033 | Long slim Pidgeot flight feather |
| Tideguard Shell | 430062 | Tapered Wartortle shell with broad cool rim |
| Placas del caparazón | 430063 | Overlapping hard Blastoise carapace plates |
| Bat Wing | 430071 | Zubat wing membrane, finger ribs and scalloped edge |
| Bee Sting | 430121 | Tapered Weedle sting with amber collar and barb |

This preserves archival names and source model texture paths, not modern
species-drop approval or eligibility. Reference labels Squirtle_Hull,
Bat_Wing and Bee_Sting exist in the old catalogue; they do not establish
the provenance of the before pixels. The new assets only use hand-authored
pixel shapes and no imported art. Each 16px silhouette and 32px detail
variant was drawn independently.

Use archived_family_drop_redraw.py EXACT_ORIGINS_MODELS_ZIP
EXACT_LEGACY_CATALOGUE_JSON NEW_REVIEW_DIR. The inputs are intentionally
the same pinned archives as the first batch. The script checks exact old
Minecraft carrier overrides and paths, and emits matched dark/pale 1x
sheets. Images remain under a new review-only namespace; there is no
pack mount, old model override, new item, gameplay, or server edit.
