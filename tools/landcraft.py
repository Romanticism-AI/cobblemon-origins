"""Authored site footprints. All encounter coordinates remain in lands.py."""
import math
from lands import here, REALMS
ROCK=('andesite','tuff','red_sandstone')
STONE=('stone_bricks','mossy_stone_bricks','polished_blackstone_bricks')
TRIM=('calcite','oxidized_cut_copper','cut_red_sandstone')

def writer(r,key,put,box):
    def p(u,y,v,mat):
        a,h,b=here(r,key,u,v)
        put(a,h+y,b,mat)
    def q(u,y,v,U,Y,V,mat):
        a,h,b=here(r,key,u,v)
        c,H,d=here(r,key,U,V)
        if y<=Y:box(min(a,c),h+y,min(b,d),max(a,c),H+Y,max(b,d),mat)
    return p,q

def altar(r,put,box,entity,title):
    p,q=writer(r,'altar',put,box)
    stone,trim=STONE[r],TRIM[r]
    if r==0:
        # Glacial processional chapel: buttresses and fractured apse.
        q(-12,-2,-17,12,0,17,stone)
        for side in (-1,1):
            for v in (-13,-6,4):
                u=side*11
                q(u-1,1,v-1,u+1,6 if v<0 else 3,v+1,stone)
                q(u-2,0,v-1,u+2,1,v+1,trim)
            for v in range(-15,8):
                if not -4<=v<=1:q(side*11,1,v,side*11,3 if v<0 else 1,v,stone)
        for u in range(-10,11):
            if 3<u<8:continue
            h=8-abs(u)//3
            q(u,1,-15,u,h,-14,stone)
            p(u,h+1,-15,trim)
        for side in (-1,1):
            for j in range(1,8):
                p(side*j,4+j//2,-13,trim)
                p(side*j,3+j//2,-13,trim)
        q(-2,1,-10,2,2,-8,stone)
    elif r==1:
        # Electrical basilica: surviving west aisle and collapsed east bays.
        q(-14,-2,-16,14,0,15,stone)
        for side in (-1,1):
            for idx,v in enumerate((-12,-5,3,11)):
                u=side*11
                h=(8,8,5,3)[idx] if side<0 else (7,4,2,2)[idx]
                q(u-1,1,v-1,u+1,h,v+1,stone)
                if h>=7:
                    q(u-2,h,v-2,u+2,h,v+2,trim)
                    p(u,h+1,v,'lightning_rod')
        q(-12,7,-12,-10,8,-5,stone)
        q(-11,9,-12,-11,9,-5,trim)
        q(-11,1,-15,11,3,-14,stone)
        q(-7,4,-15,-3,7,-14,stone)
        q(3,4,-15,7,5,-14,stone)
        for u in (-6,-3,0,3,6):p(u,4+int(u==0),-13,trim)
        q(-3,1,-10,3,2,-8,stone)
    else:
        # Desert court: retaining masonry, stepped sun podium and sheltered niches.
        q(-15,-2,-14,15,0,16,stone)
        for side in (-1,1):
            u=side*13
            for v in range(-12,10):
                if not -1<=v<=4:q(u-1,1,v,u+1,2+(v<-4)*2,v,stone)
            for v in (-12,-6,8):q(u-2,1,v-1,u+2,5 if v<0 else 2,v+1,trim)
        q(-12,1,-14,12,3,-12,stone)
        q(-8,4,-14,8,5,-12,trim)
        q(-4,6,-14,4,7,-12,stone)
        for side in (-1,1):
            for j in range(1,7):p(side*j,3+j//2,-11,trim)
        q(-4,1,-10,4,1,-7,trim)
        q(-2,2,-10,2,2,-8,stone)
    for u,v in ((-10,12),(-9,13),(11,9),(12,10),(-12,-11)):p(u,1,v,stone)
    for u in range(-2,3):
        for v in range(-5,16):p(u,0,v,trim if abs(u)==2 else stone)
    p(0,3,-9,('sea_lantern','lantern','shroomlight')[r])
    x,y,z=here(r,'altar')
    entity('marker',x,y+1,z,['or.altar',f'or.altar{r}'])
    title(x,y+5,z,'Altar de '+REALMS[r]+' · /trigger origins set 187','aqua')

def cave(r,key,put,box):
    """Rock chamber with two wide mouths and two traversable fissures."""
    p,q=writer(r,key,put,box)
    radius=27 if key=='grotto' else 23
    rock=ROCK[r]
    main=(r+(key=='den'))%2
    for u in range(-radius,radius+1):
        for v in range(-radius,radius+1):
            theta=math.atan2(v,u)
            d=math.hypot(u,v)+1.6*math.sin(3*theta+r)+1.1*math.cos(5*theta)
            if d>radius+1:continue
            mass=max(1,min(19,round((radius+1-d)*.92+2*math.sin(u*.18)+2)))
            axis_u=abs(v)<=(4 if main==0 else 2)
            axis_v=abs(u)<=(4 if main==1 else 2)
            chamber=d<radius-6 or math.hypot(u,v)<19
            corridor=axis_u or axis_v
            if chamber or corridor:
                # Continuous floor beneath authored spawn pads.
                p(u,0,v,rock)
                head=7+round(1.5*math.cos(u*.2)+math.sin(v*.24)) if chamber else (6 if (axis_u and main==0 or axis_v and main==1) else 4)
                head=max(4,head)
                if d>radius-2 and corridor:
                    q(u,1,v,u,max(mass,head),v,'air')
                    continue
                q(u,1,v,u,head,v,'air')
                q(u,head+1,v,u,max(head+2,mass),v,rock)
                if chamber and (u,v) in ((-8,-8),(8,8)):
                    p(u,head+1,v,('sea_lantern','verdant_froglight','shroomlight')[r])
            else:q(u,1,v,u,mass,v,rock)
            if d>radius-5 and not corridor and mass>4:
                p(u,mass+1,v,('snow_block','moss_block','terracotta')[r])
    for side in (-1,1):
        if main==0:
            for v in (-5,5):
                p(side*(radius-4),1,v,rock)
                p(side*(radius-4),2,v,'lantern')
        else:
            for u in (-5,5):
                p(u,1,side*(radius-4),rock)
                p(u,2,side*(radius-4),'lantern')

def mine_entry(r,put,box):
    p,q=writer(r,'mine',put,box)
    rock,stone=ROCK[r],STONE[r]
    for v in range(2,10):
        q(-4,0,v,4,0,v,'gravel')
        q(-3,1,v,3,5,v,'air')
        if v<=5:
            q(-6,1,v,-4,7,v,rock)
            q(4,1,v,6,7,v,rock)
            q(-3,6,v,3,7,v,rock)
    for u in (-4,4):
        q(u,1,5,u,6,5,stone)
        q(u,1,6,u,3,6,stone)
        p(u,4,6,'lantern')
    q(-4,6,5,4,6,5,stone)
    q(-3,1,1,3,5,1,'air')
