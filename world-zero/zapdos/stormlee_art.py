"""Stormlee Sanctuary, Zapdos: relative-coordinate dormant art only.
Natural floor below a low weather shed on the lee of a basalt shear.
No activation, hazards, command blocks, entities, assets or legacy terrain.
"""
from collections import deque

ORIGIN=(132,88,113)
YAW=-79
PITCH=-3
LOCAL_EXIT=(13,0,8)
LOCAL_SERVICES={
    "Rain Gauge":(-7,0,-8),
    "Stormkeeper's Bench":(-1,0,-8),
    "Levee Desk":(7,0,6),
}
BOUNDS=(-13,13,-14,14)
BASE='cobbled_deepslate'
STONE='tuff'
STRATA='polished_basalt'
ASH='polished_andesite'
SLATE='deepslate_tiles'
WOOD='dark_oak_planks'
BEAM='stripped_dark_oak_log'
PATINA='waxed_weathered_copper'
OLD='waxed_oxidized_copper'
FRESH='waxed_exposed_copper'
AMBER='orange_stained_glass'
WETGLASS='cyan_stained_glass'
LAMP='lantern'

# Zag left as the building hugs the west shear; outward steps are offset to SE.
# One line per z. Not a circular temple podium.
FOOTPRINT=(
    (-14,-10,-4),(-13,-12,-2),(-12,-13,0),(-11,-13,2),(-10,-13,7),
    (-9,-13,8),(-8,-13,10),(-7,-13,11),(-6,-13,11),(-5,-13,11),
    (-4,-13,12),(-3,-12,12),(-2,-12,12),(-1,-12,12),(0,-12,12),
    (1,-12,12),(2,-12,12),(3,-12,12),(4,-12,12),(5,-11,12),
    (6,-11,12),(7,-10,13),(8,-9,13),(9,-9,13),(10,-8,11),
    (11,-7,10),(12,-6,8),(13,-4,7),(14,-2,6))
# z, x left/right eave and slack. A long low fly roof folds into a higher
# skin in the north-east; front and trailing edges are intentionally unequal.
RAINFOLD=(
    (-10,-9,3,0),(-9,-10,7,0),(-8,-11,9,0),(-7,-11,10,1),
    (-6,-12,11,1),(-5,-12,11,1),(-4,-12,11,1),(-3,-12,11,1),
    (-2,-12,11,0),(-1,-12,10,0),(0,-12,10,0),(1,-12,10,0),
    (2,-11,9,0),(3,-11,9,0),(4,-10,9,0),(5,-10,8,0),
    (6,-9,8,0),(7,-7,7,0),(8,-5,4,0))
# x, z, rise. Upper stripe steps north to break the flat line.
MANTLE=((4,-10,10),(5,-10,11),(6,-10,12),(7,-10,13),(8,-10,13),
        (9,-10,12),(10,-10,11),(11,-9,10),(11,-8,11),(11,-7,12),
        (11,-6,12),(11,-5,11),(11,-4,10),(11,-3,9),(10,-3,9))
# A separate shorter side ridge opposes it, not a symmetrical second tower.
MANTLE2=((8,-6,8),(9,-6,9),(10,-6,10),(10,-5,10),(9,-5,9),(8,-4,8),(7,-4,7))


def architecture(put,top,*,anchor=ORIGIN):
    ax,ay,az=anchor
    local={}
    extent={(x,z) for z,a,b in FOOTPRINT for x in range(a,b+1)}
    def write(x,y,z,b):
        assert BOUNDS[0]<=x<=BOUNDS[1] and BOUNDS[2]<=z<=BOUNDS[3] and -7<=y<=15, (x,y,z,b)
        local[x,y,z]=b
    def col(x,z,y0,y1,b):
        for y in range(y0,y1+1):write(x,y,z,b)
    def stone(x,z):
        return top(x+ax,z+az)-ay
    def floor(x,z,b):
        write(x,-1,z,b)
    def wloc(p):
        return p[0]+ax,p[1]+ay,p[2]+az

    # Substructure touches natural terrain. Only safe floor and its little
    # transition ramps are graded; the west rock face is not excavated.
    for x,z in sorted(extent):
        edge=any((x+dx,z+dz) not in extent for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)))
        for y in range(max(-7,min(-1,stone(x,z))),-1):
            if edge or y>=-3:write(x,y,z,BASE if edge else STONE)
        floor(x,z,BASE if edge else ASH if -6<=x<=7 and -4<=z<=5 else STONE)
        for y in range(0,min(4,stone(x,z))+1):write(x,y,z,'air')
    for z in range(-8,8):
        for x in range(-9,-4):
            if (x,z) in extent:floor(x,z,WOOD)
    for z in range(6,10):
        for x in range(0,13):
            if (x,z) in extent:floor(x,z,'stone_bricks')
    for z in range(7,10):
        floor(13,z,'stone_bricks')
    for x,z in ((-6,5),(-5,5),(-4,6),(-3,6),(-2,7),(-1,7),(0,8),(2,8),(4,8),
                (6,8),(8,8),(11,8),(12,8)):
        floor(x,z,WOOD)

    # Low basalt shear-facing wall, asymmetric vents and a separate
    # braced workshop threshold. Dry structural material, no game lightning rods.
    buttresses={-11:4,-10:5,-9:6,-8:6,-7:7,-6:7,-5:6,-4:6,-3:5,
                -2:5,-1:5,0:5,1:5,2:4,3:4,4:3,5:3,6:2}
    for z,h in buttresses.items():
        x=-11 if z<-6 else -12 if z<=1 else -11
        col(x,z,0,h,STRATA)
        col(x+1,z,0,1,BASE)
        if z in (-9,-6,-3):col(x+2,z,2,h-2,BEAM)
    for x,z,h in ((-8,-11,5),(-5,-11,4),(-9,-12,4),(-11,-12,3),(-3,-10,4),
                  (-1,-10,4),(1,-10,4),(3,-9,3),(5,-9,3),(7,-8,3),(9,-7,3)):
        col(x,z,0,h,BASE if x<0 else STRATA)
    for x,z,h in ((-8,-8,6),(-6,-7,7),(-1,-8,8),(2,-8,8),(6,-7,7),
                  (-7,5,6),(-3,5,7),(4,5,6),(7,4,5)):
        col(x,z,0,1,BASE)
        col(x,z,2,h,BEAM)

    # Fly roof over occupied hall; the low lip hangs inward at the windward
    # side, while a clear-height east sight slot opens to the meadow.
    for z,left,right,lift in RAINFOLD:
        for x in range(left,right+1):
            y=(5 if x<=-9 else 6 if x<=-6 else 7 if x<=-3 else
               8 if x<=2 else 7 if x<=5 else 6 if x<=8 else 5)+lift
            roof=PATINA if z in (-9,-8,-7,-6,-5,-4) and x in range(0,right) else SLATE
            write(x,y,z,roof)
            if (x==left and z<4) or (z in (-8,-2,4) and x in(-7,-4,1,5,7)):
                write(x,y-1,z,BEAM)
    # One angled rear span weight, not repeated statues.
    for x,z,y in ((-10,-9,5),(-9,-9,6),(-8,-8,6),(-7,-8,7),(-6,-7,7),(-5,-7,8),
                  (1,-8,8),(2,-7,8),(3,-6,8),(4,-5,8),(5,-4,7),(6,-3,7)):
        write(x,y,z,BASE if x<0 else BEAM)
    # Slanted ridge above the eaves: copper plates overlap onto a stone core.
    # They are purely visual, not in-world lightning/automation blocks.
    for x,z,y in MANTLE:
        col(x,z,6,y-1,STRATA)
        write(x,y,z,FRESH if (x,z) in ((6,-10),(7,-10),(10,-10)) else PATINA)
        if y>=10:write(x,y-1,z,OLD)
    for x,z,y in MANTLE2:
        col(x,z,6,y-1,SLATE)
        write(x,y,z,OLD)
    for x,z,y in ((9,-8,8),(10,-8,9),(10,-7,10),(10,-6,11),(9,-4,9),(8,-4,8)):
        write(x,y,z,PATINA)
    # Open horizontal east prospect and side shutters with real gaps.
    for z,h in ((-6,4),(-5,3),(-4,4),(-3,3),(3,2),(4,3),(5,2)):
        col(9,z,0,1,BASE)
        for y in range(2,h+1):
            write(9,y,z,BEAM if z in (-6,-4,4) else AMBER)
    for z in range(-2,4):
        for x in (9,10,11,12):
            for y in range(0,4):write(x,y,z,'air')
    for z in (-6,-5,-4,-3):
        floor(8,z,'waxed_weathered_cut_copper')
    # Narrow pair of lamplit columns frames but does not visually cage exit.
    for x,z,h in ((9,6,3),(10,5,4),(11,6,2),(12,10,2)):
        col(x,z,0,h-1,BASE)
        write(x,h,z,BEAM if z<6 else PATINA)
    write(10,1,6,ASH);write(10,2,6,LAMP)
    write(11,1,10,ASH);write(11,2,10,LAMP)
    # Static wind-reading weight at the right edge of the first vista. It
    # never closes the open east threshold or conducts game lightning.
    for y in range(0,3):write(10,y,4,BASE if y<2 else PATINA)
    write(11,2,4,FRESH);write(11,3,4,OLD)
    write(10,3,4,BEAM)
    # The weather reader sits to the left of the first east-facing view.
    # A hanging amber glass weight and copper scales contrast the open meadow
    # without becoming a central altar or an obstacle in the departure lane.
    col(8,-3,0,3,STRATA)
    write(8,4,-3,BEAM)
    write(7,4,-3,BEAM)
    write(7,3,-3,FRESH)
    write(7,2,-3,AMBER)
    write(7,1,-3,PATINA)
    write(8,2,-2,PATINA)
    write(8,1,-2,OLD)
    # Work-side floor seam, away from the initial dry pad.
    for x,z in ((7,4),(8,4),(9,4),(10,4),(11,5),(12,6)):
        floor(x,z,'waxed_weathered_cut_copper')

    # Sheltered catchment: sealed behind glass, not running flood water.
    # Dark lips and a pale inspection ledge distinguish a working basin.
    for x in range(-10,-6):
        for z in range(-12,-8):
            floor(x,z,WETGLASS if z in (-11,-10) and x in (-9,-8) else BASE)
            if z in (-12,-9) or x in (-10,-7):
                write(x,0,z,STRATA)
    for x,z,h in ((-10,-11,2),(-10,-10,3),(-10,-9,4),(-9,-11,5),(-9,-10,5)):
        col(x,z,1,h,PATINA)
    write(-8,0,-8,ASH)
    write(-8,1,-8,AMBER)
    write(-8,2,-8,LAMP)
    # Timber work cleat and heavy inspection shelf north of the walk lane.
    for x,z,b in ((-3,-10,'barrel'),(-2,-10,'fletching_table'),(-1,-10,'bookshelf'),
                  (0,-10,'barrel'),(-2,-9,WOOD),(-1,-9,'crafting_table'),(0,-9,WOOD),
                  (1,-9,'loom'),(2,-9,'barrel')):
        write(x,0,z,b)
    for x,z in ((-5,-8),(1,-8),(5,5)):
        write(x,0,z,ASH);write(x,1,z,LAMP)
    # Road desk holds a chart table and seats outside direct circulation.
    write(8,0,5,'cartography_table')
    write(8,1,5,LAMP)
    write(6,0,5,'spruce_slab');write(7,0,5,'bookshelf')
    write(11,0,5,'spruce_trapdoor')

    # Keep all safe pad and dry journey tests independent of furnishings.
    # The small turn through the shelter is part of the designed reveal.
    for x in range(-2,3):
        for z in range(-2,3):
            floor(x,z,'stone_bricks')
            col(x,z,0,3,'air')
    for z in range(3,9):
        for x in (1,2,3):col(x,z,0,4,'air')
    for x in range(3,14):
        for z in (7,8,9):
            floor(x,z,'stone_bricks')
            col(x,z,0,3,'air')
    for x,y,z in LOCAL_SERVICES.values():
        floor(x,z,ASH);col(x,z,0,2,'air')
    for (x,y,z),b in sorted(local.items()):put(*wloc((x,y,z)),b)
    return dict(name="Stormlee Sanctuary", anchor=anchor,yaw=YAW,pitch=PITCH,
                southeast=wloc(LOCAL_EXIT),services={k:wloc(p) for k,p in LOCAL_SERVICES.items()},
                written_voxels=len(local),art_only=True)


def selftest():
    extent={(x,z) for z,a,b in FOOTPRINT for x in range(a,b+1)}
    for relocated,rough in ((False,False),(False,True),(True,True)):
        a=(21,71,43) if relocated else ORIGIN
        x0,y0,z0=a
        live={}
        def test_top(x,z):return y0-1 if not rough else y0-1+((x*3+z)%3)-1
        info=architecture(lambda x,y,z,b:live.__setitem__((x-x0,y-y0,z-z0),b),test_top,anchor=a)
        assert info['anchor']==a and info['art_only'] and info['written_voxels']>1700
        assert not {'water','lava','lightning_rod','fire'}&set(live.values())
        safe={'stone_bricks',WOOD,STONE,ASH,BASE,'waxed_weathered_cut_copper',WETGLASS}
        def at(x,y,z):
            return live.get((x,y,z),'air' if y+y0>test_top(x+x0,z+z0) else BASE)
        def walk(p):
            x,z=p
            return (x,z) in extent and at(x,-1,z) in safe and all(at(x,y,z)=='air' for y in (0,1))
        reached={(0,0)}
        q=deque(reached)
        while q:
            x,z=q.popleft()
            for p in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
                if p not in reached and walk(p):reached.add(p);q.append(p)
        assert len(reached)>260, len(reached)
        for x,y,z in (LOCAL_EXIT,*LOCAL_SERVICES.values()):
            assert (x,z) in reached,(x,z)
        for x in range(-2,3):
            for z in range(-2,3):
                assert walk((x,z)) and at(x,-1,z)=='stone_bricks'
                assert all(at(x,y,z)=='air' for y in range(4))
        assert max(y for x,y,z in live)==13
        assert sum(b==FRESH for b in live.values())>=3
    print('PASS Stormlee art: fixed/relocated origins, dry 5x5 spawn 4 high, connected SE exit and three services, no hazard blocks.')

if __name__=='__main__':
    selftest()
