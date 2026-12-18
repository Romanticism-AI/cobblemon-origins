# Archived cave, ice and pool item sprite review

Twelve historical item IDs retain their exact old carrier, CMD, dispatch model,
and original PNG digest. Both redrawn sizes use independent hand-drawn pixel
coordinates. The matching board compares real old versus new at 1x.

| CMD | Review label | Readability target |
| --- | --- | --- |
| 430072 | Cavern Sail | Thin bat membrane with visible finger ribs |
| 430371 | Snorunt Hood Rim | Bent warm felt edging, open beneath |
| 430372 | Glacier Mask | Jagged carved face with dark eye slots |
| 430451 | Snowdrop | Tiny hanging frost bud, not a round ice chip |
| 430452 | Frost Spiral | Overlapping ice curls with an inner shadow |
| 430453 | Twin Icicle | Frost bridge joining two sharply pointed teeth |
| 430491 | Ice Filament | Long curved thread with a small icy fringe |
| 430492 | Moonfrost Wing | Pale veined moth-wing corner |
| 430781 | Dreepy Fin | Small moss-teal side fin with pale edge |
| 430782 | Drakloak Head Fin | Broader blue lateral crest and downward spur |
| 430783 | Dragapult Crest | Asymmetrical stiff lobe split in graphite and pale warmth |
| 430872 | Lily Canopy | Wide floating leaf with a recessed central notch |

Generate using `python archived_cave_ice_pool_drop_redraw.py MODELS.zip Legacy-Catalog.json OUT`
with Pillow 11.3.0. The test suite reads `ORIGINS_ARCHIVED_MODELS` and
`ORIGINS_ARCHIVED_CATALOG`. Review only; no mounting or gameplay changes.
