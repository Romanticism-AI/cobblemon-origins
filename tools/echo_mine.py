"""Authored Articuno level-3 entrance; interior encounter coordinates are unchanged."""
from math import ceil, floor, hypot, sin, cos
from lands import here
from landcraft import writer

# Local coordinates, in walking order. Regional roads meet the first point.
APPROACH=((34,0,26),(23,0,23),(14,0,20),(7,0,17),(2,0,14),(0,0,10),(0,0,5),(0,0,0))
ORE_ACCESS=((9,0,18),(12,0,15),(13,0,12),(9,0,12))
CAMERAS=((27,0,24),(13,0,20),(2,0,14))
MOUTH=(0,2,7)
HOIST=(-9,6,15)
AIRLIKE={'air','short_grass','fern','azure_bluet','allium'}

def approach_points(local=APPROACH):
    return [(x,y+h,z) for u,h,v in local for x,y,z in [here(0,'mine',u,v)]]

def stair_cells():
    """Four-connected centerline; short cuts from rounding diagonals are not valid."""
    result=[]
    for (u,h,v),(U,H,V) in zip(APPROACH,APPROACH[1:]):
        n=max(abs(U-u),abs(V-v))
        for i in range(n+1):
            a,b,c=round(u+(U-u)*i/n),round(h+(H-h)*i/n),round(v+(V-v)*i/n)
            if result and result[-1][0]!=a and result[-1][2]!=c:
                result.append((a,b,result[-1][2]))
            if not result or result[-1]!=(a,b,c):result.append((a,b,c))
    return result

def crosses(cells,i):
    u,h,v=cells[i]
    a,_,b=cells[max(0,i-2)]
    c,_,d=cells[min(len(cells)-1,i+2)]
    dx,dz=abs(c-a),abs(d-b)
    # Offsets across travel direction, not along it. At a diagonal bend
    # check both sides of the step to rule out a pinched transverse seam.
    yield u,v
    if dx>=dz:
        yield u,v-1
        yield u,v+1
    if dz>=dx:
        yield u-1,v
        yield u+1,v

def form(put,box,top=None):
    """Rock failure and a timber load path define the portal, not a freestanding frame."""
    p,q=writer(0,'mine',put,box)
    for v in range(-1,15):
        for u in range(-19,20):
            # One broad retreating wall, broken into oblique scallops, with a heavier
            # eastern glacial slab and a discontinuous narrow ice seam below the cornice.
            mass=19-0.77*(v+1)-abs(u-2)*.48+2.0*sin(u*.33+v*.22)+1.3*cos(u*.63-v*.4)
            if u>5: mass+=2.8
            if mass<2.7:continue
            H=min(22,round(mass))
            q(u,0,v,u,max(1,H-2),v,'andesite' if (5*u+3*v)%11>1 else 'stone')
            p(u,H-1,v,'tuff' if (u+v)%5 else 'gravel')
            p(u,H,v,'snow_block' if (3*u+2*v)%7 not in (0,1) else 'andesite')
            if u>=5 and abs(u-(8+(v+2)//4))<=1 and H>=9:
                q(u,4,v,u,H-2,v,'packed_ice')
                if v in (3,4,8,11):p(u,6,v,'blue_ice')
    # A broad asymmetric scar gives way to the same traversable underground anchor.
    for v in range(-1,16):
        width=4 if v<6 else 5 if v<10 else 7
        head=6 if v<8 else 7
        for u in range(-width,width+1):
            if abs(u)==width and v<9:continue
            p(u,0,v,'gravel' if abs(u)>2 or (u+v)%7==0 else 'andesite')
            q(u,1,v,u,head,v,'air')
    # Existing iron exposures are still at (8|10|12, 0, 11). Their outside
    # working shelf is cut into the eastern flank, restoring access without
    # a hole to the enclosed tunnel or changes to the node coordinates.
    for v in range(10,19):
        lo=8 if v<=13 or v>=16 else 10
        hi=14 if v<=15 else 13
        for u in range(lo,hi+1):
            p(u,0,v,'andesite' if (u+v)%5 else 'gravel')
            q(u,1,v,u,4 if v<=14 else 3,v,'air')
    # Frames follow the local narrowing and do not imitate another temple arch.
    for v,w,H in ((2,4,5),(7,5,6)):
        for u in (-w,w):
            q(u,1,v,u,H,v,'stripped_spruce_log')
            p(u,1,v,'tuff_bricks')
        q(-w,H,v,w,H,v,'spruce_planks')
    for v in (2,7):
        p(-3,4,v,'lantern')
    # Abandoned ore hoist; an asymmetric outline and warm light before any sign.
    # Drained work pad follows the mine elevation (level 70), not a raised platform.
    q(-14,-1,11,-8,0,17,'andesite')
    for u,v,H in ((-13,13,8),(-9,15,7)):
        p(u,1,v,'tuff_bricks')
        q(u,2,v,u,H,v,'stripped_spruce_log')
    q(-13,7,13,-9,7,15,'spruce_planks')
    p(-11,6,14,'chain')
    p(-11,5,14,'lantern')
    p(-14,1,15,'spruce_planks')
    # One irregular gravel spur near the approach. Do not clear off-route
    # boulders or plant/tree silhouettes: the live ground is authoritative.
    cells=stair_cells()
    for i,(u,h,v) in enumerate(cells):
        for U,V in crosses(cells,i):
            if V<=15:continue
            y=h
            if top:
                x,Y,z=here(0,'mine',U,V)
                y=top(x,z)-Y
            p(U,y,V,'gravel' if (U+2*V)%5==0 else 'andesite')
    # Collapsed side storage in the widened t=16..32 reach; a visible rest niche,
    # not a connecting bypass. Keep the central heading and spawn pads intact.
    for u,v in ((-8,-19),(-8,-20),(-7,-20),(-8,-24)):
        p(u,-(abs(v)-6)//3+1,v,'spruce_planks')
    p(-8,-3,-20,'lantern')

def clear_ray(read,eye,target):
    """Conservative eighth-block ray sample; return true only through air/foliage."""
    d=tuple(b-a for a,b in zip(eye,target))
    steps=max(1,ceil(hypot(*d)*8))
    for i in range(1,steps):
        at=tuple(floor(a+b*i/steps) for a,b in zip(eye,d))
        if read(*at) not in AIRLIKE:return False
    return True

def landmark_ray(read,eye,target):
    """Object visibility can end on its occupied target voxel, not before it."""
    d=tuple(b-a for a,b in zip(eye,target))
    steps=max(1,ceil(hypot(*d)*8))
    end=tuple(floor(v) for v in target)
    for i in range(1,steps):
        at=tuple(floor(a+b*i/steps) for a,b in zip(eye,d))
        if at==end:return True
        if read(*at) not in AIRLIKE:return False
    return True

def grade_clear(read,top):
    """Return all blocked stations on the ≥3-wide exterior signed approach."""
    cells=stair_cells()
    old=None;bad=[]
    for i,(u,h,v) in enumerate(cells):
        # The live surface is the road outside and the known floor under the rib.
        y=top(u,v) if v>15 else h
        if old is not None and abs(y-old)>1:bad.append((u,y,v,'step'))
        old=y
        for U,V in crosses(cells,i):
            Y=top(U,V) if V>15 else h
            if abs(Y-y)>1 or read(U,Y,V) in AIRLIKE|{'water'} or any(
                    read(U,Y+j,V) not in AIRLIKE for j in (1,2)):
                bad.append((U,Y,V,'clearance'))
    return bad
