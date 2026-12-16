"""Quebrada Ciega's hand-authored hydraulic gallery arrival.

+x points inside the hill and z=42 is the dry survey-to-lever road. This
module owns x84..96 / z37..47 only. Its exposed rock sections are drawn
individually, then clean openings and distinct work features are cut into
them. No scatter, prefab repetition, terrain smoothing or return changes.
"""

# One elevation for each literal z=37..47 across the arrival strata.
# 0 means no new rock; native terrain remains in that section.
SECTIONS = {
    86: (57, 58, 59, 58, 0, 0, 0, 0, 58, 59, 0),
    87: (58, 59, 60, 61, 0, 0, 0, 0, 60, 60, 59),
    88: (59, 60, 61, 63, 0, 0, 0, 0, 61, 61, 60),
    89: (59, 61, 62, 64, 63, 62, 62, 63, 64, 62, 61),
    90: (60, 62, 63, 65, 65, 64, 64, 65, 64, 63, 62),
    91: (61, 62, 64, 66, 66, 65, 65, 65, 64, 63, 61),
    92: (61, 63, 65, 66, 66, 66, 65, 65, 65, 64, 62),
    93: (62, 64, 65, 66, 67, 67, 67, 66, 65, 64, 62),
    94: (63, 64, 65, 66, 67, 67, 67, 66, 66, 65, 63),
    95: (63, 64, 66, 67, 68, 68, 68, 67, 66, 65, 64),
    96: (63, 65, 66, 67, 68, 68, 68, 68, 67, 66, 64),
}
# Rocks exposed on the lower shatter plane, not a colored random mix.
FRACTURE = {
    (86,38): 'cobblestone', (86,39): 'cobbled_deepslate',
    (87,37): 'cobblestone', (87,39): 'tuff', (87,40): 'tuff',
    (88,39): 'tuff', (88,40): 'tuff', (89,39): 'tuff',
    (89,45): 'tuff', (89,46): 'tuff', (90,45): 'tuff',
    (90,46): 'tuff', (90,47): 'cobblestone', (91,47): 'cobblestone',
    (93,37): 'tuff', (94,38): 'tuff', (95,38): 'tuff',
    (95,39): 'tuff', (96,39): 'tuff',
}
# Carvings by section: z min/max, topmost air; y58 starts just over the path.
OPEN_CELLS = {
    87: (41,44,60), 88: (41,44,61),
    89: (41,44,61), 90: (41,44,62), 91: (41,44,62),
    92: (40,45,62), 93: (40,46,62), 94: (40,46,62),
    95: (40,45,62), 96: (40,45,62)
}
STONE = 'polished_andesite'
LIP = 'tuff_bricks'
GUIDE = 'weathered_copper'


def handbuild_gallery(put, top):
    def col(x,z,y0,y1,block):
        for y in range(y0,y1+1): put(x,y,z,block)

    # Native mass rises into the hill with a hand-drawn, broken west section.
    for x, profile in SECTIONS.items():
        for z,yh in enumerate(profile,37):
            if not yh:
                continue
            bare='andesite'
            seam=FRACTURE.get((x,z))
            for y in range(min(57,top(x,z)),yh+1):
                # The upper two rows show each local fracture; lower sound rock stays plain.
                put(x,y,z,seam if seam and y in (yh-1,yh) else bare)

    # Sill and drift. Keep y58..59 clear along the route; paving changes cue
    # pressure work (setts) and slow inspection (gravel) without any new step.
    for x,(z0,z1,ceiling) in OPEN_CELLS.items():
        for z in range(z0,z1+1):
            put(x,57,z,'gravel' if z in (41,42) and x<=90 else STONE)
            col(x,z,58,ceiling,'air')

    # Arch springings occupy opposite sides at different depths. Behind them
    # is a wide belly, not a straight shaft or a freestanding door surround.
    for x,z,height in ((89,45,61),(90,40,62),(91,40,63),(91,45,62)):
        put(x,57,z,'cobbled_deepslate')
        col(x,z,58,height,LIP)
    for x,z,y in ((89,44,61),(90,41,62),(90,44,62),(91,41,63),
                  (91,42,63),(91,43,63),(91,44,62),(92,44,63)):
        put(x,y,z,STONE)
    # A hand-carved inspection embrasure exposes moving water upon entry,
    # without widening the traversable opening or punching out the main pier.
    for x in (88,89):
        col(x,40,59,60,'air')
        put(x,58,40,'polished_andesite_wall')
    put(89,61,40,LIP)
    put(88,61,40,'andesite')
    # Splayed toe stones carry the gallery loads into the cut bank.
    for x,z,h in ((87,40,58),(88,40,58),(88,45,59),(89,46,60),(90,46,59),(91,46,58)):
        col(x,z,57,h,'cobbled_deepslate' if z>44 else LIP)

    # The old gauge now has a reason to stand here: a live, bounded tailrace
    # with bed, intake and splash pools. The west cap and sides hold source
    # water away from the public tread; fewer placards, more visible function.
    for x in range(86,97):
        for z in (38,39):
            put(x,56,z,'cobbled_deepslate')
            put(x,57,z,'water')
            col(x,z,58,59,'air')
        for z in (37,40):
            put(x,57,z,LIP if x in (86,87,89,92,95) else STONE)
    for z in (38,39):
        put(85,56,z,'cobbled_deepslate')
        put(85,57,z,STONE)
    # Local connection at the old branch with an open sight line under its beam.
    for x in (94,95,96):
        put(x,60,39,LIP)
    for x,z,y in ((92,38,59),(93,38,60),(94,38,60)):
        put(x,y,z,GUIDE)

    # Mark maximum stage on the wet side of the measuring rail; the reader 
    # stands on the dry flagstone on z41. Fixed barrels are under board cover.
    put(84,57,40,STONE)
    put(84,58,40,'spruce_fence')
    put(85,58,39,STONE)
    put(85,59,39,GUIDE)
    put(85,60,39,'polished_andesite_wall')
    put(86,57,41,STONE)
    put(87,57,41,STONE)
    put(88,57,41,STONE)

    # Used ledge: short valved riser, recessed workbench, two spare crate
    # heights and wet channel scale opposite. Copper inside is local, not trim.
    col(93,46,58,60,'stripped_spruce_log')
    put(94,58,46,'crafting_table')
    put(95,58,45,'barrel')
    put(95,59,45,'spruce_trapdoor')
    put(92,58,40,GUIDE)
    put(92,59,40,GUIDE)
    put(92,60,40,'polished_andesite_wall')
    put(92,58,39,'iron_bars')
    for x,z,y in ((93,45,60),(96,45,59)):
        put(x,y-1,z,STONE)
        put(x,y,z,'lantern')
    # Bespoke spur on return view: copper and setts turn the player's eye
    # towards the bend without icon, text or blocking the line to the lever.
    for x,z in ((93,44),(94,44),(95,44),(96,44),(96,43)):
        put(x,57,z,GUIDE)
