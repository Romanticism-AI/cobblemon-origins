"""Site-specific geology, vegetation, industrial remains and small underground chambers."""
import math
from lands import EXTRA, seals, local, xy, HUNTS

def carve(here,put,box,circle,arch,top):
    for r in range(3):
        rock,edge,light=[('packed_ice','blue_ice','sea_lantern'),('mossy_cobblestone','oxidized_copper','verdant_froglight'),('red_sandstone','basalt','shroomlight')][r]
        # Distinguish hunting grounds from a distance. Preserve the center and three pack pads.
        for k in [*HUNTS,'wood','ridge','meadow','pasture','den','orchard','pond','spring','grove']:
            a,h,b=here(r,k)
            for i in range(9):
                t=i*.59+.24
                u,v=round(22*math.cos(t)),round(22*math.sin(t))
                if min(abs(u),abs(v))<4:continue
                X,Z=a+u,b+v
                ht=4+(i*7+len(k)*3)%13
                if k in ('marsh','estuary','pond','spring','grove'):
                    if r==0:
                        for j in range(ht//2):
                            circle(X,66+j,Z,max(1,4-j//2),'packed_ice')
                    elif r==1:
                        for n in range(4):
                            box(X+n,65,Z,X+n,71+(n+i)%6,Z,'bamboo_block')
                    else:
                        for n in range(3):circle(X,68+n,Z,4-n,'calcite',True)
                    continue
                if k in ('pasture','meadow','orchard'):
                    for n in range(4):
                        circle(X+n,h,Z+n,2,['snow_block','moss_block','rooted_dirt'][r])
                        put(X+n,h+1,Z+n,['spruce_leaves','flowering_azalea_leaves','acacia_leaves'][r])
                    continue
                if k=='grave':
                    box(X-1,h+1,Z-1,X+1,h+1,Z+1,'cracked_stone_bricks')
                    box(X,h+2,Z,X,h+2+i%3,Z,'chiseled_stone_bricks')
                    put(X+1,h+2,Z,'soul_lantern')
                elif r==0:
                    for j in range(ht):
                        circle(X+j//4,h+j+1,Z,max(0,3-j*4//ht),edge if j%5 else rock)
                elif r==1:
                    for j in range(ht):
                        circle(X,h+j+1,Z,max(1,3-j//2),'dark_oak_log')
                    for j in range(4):circle(X,h+ht+j,Z,5-j,'azalea_leaves')
                    for m in (-1,1):
                        for j in range(5):box(X+j*m,h+1,Z,X+j*m,h+5-j,Z,'mangrove_roots')
                else:
                    for j in range(ht):
                        circle(X,h+j+1,Z,3 if j<3 or j>ht-3 else 1,edge if j%6==4 else rock)
        # Three mineral facies visible inside the sloping galleries.
        mu,mv=local(r,'mine')
        for t in range(9,90):
            base=70-min(13,(t-6)//3)
            for side in (-1,1):
                for dx in range(4):
                    X,Z=xy(r,mu+side*((8 if t<52 else 21)-dx),mv-t)
                    if dx==0:
                        for j in range(1,6):
                            put(X,base+j,Z,edge if (t//4+j)%5 else light if t%13==0 else rock)
                    elif t%7 and (t+dx*2)%9<4:
                        box(X,base+5-(t+dx)%3,Z,X,base+6,Z,['packed_ice','raw_iron_block','calcite'][r])
        # Reclaimed aqueduct, stepped ridge and broken windbreak in the open country.
        for key in ['ridge','wood','thicket']:
            a,h,b=here(r,key)
            for j in range(-15,16):
                if r==0:
                    y=round(math.sqrt(225-j*j))
                    if key!='ridge' and abs(j)<4:continue
                    box(a+j,h+max(1,y-2),b-18,a+j,h+y+3,b-16,'packed_ice')
                elif r==1:
                    y=round(5*math.sin((j+15)*math.pi/30))
                    box(a+j,h+1+y,b-18,a+j,h+3+y,b-16,'dark_oak_log')
                    if j%3==0:put(a+j,h+4+y,b-17,'moss_block')
                elif abs(j)>2:
                    box(a+j,h+9,b-18,a+j,h+10,b-16,'cut_red_sandstone')
                    if abs(j)%9 in [4,5]:box(a+j,h+1,b-18,a+j,h+9,b-16,'red_sandstone')
    from lands import DATA
    pads={d['site']:[p['pos'][::2] for p in DATA if p['site']==d['site']] for d in EXTRA}
    for d in EXTRA:
        a,h,b=d['pos']
        k=d['site']
        if d['extra']=='wild':
            # Each outcrop follows the local ground instead of sitting on a common flat pad.
            for i in range(29):
                t=i*2.39996
                radius=11+i*1.43
                X,Z=a+round(math.cos(t)*radius),b+round(math.sin(t)*radius)
                if any((X-u)**2+(Z-v)**2<65 for u,v in pads[k]):continue
                y=top(X,Z)
                ht=4+i*7%11
                if k in ('teeth','tufa','salt','magnet'):
                    base,cap={'teeth':('packed_ice','blue_ice'),'tufa':('red_sandstone','yellow_terracotta'),
                              'salt':('calcite','smooth_quartz'),'magnet':('tuff','raw_iron_block')}[k]
                    for j in range(ht):
                        width=max(1,4-j//3) if k!='salt' else max(1,6-j//2)
                        circle(X,y+j-2,Z,width,cap if j%5==2 else base)
                elif k in ('thaw','bells'):
                    circle(X,y,Z,3,'gravel' if k=='thaw' else 'moss_block')
                    if k=='thaw' and i%2==0:circle(X,y,Z,2,'blue_ice')
                    elif k=='bells':circle(X,y+1,Z,2,'andesite',True)
                    else:put(X,y+1,Z,'flowering_azalea_leaves')
                elif k=='spore':
                    for j in range(ht//2):circle(X,y+j,Z,max(1,4-j),'packed_mud')
                    circle(X,y+ht//2,Z,1,'shroomlight')
                else:
                    trunk,leaf={'glass':('spruce_log','packed_ice'),'bough':('dark_oak_log','azalea_leaves'),
                        'glow':('oak_log','flowering_azalea_leaves'),'almond':('birch_log','cherry_leaves'),
                        'char':('coal_block','acacia_leaves')}[k]
                    if k=='bough':ht+=6
                    for j in range(ht):circle(X,y+j,Z,2 if k in ('bough','char') else 1,trunk,k=='char')
                    if k!='char' or i%3==0:
                        for j in range(4):circle(X,y+ht+j,Z,5-j,leaf)
                    if k=='glow':put(X+1,y+ht-1,Z,'shroomlight')
                    if k=='bough':
                        for dx in (-3,3):box(X+dx,y+3+i%6,Z,X+dx,y+ht,Z,'mangrove_roots')
            continue
        if d['extra']=='edge':
            base,accent={'frost':('packed_ice','blue_ice'),'bog':('mangrove_roots','moss_block'),
                'fume':('tuff','shroomlight'),'flint':('basalt','calcite'),'roots':('dark_oak_log','coal_block'),
                'rain':('jungle_log','flowering_azalea_leaves')}[k]
            for i in range(11):
                t=i*math.tau/11
                X,Z=a+round(math.cos(t)*19),b+round(math.sin(t)*19)
                ht=4+i*11%10
                if k in ('fume','bog'):ht//=2
                for j in range(ht):
                    circle(X+j//4,h+j+1,Z,max(1,3-j//3),base)
                circle(X+ht//4,h+ht+1,Z,4 if k=='rain' else 1,accent)
                if k=='fume':put(X+ht//4,h+ht+2,Z,'cobweb')
            continue
        # Industrial sites have distinct silhouettes and floor plans. Stair runs from south to north.
        wall,trim={'ice':('blue_ice','spruce_log'),'rib':('deepslate','bone_block'),
            'chime':('prismarine_bricks','amethyst_block'),'mill':('mossy_stone_bricks','dark_oak_log'),
            'comb':('honeycomb_block','stripped_oak_log'),'coil':('tuff_bricks','oxidized_copper'),
            'shed':('terracotta','acacia_log'),'kiln':('polished_blackstone_bricks','obsidian'),
            'arc':('cut_red_sandstone','calcite')}[k]
        box(a-18,59,b-17,a+18,70,b+10,wall)
        box(a-16,61,b-15,a+16,68,b+8,'air')
        for j in range(13):
            z=b+17-j
            box(a-2,60,z,a+2,72-j,z,trim)
            box(a-2,73-j,z,a+2,77,z,'air')
            if j%4==0:
                for dx in (-3,3):put(a+dx,72-j,z,'sea_lantern')
        for X,Y,Z in seals(d):
            circle(X,Y,Z,3,trim)
            put(X,Y,Z,'sea_lantern')
            arch(X,Y,Z-2,wall,trim)
        for side in (-1,1):
            X=a+side*9
            for dz in (-12,0,8):
                box(X-1,61,b+dz,X+1,68,b+dz,trim)
                put(X,65,b+dz-1,'sea_lantern')
            if k in ('ice','chime','coil'):
                for i in range(6):
                    Z=b-12+i*4
                    box(X,73,Z,X,77+(i*7)%13,Z,trim)
                    box(X,69,Z,X,69,Z+2,'sea_lantern')
                    if i%2:box(X,64,Z-1,X,68,Z-1,wall)
                    if k=='coil':put(X,78+(i*7)%13,Z,'lightning_rod')
                    if k=='ice' and i<5:box(X,76,Z,X,76,Z+4,'chain')
            if k in ('rib','arc'):
                for dz in (-12,-5,2,9):
                    for j in range(10):
                        x=a+side*(10-j*j//11)
                        box(x-1,73+j,b+dz,x+1,73+j,b+dz+1,trim)
                        if j<7:put(a+side*(7-j//2),61+j,b+dz,trim)
                    if k=='arc':box(a-12,83,b+dz,a+12,84,b+dz+1,wall)
            if k in ('kiln','comb'):
                for z in (b-9,b+3):
                    for j in range(13 if z<b else 6):
                        circle(X,73+j,z,max(2,5-j//2),wall,True)
                    circle(X,73,z,2,'shroomlight')
                    circle(X,67,z,3,wall,True)
                    circle(X,68,z,2,'shroomlight')
            if k in ('shed','mill'):
                for dz in (-10,-4,2,8):
                    arch(X,72,b+dz,wall,trim)
                    box(X-2,61,b+dz,X-2,66,b+dz,trim)
                    box(X-2,67,b+dz,X+2,67,b+dz,trim)
                    if k=='shed':box(X,75,b+dz,X+2,78,b+dz,'brown_wool')
        if k=='mill':
            for j in range(48):
                t=j*math.tau/48
                put(a+round(7*math.cos(t)),80+round(7*math.sin(t)),b-14,'dark_oak_planks')
            box(a,73,b-14,a,87,b-14,trim)
            box(a-7,80,b-14,a+7,80,b-14,trim)
            box(a,80,b-14,a,80,b-9,trim)
        # A fissure in the north wall, debris, and the keystone between the seals.
        box(a-1,61,b-16,a+1,65,b-13,'air')
        put(a,63,b-17,'sea_lantern')
        circle(a,60,b-6,2,'chiseled_stone_bricks')
        put(a,60,b-6,'gold_block')
        for dx in (-6,6):
            box(a+dx,73,b-3,a+dx,75,b+1,'cracked_stone_bricks')
            put(a+dx,76,b+1,'lantern')
        arch(a,h,b+18,wall,trim)
        box(a+3,77,b+17,a+5,80,b+19,'air')

def sanctuaries(here,put,box,circle):
    # The altar, east/west seals and combat disk remain open on all nine layouts.
    for r in range(3):
        a,h,b=here(r,'deep')
        for sign in (-1,1):
            for j in range(-16,17):
                if r==0:
                    if j%6:
                        X=a+sign*(15+(j%4))
                        box(X,h+6-abs(j)%4,b+j,X,h+6,b+j,'blue_ice')
                        box(X,h+1,b+j,X,h+1+abs(j)%2,b+j,'packed_ice')
                elif r==1:
                    put(a+sign*14,h,b+j,'iron_block' if j%4 else 'spruce_log')
                    if j%8==0:
                        box(a+sign*17,h+1,b+j,a+sign*17,h+3,b+j,'raw_iron_block')
                        put(a+sign*17,h+4,b+j,'lantern')
            if r==2:
                for side in (-1,1):
                    x,z=a+sign*14,b+side*13
                    for rad in (4,5):circle(x,h,z,rad,'calcite',True)
                    circle(x,h,z,3,'light_blue_stained_glass')
                    circle(x,h-1,z,3,'sea_lantern')
        a,h,b=here(r,'temple')
        if r==0:
            for j in range(-7,8):
                y=round(math.sqrt(49-j*j))
                if j<3:box(a-18,h+8+y,b+j,a-17,h+9+y,b+j,'prismarine')
                box(a-18,h+7-y,b+j,a-17,h+8-y,b+j,'prismarine')
                if 1<abs(j)<6:
                    box(a-18,h+9-y,b+j,a-18,h+7+y,b+j,'light_blue_stained_glass')
            box(a-18,h+1,b-1,a-17,h+4,b+1,'air')
        if r==1:
            for s in (-1,1):
                for z in [-21,-16,16,21]:
                    for j in range(5,15):
                        ht=1+(j*z+s)%5
                        X=a+s*j
                        box(X,h+1,b+z,X,h+ht,b+z,'bookshelf')
                        put(X,h+ht+1,b+z,'oxidized_copper')
                        if j%5==1:put(X,h+ht+2,b+z,'cobweb')
        if r==2:
            for dx in [-21,-17,17,21]:
                for dz in [-19,-12,-7,7,12,19]:
                    box(a+dx-1,h+1,b+dz-1,a+dx+1,h+1,b+dz+1,'cracked_polished_blackstone_bricks')
                    put(a+dx,h+2,b+dz,'chiseled_polished_blackstone')
                    put(a+dx,h+3,b+dz,'soul_lantern')
        a,h,b=here(r,'peak')
        for i in range(24):
            dx=round(22*math.cos(i*math.pi/12))
            dz=round(22*math.sin(i*math.pi/12))
            if min(abs(dx),abs(dz))<5:continue
            X,Z=a+dx,b+dz
            if r==0:
                for j in range(13+i%7):
                    circle(X-round(dx*(j/30)**2),h+j,Z-round(dz*(j/30)**2),2-j//8,'blue_ice' if j%5 else 'packed_ice')
            if r==1:
                n=(i*7)%16+3
                for j in range(n):
                    circle(X,h+1+j,Z,1 if j<n//2 else 0,'oxidized_cut_copper')
                put(X,h+1+n,Z,'lightning_rod')
            if r==2:
                for j in range(5+i%8):circle(X,h+1+j,Z,max(1,3-j//3),'basalt')
                box(X,h+1,Z,X,h+5+i%8,Z,'shroomlight')
                put(X,h+6+i%8,Z,'orange_stained_glass')
