"""ORIGINS clean-room watershed pilot: authored west refuge and NW split fin.
Vanilla Minecraft block keys only. This module is independent of old maps.
Call architecture(put,top), where top(x,z) returns the solid terrain surface
before buildings and put(x,y,z,block) writes an actual voxel.
"""
from collections import deque

REFUGE_X=range(33,44)
REFUGE_Z=range(89,102)
FIN_X=range(23,32)
FIN_Z=range(29,37)
Y_CAP=78

ROUGH='cobblestone'
BED='andesite'
BRICK='stone_bricks'
TIMBER='stripped_spruce_log'
BOARD='spruce_planks'
SLATE='deepslate_tiles'
WALL='tuff_bricks'
LIGHT='lantern'
MARK='weathered_copper'


def architecture(put,top):
    """Two landmarks. Return diagnostics; anchor to the actual terrain and keep route clear."""
    surface={(x,z):top(x,z) for x in range(22,45) for z in range(28,107)}
    deck=surface[(39,101)]
    assert deck<=Y_CAP-8, ('refuge outside height budget',deck)
    counts={'refuge':0,'split_fin':0}
    def set_(tag,x,y,z,b):
        assert y<=Y_CAP, (tag,x,y,z,y)
        counts[tag]+=1
        put(x,y,z,b)
    def hut(x,y,z,b):
        set_('refuge',x,deck+y,z,b)

    # House and lean-to fill a compact L, not the whole rectangular bound.
    def room(x,z):
        return 35<=x<=43 and 90<=z<=101
    def bay(x,z):
        return 33<=x<=34 and 93<=z<=99
    for x in REFUGE_X:
        for z in REFUGE_Z:
            if not (room(x,z) or bay(x,z)):
                continue
            lower=min(deck,surface[(x,z)])
            for yy in range(lower,deck):
                set_('refuge',x,yy,z,ROUGH if yy==deck-1 else BED)
            on_edge=x in (35,43) or z in (90,101) or bay(x,z)
            hut(x,0,z,BRICK if on_edge else BOARD)
            # Scoped clearance within the abandoned building envelope only.
            cut=3 if bay(x,z) else 4
            for y in range(1,cut):
                hut(x,y,z,'air')

    # Grounded piers and timber recesses reflect one construction sequence.
    for x in range(35,44):
        for z in (90,101):
            is_front=z==101
            if 38<=x<=40:
                hut(x,3,z,TIMBER)
                continue
            for y in (1,2,3):
                if (x==37 and not is_front and y==2):
                    hut(x,y,z,'light_gray_stained_glass')
                else: hut(x,y,z,TIMBER if y==3 else WALL)
    for z in range(91,101):
        for x in (35,43):
            if x==35 and 95<=z<=97:
                hut(x,3,z,TIMBER)
                continue
            for y in (1,2,3):
                if x==43 and z in (94,95) and y==2:
                    hut(x,y,z,'light_gray_stained_glass')
                else:
                    hut(x,y,z,TIMBER if y==3 or z in (93,98) and y>1 else WALL)

    # Split roof: low, parallel sloping sections. High eaves around clerestory only.
    for z in range(89,102):
        for x in range(35,44):
            y={35:4,36:4,37:4,38:5,39:6,40:6,41:6,42:5,43:4}[x]
            hut(x,y,z,SLATE)
            if z in (90,101) and y>4:
                for under in range(4,y):hut(x,under,z,TIMBER)
    for x in (33,34):
        for z in range(93,100):
            hut(x,3+(x==34),z,SLATE)
            if z in (93,99) or x==33:
                for y in range(1,3):hut(x,y,z,WALL if y==1 else BOARD)
    for x,z,b in [(36,93,'barrel'),(36,94,'crafting_table'),(42,91,'spruce_slab'),(42,92,'spruce_slab'),
                  (36,100,BRICK),(42,100,BRICK),(34,94,'barrel'),(34,98,'barrel')]:
        hut(x,1,z,b)
    for x,z in ((36,100),(42,100)):
        hut(x,2,z,LIGHT)
    # Stepped portal canopy braces against jambs and keeps the dry threshold legible.
    for z in (102,103):
        for x in range(37,42):
            hut(x,4 if z==102 else 3,z,SLATE)
        for x in (37,41):
            for y in range(min(0,surface[(x,z)]-deck),0):hut(x,y,z,ROUGH)
            for y in (0,1,2):hut(x,y,z,TIMBER if y else WALL)
    # A short ridge vent on the high side breaks the long roof silhouette.
    for z in range(92,98):
        hut(40,7,z,SLATE)
        if z in (92,97):hut(41,7,z,TIMBER)
    # Survey mark is built into the jamb, never in front of the door.
    hut(37,1,101,MARK)

    # Distinct threshold at center landing. Blend at most two cells onto trail.
    for z in (102,103):
        normal=surface[(39,z)]
        target=deck+max(-1,min(1,normal-deck))
        for x in range(38,41):
            for y in range(min(target,surface[(x,z)]),target):set_('refuge',x,y,z,ROUGH)
            set_('refuge',x,target,z,BRICK if z==102 else BED)
            for y in (target+1,target+2):set_('refuge',x,y,z,'air')

    # Two authored fins. Every column keys into the real terrain; gap is not
    # drilled and all y above the local surface are capped by the map budget.
    # Tuples are x, z, height. No random foliage/geology scatter.
    heights=[
        (23,30,1),(24,29,2),(24,30,5),(24,31,6),(24,32,7),(24,33,6),(24,34,4),
        (25,29,3),(25,30,6),(25,31,8),(25,32,9),(25,33,8),(25,34,6),(25,35,4),
        (26,30,3),(26,31,7),(26,32,7),(26,33,6),(26,34,4),(26,35,2),
        (27,31,2),(27,32,3),(27,33,2),(27,34,1),
        (29,31,1),(29,32,2),(29,33,4),(29,34,6),(29,35,4),
        (30,32,2),(30,33,4),(30,34,5),(30,35,4),(30,36,2),
        (31,33,1),(31,34,2),(31,35,2)]
    for x,z,h in heights:
        start=surface[(x,z)]
        if start>Y_CAP-1:
            continue
        for offset in range(0,min(h,Y_CAP-start)+1):
            yy=start+offset
            # Weathering is a continuous tilted exposure band, not random color hits.
            band=yy+(z-32)//2-(x-25)//3
            material=('andesite' if offset<=1 and band<69 else
                      'terracotta' if band in (72,73) else
                      'dripstone_block' if band==75 and offset>=4 else
                      'granite')
            set_('split_fin',x,yy,z,material)
    return {'walkway_x':39,'door':(39,deck+1,101),'floor':deck,
            'write_count':counts,'max_y':Y_CAP,'art':('refuge','split_fin')}


def validate():
    """Block-level checks, independent of the map caller; test flat and sloping benches."""
    for slope in (0,1):
        cols={}
        def top(x,z):return (53+slope*(z-100)//7) if z>70 else (67+(x-25)//3)
        def put(x,y,z,b):cols[x,y,z]=b
        result=architecture(put,top)
        assert result['floor']==top(39,101)
        assert max(y for x,y,z in cols)<=Y_CAP
        for z in range(92,107):
            floor=(result['floor'] if z<102 else top(39,z))
            for y in (floor+1,floor+2):
                assert cols.get((39,y,z),'air')=='air',(39,y,z,cols.get((39,y,z)))
        # The gap between wings survives. At least one fin exceeds refuge roof by 11 blocks.
        assert all(x!=28 for x,y,z in cols if z in FIN_Z and y>65)
        assert any(z in FIN_Z and y>=result['floor']+17 for x,y,z in cols)
        # Isolated scope: known, no terrain/platform casts outside defined footprints aside from 2-cell ramp.
        assert all((x in REFUGE_X and z in range(89,104)) or (x in FIN_X and z in FIN_Z) for x,y,z in cols)
    print('PASS: two original landmarks; 2-high refuge route, legal footprints, visible fin split and Y78 ceiling.')


if __name__=='__main__':
    validate()
