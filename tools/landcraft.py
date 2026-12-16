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
    """Three different ruined civic complexes, with legible structural load paths."""
    p,q=writer(r,'altar',put,box)
    stone,trim=STONE[r],TRIM[r]
    def pier(u,v,h,mat=stone):
        q(u-2,0,v-2,u+2,1,v+2,stone)
        q(u-1,2,v-1,u+1,h-1,v+1,mat)
        q(u-2,h,v-2,u+2,h,v+2,trim)
    def arch(u,v,U,V,h,mat=stone):
        # A lintel with a corbelled underside, supported by the paired piers.
        if u==U:
            for j in range(v+2,V-1):
                d=min(j-v,V-j)
                q(u-1,h-min(3,d//2),j,u+1,h+1,j,mat)
        else:
            for j in range(u+2,U-1):
                d=min(j-u,U-j)
                q(j,h-min(3,d//2),v-1,j,h+1,v+1,mat)
    if r==0:
        # Alpine monastery: processional stair, long nave, two damaged
        # buttressed aisles and a high broken apse. Snow lies on ledges.
        q(-16,-3,-25,16,0,23,'stone_bricks')
        for side in (-1,1):
            for i,v in enumerate((-20,-9,2,13)):
                u=side*13;h=(15,15,12,8)[i] if side<0 else (15,12,7,5)[i]
                pier(u,v,h,'stone_bricks')
                q(side*17-1,0,v-2,side*17+1,4,v+2,'andesite')
                q(min(u,side*17),3,v-1,max(u,side*17),6,v+1,'stone_bricks')
                if i<2:arch(u,v,u,(-9,2)[i],h-1)
                for a in range(-1,2):p(u+a,h+1,v,'snow_block')
            for v in range(-24,-12):
                q(side*16,1,v,side*16,7,v,'stone_bricks')
                if v%5==0:q(side*16,3,v,side*16,5,v,'air')
        # Polygonal apse with tall windows and broken stone ribs.
        for u in range(-12,13):
            v=-24+abs(u)//4
            h=16-abs(u)//3-(4 if 4<=u<=7 else 0)
            q(u,1,v,u,h,v,'stone_bricks')
            if abs(u) in (3,4,8,9):q(u,5,v,u,11,v,'air')
        for side in (-1,1):
            for j in range(12):
                u=side*(13-j);v=-19
                y=15+j//2
                q(u,y,v-1,u,y+1,v+1,'calcite')
                if side<0:q(u,y,v-5,u,y,v-2,'stone_bricks')
        # Altar plinth sits behind the clear interaction aisle.
        q(-5,1,-19,5,2,-14,'polished_andesite')
        q(-3,3,-18,3,3,-15,'calcite')
        # Weathered wing relief on the back wall, no floating decorations.
        for side in (-1,1):
            for j in range(1,10):
                p(side*j,7+j//3,-21+abs(j)//4,'calcite')
        p(0,4,-16,'sea_lantern')
        for u in range(-15,16):
            for v in range(15,23):
                if (u+2*v)%11==0:p(u,0,v,'cracked_stone_bricks')
    elif r==1:
        # Storm observatory and basilica: west gallery, surviving copper
        # lantern tower, open eastern courtyard, stone catchment drains.
        q(-22,-3,-23,22,0,20,'mossy_stone_bricks')
        for side in (-1,1):
            for i,v in enumerate((-18,-6,6,17)):
                u=side*15;h=(14,14,12,8)[i] if side<0 else (12,7,5,4)[i]
                pier(u,v,h)
                if side<0 and i<2:arch(u,v,u,(-6,6)[i],h-1)
        q(-21,1,-22,-21,7,17,'stone_bricks')
        for v in (-16,-4,8):q(-21,3,v-1,-21,6,v+1,'air')
        q(-20,8,-21,-16,8,7,'dark_oak_planks')
        for v in (-18,-6,6):
            q(-21,9,v,-15,9,v,'oxidized_cut_copper')
        # Tower is a hollow structure with doorway and open upper windows.
        for y in range(1,23):
            for u in range(7,18):
                for v in range(-24,-13):
                    if u not in (7,17) and v not in (-24,-14):continue
                    if y<=4 and v==-14 and 10<=u<=14:continue
                    if 15<=y<=19 and ((u in (7,17) and -21<=v<=-17) or (v in (-24,-14) and 10<=u<=14)):continue
                    if y>19 and u>13 and v>-19:continue
                    p(u,y,v,'mossy_stone_bricks' if y<13 else 'stone_bricks')
        q(6,23,-25,18,23,-13,'oxidized_cut_copper')
        q(8,24,-23,16,24,-15,'waxed_cut_copper')
        q(10,25,-21,14,25,-17,'oxidized_cut_copper')
        p(12,26,-19,'lightning_rod')
        for u in (-11,0,11):
            q(u,1,-21,u,7,-20,'stone_bricks')
        q(-9,1,-20,5,2,-16,'tuff_bricks')
        q(-3,3,-19,3,3,-16,'oxidized_cut_copper')
        p(0,4,-17,'lantern')
        for v in range(-17,19):
            p(-19,0,v,'oxidized_copper')
            p(19,0,v,'moss_block')
    else:
        # Sun terrace: processional entrance flanked by ruined pylons,
        # shaded colonnade, three high masonry terraces and a votive shrine.
        q(-23,-3,-24,23,0,21,'cut_red_sandstone')
        for side in (-1,1):
            u=side*17
            for y in range(1,13):
                inset=y//5
                q(u-5+inset,y,16+inset,u+5-inset,y,21-inset,'red_sandstone' if y%4 else 'cut_red_sandstone')
            q(u-4,13,17,u+4,13,20,'cut_red_sandstone')
            for i,v in enumerate((-12,-3,6)):
                pier(side*19,v,(9,8,5)[i],'cut_red_sandstone')
                if i<1:arch(side*19,v,side*19,-3,8,'cut_red_sandstone')
            q(side*22,1,-21,side*22,5,12,'red_sandstone')
        # Back terraces use thick battered walls, with central stair.
        for step in range(6):
            q(-18+step*2,step+1,-24,-5,step+1,-14-step,'cut_red_sandstone')
            q(5,step+1,-24,18-step*2,step+1,-14-step,'cut_red_sandstone')
            q(-4,step+1,-14-step,4,step+1,-13-step,'smooth_red_sandstone')
        q(-8,7,-24,8,7,-19,'polished_blackstone_bricks')
        for u in (-7,7):q(u-1,8,-23,u+1,13,-20,'cut_red_sandstone')
        q(-8,14,-24,8,14,-19,'red_sandstone')
        q(-6,15,-23,6,15,-20,'cut_red_sandstone')
        for side in (-1,1):
            for j in range(1,7):p(side*j,10+j//3,-24,'polished_blackstone')
        q(-3,8,-23,3,8,-21,'polished_blackstone')
        p(0,9,-22,'shroomlight')
        for v in range(-8,16):
            for u in (-12,12):p(u,0,v,'chiseled_red_sandstone')
    # All routes meet the open processional court at the existing altar anchor.
    for u in range(-3,4):
        for v in range(0,22):p(u,0,v,trim if abs(u)==3 else stone)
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
