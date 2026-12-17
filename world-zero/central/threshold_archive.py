"""Dormant neutral ruin. Local y=0 is the paved support plane, not a realm anchor."""
from collections import deque

LOCAL_BOUNDS = (-23, 24, -5, 10, -21, 22)
NAME = "Threshold Archive"
# Every socket is the last supported foot position (no continuation beyond bounds yet).
SOCKETS = {"west": (-23, 1, -8), "east": (24, 1, -3), "south": (2, 1, 22)}
SAGE = (-2, 1, -11)
COURT = (1, 1, -3)
CAMERAS = {
    "South arrival": ((2.5, 2.62, 17.5), (1, 3, -10)),
    "Western aqueduct": ((-20.5, 2.62, -7.5), (-3, 2.4, -9)),
    "Eastern wagon road": ((22.5, 2.62, -2.5), (4, 3, -7)),
    "Working archive": ((1.5, 2.62, -8.5), (-3, 2.25, -13)),
    "Return over the gauge": ((3.5, 2.62, -8.5), (2, 2, 15)),
}

def design():
    b, road = {}, set()
    def put(x,y,z,m):
        x0,x1,y0,y1,z0,z1 = LOCAL_BOUNDS
        assert x0<=x<=x1 and y0<=y<=y1 and z0<=z<=z1,(x,y,z,m)
        b[x,y,z]=m
    def box(x0,x1,y0,y1,z0,z1,m):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1):
                    put(x,y,z,m)
    def pave(z,l,r,t, trim=None):
        for x in range(l,r+1):
            put(x,-1,z,'cobbled_deepslate')
            put(x,0,z,trim if trim and x in (l,r) else t)
            road.add((x,z))
    ash,stone,brick = 'andesite','tuff','tuff_bricks'
    flag,slate,copper = 'polished_tuff','cobbled_deepslate','oxidized_copper'
    for z,l,r in [
        (22,0,4),(21,0,4),(20,0,4),(19,0,4),(18,-1,4),(17,-2,4),
        (16,-3,4),(15,-3,4),(14,-3,3),(13,-4,3),(12,-4,3),
        (11,-4,3),(10,-3,3),(9,-4,3),(8,-4,3),(7,-5,4),
        (6,-6,6),(5,-7,8),(4,-8,10),(3,-9,10),(2,-9,11),
        (1,-9,12),(0,-9,12),(-1,-8,12),(-2,-8,12),(-3,-8,11),
        (-4,-8,11),(-5,-8,10),(-6,-8,9),(-7,-9,9),(-8,-8,9),
        (-9,-8,8),(-10,-8,8),(-11,-7,8),(-12,-7,8),(-13,-7,8),
        (-14,-7,8),(-15,-7,8),(-16,-7,8),(-17,-7,8),(-18,-7,8),
    ]:
        pave(z,l,r,flag,ash)
    for z,l,r in [
        (-12,-15,-11),(-11,-19,-9),(-10,-23,-8),(-9,-23,-7),
        (-8,-23,-7),(-7,-23,-7),(-6,-18,-8),(-5,-14,-8)
    ]: pave(z,l,r,brick,ash)
    for z,l,r in [
        (-6,14,20),(-5,11,24),(-4,10,24),(-3,10,24),(-2,10,24),
        (-1,11,24),(0,12,21),(1,12,17)
    ]: pave(z,l,r,stone,ash)
    # The eastern spine is a cart way: parallel wear bands terminate at court.
    for x,zs in [(x,(-4,-2)) for x in range(13,25)]:
        for z in zs: put(x,0,z,flag)
    # South stair-shaped retaining wing, undercut at the approach bend.
    for x,z,h in [(-7,14,1),(-6,15,2),(-6,13,2),(-7,12,3),(-7,11,3),
                  (-8,10,3),(-8,9,2),(-8,8,1),(-9,7,1),(5,16,1),
                  (5,15,1),(4,14,2),(4,13,2),(4,12,2),(4,11,1),(4,10,1)]:
        box(x,x,-2,h,z,z,stone)
        put(x,h,z,brick)
    # Gravity cistern. Covered race and open blue inspection window mark water as
    # infrastructure rather than an ornamental moat. No fluid hazard in slice.
    box(5,13,-5,-5,8,17,slate)
    box(5,13,-4,0,8,8,stone)
    box(5,5,-4,0,9,17,brick)
    box(13,13,-4,1,9,17,stone)
    box(6,12,-4,0,17,17,stone)
    box(6,12,-4,-4,9,16,'cyan_terracotta')
    box(6,11,-3,-3,9,16,'blue_stained_glass')
    for z,d in [(8,1),(9,1),(10,0),(11,0),(12,0),(13,1),(14,1),(15,1),(16,0),(17,0)]:
        put(5,d,z,brick)
    for x,z in [(6,8),(8,8),(11,8),(12,9),(12,13),(8,17)]:
        for y in range(-4,0): put(x,y,z,ash)
    # Intake face turns into a separate west approach arch. Two visible ribs
    # have different surviving spans; the cart approach remains entirely open.
    for x,z,h in [(-20,-11,2),(-18,-12,3),(-17,-13,4),(-16,-13,4),
                  (-14,-14,5),(-12,-14,5),(-10,-15,4),(-9,-15,3)]:
        box(x,x,-2,h,z-1,z,stone)
        put(x,h,z,brick)
    for dz in (-1,0,1):
        box(-16,-16,1,5,-12+dz,-12+dz,brick)
        box(-16,-16,1,5,-5+dz,-5+dz,brick)
        box(-16,-16,4,6,-11+dz,-11+dz,brick)
        box(-16,-16,4,6,-6+dz,-6+dz,brick)
    for y,z,material in [(5,-10,stone),(5,-9,brick),(5,-8,brick),(5,-7,stone),
                         (6,-10,brick),(6,-9,copper),(6,-8,copper),(6,-7,brick)]:
        box(-17,-15,y,y,z,z,material)
    # Archive carved as a tall north gable + a low south-facing, repaired lean-to.
    # Broad facade opening: x=-2..4 and site circulation stay free until canopy.
    for x,z0,z1,h in [(-8,-19,-9,5),(9,-19,-10,5),(-7,-19,-19,6),
                      (-6,-19,-19,7),(-5,-19,-19,7),(-4,-19,-19,8),
                      (-3,-19,-19,9),(-2,-19,-19,9),(-1,-19,-19,10),
                      (0,-19,-19,10),(1,-19,-19,9),(2,-19,-19,8),
                      (3,-19,-19,8),(4,-19,-19,7),(5,-19,-19,7),
                      (6,-19,-19,6),(7,-19,-19,6),(8,-19,-19,5)]:
        box(x,x,-2,h,z0,z1,stone)
        box(x,x,h,h,z0,z1,brick)
    for z in (-18,-14,-10):
        for x in (-8,9): box(x,x,1,5,z,z,brick)
    for x in (-7,-6,-5,6,7,8):
        box(x,x,1,4,-9,-9,brick if x in (-7,8) else stone)
    # Loss of the west roof is left visible, east held by darker replacement beams.
    for x,z0,z1,y in [(-7,-18,-16,5),(-6,-18,-15,6),(-5,-18,-15,7),
                      (-4,-18,-14,8),(-3,-18,-13,8),(-2,-18,-11,9),
                      (-1,-18,-10,9),(0,-18,-10,9),(1,-18,-10,8),
                      (2,-18,-10,8),(3,-18,-10,7),(4,-18,-10,7),
                      (5,-18,-10,6),(6,-18,-10,6),(7,-18,-10,5),(8,-18,-10,5),
                      (9,-18,-10,5),(10,-16,-15,4)]:
        box(x,x,y,y,z0,z1,'cut_copper' if x in (0,3,5,6) else 'weathered_cut_copper')
    for z in (-16,-10):
        box(-7,8,5,5,z,z,'stripped_dark_oak_log')
    box(-6,7,4,4,-9,-9,'dark_oak_planks')
    for x in (-6,6): box(x,x,1,4,-8,-8,'stripped_dark_oak_log')
    for x,z in [(-5,-10),(5,-15),(4,-8)]: put(x,3,z,'lantern')
    # Unlit recovery benches, pasted records and spare tile south of catalog desk.
    box(-7,-6,1,2,-17,-14,'bookshelf')
    box(-6,-4,1,1,-16,-16,'dark_oak_planks')
    box(-5,-5,2,2,-16,-16,'lectern')
    box(-3,-2,1,1,-13,-13,'stripped_dark_oak_log')
    put(-3,2,-13,'lectern')
    put(-6,1,-12,'barrel')
    box(6,7,1,1,-15,-12,'spruce_planks')
    put(7,1,-17,'barrel')
    put(8,1,-12,'barrel')
    # North aperture & weather gauge column: no hollow visible from occupied desk.
    for x,y in [(-1,5),(-1,6),(0,5),(0,6)]:
        put(x,y,-19,'yellow_stained_glass')
    box(11,11,-2,4,3,3,brick)
    put(11,4,3,copper)
    put(11,2,2,'waxed_exposed_copper')
    for x,z,h in [(16,-6,1),(18,-6,2),(19,-6,1),(22,-6,1),(16,1,1),(17,1,1),
                  (13,3,1),(14,2,1),(-18,-5,1),(-13,-4,1),(-12,-4,2)]:
        box(x,x,-1,h,z,z,stone)
    # Explicit clearance plan. Respect outside landscaping; only overwrite
    # architected feet + head on verified connector/court/desk circulation.
    ways = set()
    def span(x0,x1,z0,z1):
        ways.update((x,z) for x in range(x0,x1+1) for z in range(z0,z1+1))
    span(-23,-9,-9,-7)
    span(-9,-5,-7,-5)
    span(-6,7,-6,-4)
    span(6,24,-4,-2)
    span(1,2,-5,22)
    span(-2,2,-12,-5)
    span(0,2,-17,-8)
    for x,z in ways:
        assert (x,z) in road,(x,z)
        for y in (1,2,3):
            loc=(x,y,z)
            assert loc not in b or b[loc]=='air', ('architecture intruded into corridor',loc,b[loc])
            put(*loc,'air')
    return b,ways


def architecture(put, origin):
    """Emit local dormant geometry translated by origin (x, support-y, z).
    Callback receives exact vanilla keys including air in named corridors.
    Shape borrows no terrain and never writes outside translated LOCAL_BOUNDS.
    The caller joins and grades the three canopy-free sockets; absent untouched
    cells are *not* air commands. Return points are feet, never respawn values.
    """
    ox,oy,oz=origin
    b,_=design()
    def world(p): return tuple(v+d for v,d in zip(p,origin))
    for (x,y,z),m in sorted(b.items()):
        put(x+ox,y+oy,z+oz,m)
    return {"name":NAME,"status":"dormant","sage":world(SAGE),
            "sockets":{key:world(point) for key,point in SOCKETS.items()}}


def verify():
    b,ways=design()
    assert all(b[x,y,z]=='air' for x,z in ways for y in (1,2,3))
    passable=lambda x,z: (x,0,z) in b and all(b.get((x,y,z),'air')=='air' for y in (1,2,3))
    visited={(SAGE[0],SAGE[2])}
    todo=deque(visited)
    while todo:
        x,z=todo.popleft()
        for p in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if p not in visited and passable(*p):
                visited.add(p)
                todo.append(p)
    for x,y,z in [SAGE,COURT,*SOCKETS.values()]:
        assert y==1 and passable(x,z) and (x,z) in visited
    assert ways<=visited
    for eye,look in CAMERAS.values():
        assert passable(int(eye[0]//1),int(eye[2]//1)), eye
    # Require three wide route bands including socket; endpoint traversal is not exposed to the race.
    for name,(x,y,z) in SOCKETS.items():
        for lateral in (-1,0,1):
            assert passable(x+(lateral if name=='south' else 0),z+(lateral if name!='south' else 0))
    translated={}
    mock=lambda x,y,z,m: translated.__setitem__((x,y,z),m)
    metadata=architecture(mock,(547,81,-107))
    assert metadata['sage']==(545,82,-118) and 'anchor' not in metadata and 'realms' not in metadata
    assert len(translated)==len(b) and all(translated[x+547,y+81,z-107]==m for (x,y,z),m in b.items())
    return len(b),len(visited),len(ways)

if __name__=='__main__':
    print("Valid authored voxel, connected support state, and 3-block clear corridor counts:",*verify())
