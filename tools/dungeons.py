"""Spatially authored encounter layouts. Runtime anchors are shared with lands.

Three principal layouts per region, plus nine smaller industrial ruins. These
are block geometry, not illustrated markers. Existing gate logic remains in
the datapack. A clear path is never represented by decorative lighting alone.
"""
import math
from lands import here, DATA, EXTRA, seals, resonators, GALLERIES
from landcraft import writer, mine_entry

STONE=('stone_bricks','tuff_bricks','polished_blackstone_bricks')
ROCK=('andesite','deepslate','red_sandstone')
TRIM=('calcite','oxidized_cut_copper','cut_red_sandstone')

def mine(r,put,box,top=None):
    p,q=writer(r,'mine',put,box)
    # writer uses the mine surface Y70; all depths match the runtime anchors.
    for t in range(-1,94):
        floor=-min(13,max(0,(t-6)//3))
        if t<52:
            half=7+int((r==0 and 16<=t<=32) or (r==1 and 27<=t<=45))*3
        else:
            half=20+int(61<=t<=81)*2
        # Different longitudinal profiles: glacial cavern, rail gallery,
        # and salt excavation. The roof closes above the full traversal lane.
        head=(7+int(55<t<85)*3) if r==0 else (6+int(53<t<89)*2) if r==1 else (7+int(57<t<85)*2)
        for u in range(-half-1,half+2):
            q(u,floor-1,-t,u,floor+head+2,-t,ROCK[r])
            if abs(u)>half:continue
            p(u,floor,-t,('gravel','andesite','smooth_red_sandstone')[r])
            q(u,floor+1,-t,u,floor+head,-t,'air')
            if r==1 and abs(u)==1:p(u,floor,-t,'spruce_planks')
            if r==2 and abs(u)>=half-2:p(u,floor,-t,'calcite')
            if abs(u)==half and t%9 in (1,2):
                q(u,floor+1,-t,u,floor+head,-t,STONE[r])
            if t%9==1:
                p(u,floor+head+1,-t,('stripped_spruce_log','dark_oak_log','cut_red_sandstone')[r])
                if abs(u)==3:p(u,floor+head,-t,'sea_lantern')
        # Sidewall geology is attached to the enclosing mass, not stalactites in the lane.
        if t%11==4:
            for side in (-1,1):
                u=side*(half-1)
                q(u,floor+head-2,-t,u,floor+head,-t,('blue_ice','raw_iron_block','calcite')[r])
    if r==0:
        from echo_mine import form
        form(put,box,top)
    else:
        mine_entry(r,put,box)

def local_global(a,y,b,put,box):
    def p(u,h,v,m):put(a+u,y+h,b+v,m)
    def q(u,h,v,U,H,V,m):
        if h<=H:box(a+min(u,U),y+h,b+min(v,V),a+max(u,U),y+H,b+max(v,V),m)
    return p,q

def entry_wall(q,axis,coord,start,end,height,material,gaps):
    # Gaps are explicit doorways, each with a lintel above three clear blocks.
    for t in range(start,end+1):
        low=4 if any(abs(t-c)<=w for c,w in gaps) else 1
        if axis=='x':q(coord,low,t,coord,height,t,material)
        else:q(t,low,coord,t,height,coord,material)

def temple(r,put,box):
    a,y,b=here(r,'temple')
    p,q=local_global(a,y,b,put,box)
    s,t=STONE[r],TRIM[r]
    q(-28,-2,-27,28,0,27,s)
    # Full site footprint with four exits; the approach may be from any trail.
    for side in (-1,1):
        entry_wall(q,'x',side*27,-25,25,5,s,[(0,4),(18,3),(-18,3)])
        entry_wall(q,'z',side*25,-27,27,5,s,[(0,4),(18,3),(-18,3)])
    # All layouts preserve a generous central combat room (24 x 24 blocks).
    if r==0:
        # Coast lighthouse: keeper's wing west, tower northeast, storm-broken jetty south.
        entry_wall(q,'x',-12,-24,24,6,s,[(-16,3),(0,4),(16,3)])
        q(-26,7,-24,-13,7,-7,'spruce_planks')
        for u in range(12,25):
            for v in range(-24,-11):
                if abs(u-18) in (5,6) or abs(v+18) in (5,6):
                    h=15 if abs(u-18)==6 or abs(v+18)==6 else 13
                    q(u,1,v,u,h,v,s)
        q(16,1,-12,20,4,-12,'air')
        q(13,16,-23,23,16,-13,t)
        for u in range(15,22):
            for v in range(-21,-14):
                if abs(u-18)==3 or abs(v+18)==3:p(u,17,v,'light_blue_stained_glass')
        q(14,18,-22,22,18,-14,'dark_prismarine')
        p(18,17,-18,'sea_lantern')
        # Remains of the keeper's quay, connected to the courtyard.
        q(-25,0,18,-13,0,24,'spruce_planks')
        q(12,0,18,25,0,24,'spruce_planks')
        for u in (-24,-14,14,24):q(u,1,23,u,2,23,'spruce_log')
    elif r==1:
        # Archive: transverse vestibule, reading hall, library wings and collapsed roof.
        for side in (-1,1):
            entry_wall(q,'x',side*13,-24,24,7,s,[(-17,4),(0,3),(17,4)])
            for v in (-23,-7,8,22):
                q(side*19-1,1,v-1,side*19+1,7,v+1,s)
                q(side*19-2,7,v-2,side*19+2,7,v+2,t)
            if side<0:q(-26,8,-24,-14,8,5,'dark_oak_planks')
            else:q(14,8,-24,26,8,-9,'dark_oak_planks')
            for v in (-22,-5,6,23):
                q(side*24,1,v-1,side*24,3,v+1,'bookshelf')
        for u in (-8,8):
            q(u,1,-24,u,5,-24,t)
            p(u,6,-24,'lightning_rod')
        q(-12,0,0,12,0,0,t)
    else:
        # Mortuary crypt: a roofed nave with load-bearing arcade and small chapels.
        for side in (-1,1):
            entry_wall(q,'x',side*13,-24,24,8,s,[(-17,4),(0,3),(17,4)])
            for v in (-23,-8,8,23):
                q(side*20-1,1,v-1,side*20+1,7,v+1,s)
                q(side*20-2,7,v-2,side*20+2,7,v+2,t)
            for u in range(14,27):
                rise=8+round(4*math.sin(math.pi*(u-13)/14))
                for v in range(-24,25):
                    if side>0 and 7<v<18:continue
                    p(side*u,rise,v,s)
            for v in (-21,-8,9,22):
                q(side*25,1,v-2,side*25,2,v+2,t)
        # High stepped vault above the combat room, breached at the south.
        for u in range(-12,13):
            roof=10+(12-abs(u))//3
            q(u,roof,-24,u,roof,8,s)
        q(-12,1,-24,-12,10,-24,s)
        q(12,1,-24,12,10,-24,s)
    # Ensure the actual encounter and harvest points are inside open chambers.
    # Localized connections are part of the room plan, not post-hoc teleports.
    anchors=[(x-a,z-b) for x,h,z in resonators(r,1)]
    anchors += [(d['pos'][0]-a,d['pos'][2]-b) for d in DATA if d['r']==r and d['site']=='temple']
    for u,v in anchors:
        q(u-1,1,v-1,u+1,4,v+1,'air')
        p(u,0,v,s)

def peak(r,put,box):
    """Final pilgrimage destinations: distinct monumental silhouettes and usable rooms."""
    a,y,b=here(r,'peak')
    p,q=local_global(a,y,b,put,box)
    s,t=STONE[r],TRIM[r]
    if r==0:
        # Ice cirque: layered moraine and two converging glacial walls,
        # rising away from an open basin rather than rectangular ice props.
        for u in range(-35,36):
            for v in range(-35,-9):
                d=math.hypot((u+3)*.82,(v+2)*1.13)
                ridge=29+3*math.sin(u*.19)+2*math.cos(v*.27)
                if not 22<d<41 or abs(u)<4:continue
                h=max(0,round((1-abs(d-ridge)/13)*15+2*math.sin(u*.35)))
                if not h:continue
                q(u,1,v,u,h,v,'packed_ice')
                if h>5:p(u,h+1,v,'snow_block')
                if h>9 and (u+v)%7==0:p(u,h-1,v,'blue_ice')
        # Ruined pilgrimage gallery follows the left wall.
        for u,v,h in [(-26,-19,9),(-26,-9,8),(-26,2,7),(-26,13,4)]:
            q(u-1,1,v-1,u+1,h,v+1,'stone_bricks')
            q(u-2,h,v-2,u+2,h,v+2,'calcite')
        q(-27,8,-19,-25,8,-9,'stone_bricks')
        q(-27,7,-9,-25,7,2,'stone_bricks')
        q(-11,-1,-13,11,0,13,'andesite')
        q(-6,0,-12,6,0,-8,'calcite')
        q(-4,1,-8,4,2,-6,'stone_bricks')
    elif r==1:
        # Ruined observatory: open circular instrument court, west service
        # wing and a single dominant lightning tower with accessible doorway.
        q(-30,-2,-26,30,0,25,s)
        for u in range(-29,30):
            for v in range(-25,25):
                d=math.hypot(u,v)
                if 20<=d<=22 and abs(u)>5 and abs(v)>5:p(u,0,v,t)
        # The high tower has thick walls, open windows and a roof with copper ribs.
        for h in range(1,32):
            for u in range(-29,-15):
                for v in range(-25,-11):
                    if min(u+29,-16-u,v+25,-12-v)>1:continue
                    if h<=5 and v>=-13 and -25<=u<=-20:continue
                    if 19<=h<=26 and ((u in (-29,-28,-17,-16) and -21<=v<=-16) or (v in (-25,-24,-13,-12) and -25<=u<=-20)):continue
                    if h>26 and u>-19 and v<-20:continue
                    p(u,h,v,s)
        q(-30,32,-26,-15,32,-10,'oxidized_cut_copper')
        q(-27,33,-23,-18,34,-13,'waxed_cut_copper')
        q(-24,35,-20,-21,36,-17,'oxidized_cut_copper')
        p(-23,37,-18,'lightning_rod')
        # Instrument gallery to the east, with empty interior and missing bays.
        for u in (15,28):
            for v in (-23,-11,3):
                q(u-1,1,v-1,u+1,9 if v<0 else 5,v+1,s)
                q(u-2,9 if v<0 else 5,v-2,u+2,9 if v<0 else 5,v+2,t)
        q(15,10,-24,29,10,-12,'oxidized_cut_copper')
        q(15,10,-12,17,10,-3,'oxidized_cut_copper')
        for v in range(-10,16):p(0,0,v,'chiseled_tuff')
    else:
        # Caldera sanctuary: an asymmetric terraced rim, ancient heat vents
        # off the combat floor, and a substantial ruined temple above the basin.
        for u in range(-35,36):
            for v in range(-34,29):
                d=math.hypot(u*.90,v+4)
                if d<24 or d>34 or v>11 and abs(u)<10:continue
                h=max(1,round((1-abs(d-29)/7)*9+2*math.sin(u*.25+v*.12)))
                if h<2:continue
                q(u,1,v,u,h,v,'basalt')
                if h>4:p(u,h,v,'blackstone')
        q(-14,-2,-13,14,0,14,s)
        # Tiered temple back wall, broad ceremonial staircase and side chambers.
        for h in range(1,10):
            w=17-h//2
            q(-w,h,-30,w,h,-27+h//3,'polished_blackstone_bricks')
        for step in range(7):
            q(-5,step+1,-14-step,5,step+1,-13-step,'cut_red_sandstone')
        for u in (-13,13):
            q(u-2,1,-25,u+2,12,-21,'cut_red_sandstone')
            q(u-3,13,-26,u+3,13,-20,'red_sandstone')
        q(-14,14,-25,14,14,-21,'polished_blackstone_bricks')
        q(-11,15,-24,11,15,-22,'cut_red_sandstone')
        q(-8,16,-24,8,16,-22,'polished_blackstone')
        for u,v in ((-28,-5),(27,7)):
            q(u-2,1,v-2,u+2,2,v+2,'basalt')
            q(u-1,2,v-1,u+1,2,v+1,'magma_block')
    # Egg pedestal and combat anchors remain on a flat, generous shared floor.
    q(-1,1,-5,1,1,-3,s)
    for u,h,v in resonators(r,2):
        q(u-a-2,1,v-b-2,u-a+2,4,v-b+2,'air')
        p(u-a,0,v-b,t)

# Nine industrial interiors: each has a distinct footprint, but all connect
# the surface entrance, two seals, work area and preserved field anchors.
ROOMS={
 'ice':[(-15,-14,-6,2),(5,-9,15,9),(-5,-5,5,10)],
 'rib':[(-15,-15,-7,6),(7,-15,15,6),(-7,-14,7,-8)],
 'chime':[(-16,-13,-5,-1),(5,-5,16,11),(-5,-12,5,7)],
 'mill':[(-16,-12,-7,10),(5,-13,15,-2),(-6,2,15,10)],
 'comb':[(-15,-14,-6,-2),(6,-14,15,-2),(-13,4,13,10)],
 'coil':[(-15,-8,-4,10),(4,-8,15,10),(-7,-15,7,-9)],
 'shed':[(-16,-13,-6,9),(6,-13,16,9),(-6,-5,6,5)],
 'kiln':[(-16,-14,-6,-2),(6,-5,16,10),(-6,-14,6,-7)],
 'arc':[(-16,-13,-6,10),(6,-15,16,4),(-6,-8,6,8)],
}

def vault(d,put,box):
    a,y,b=d['pos']; key=d['site']; r=d['r']
    p,q=local_global(a,y-12,b,put,box)
    s,t=STONE[r],TRIM[r]
    floor=set()
    def room(u,v,U,V):
        floor.update((x,z) for x in range(u,U+1) for z in range(v,V+1))
    room(-3,-15,3,13)
    room(-8,-2,8,7)
    for rect in ROOMS[key]:room(*rect)
    points=[(x-a,z-b) for x,_,z in seals(d)]
    points += [(m['pos'][0]-a,m['pos'][2]-b) for m in DATA if m['site']==key and m['kind']!='site']
    # Connect each functional point to the spine through a three-wide passage.
    for u,v in points:
        room(min(u,0)-1,v-1,max(u,0)+1,v+1)
        room(u-2,v-2,u+2,v+2)
    q(-18,-1,-18,18,10,17,s)
    for u,v in floor:
        p(u,0,v,t if abs(u)<=1 else s)
        q(u,1,v,u,8,v,'air')
    # Surface entry descends from Y72 to Y60. No unsupported staircase.
    for j in range(13):
        v=17-j
        step=12-j
        q(-2,0,v,2,step,v,s)
        q(-2,step+1,v,2,17,v,'air')
        if j%4==0:
            for u in (-3,3):
                q(u,step,v,u,step+3,v,t)
                p(u,step+4,v,'lantern')
    # The original ground-level discovery marker remains in open air.
    q(-2,13,-2,2,17,2,'air')
    # Roof remains and surface portico indicate the former human use.
    for u in (-5,5):
        q(u-1,13,12,u+1,17,14,s)
        q(u-2,17,11,u+2,17,15,t)
    q(-5,18,12,5,18,14,s)
    if key in ('mill','shed','comb'):
        for u in (-11,11):
            q(u,13,-9,u,17,-9,'spruce_log')
            q(u,17,-9,u,17,3,'spruce_log')
    elif key in ('coil','chime','ice'):
        for u in (-11,11):
            q(u-1,13,-10,u+1,19,-8,t)
            p(u,20,-9,'lightning_rod' if key=='coil' else 'sea_lantern')
    else:
        for u in (-11,11):
            q(u-2,13,-11,u+2,17,-7,s)
            q(u-1,18,-10,u+1,20,-8,s)
    for u,v in points:
        p(u,0,v,t)
        q(u,1,v,u,4,v,'air')
    return floor
