"""Build a fresh overworld as Java Anvil regions. No player data or save template."""
import json, math, io, zlib, struct, uuid, shutil, random
from collections import defaultdict
from pathlib import Path
import numpy as np
import nbtlib as n
from lands import *
from continent import *
from cosmetics import BUILD
from models import png
from nbtlib import Compound as C, String as S, Byte as B, Int as I, Long as L, Double as D, Float as F, List as A

OUT=BUILD/'Tres-Coronas'
OUT.mkdir(exist_ok=True,parents=True)
(OUT/'datapacks').mkdir(exist_ok=True)
rng=random.Random(420713)
size=SIZE
z,x=np.mgrid[-HALF:HALF,-HALF:HALF].astype('int16')
noise=np.random.default_rng(805)
def field(step):
    a=noise.normal(size=(size//step+1,size//step+1)).astype("f")
    coords=np.arange(size)/step
    i=coords.astype(int)
    t=((coords-i)**2*(3-2*(coords-i))).astype("f")
    b=a[:,i]*(1-t)+a[:,i+1]*t
    return b[i,:]*(1-t[:,None])+b[i+1,:]*t[:,None]
wobble=field(64)
strata=field(32)
fine=field(8)
canopy=field(128)
north=np.repeat(np.array(CUTS['x'],dtype='i2'),16)[None,:]
south=np.repeat(np.array(CUTS['z'],dtype='i2'),16)[:,None]
zone=np.where(z<north,0,np.where(x<south,1,2)).astype('uint8')

heart=np.hypot(x,z)<=72
hab=habitats(x,z,zone,wobble,canopy)
coast=shore(wobble,strata,fine)
# Small shelter belts follow springs and the orchard irrigation system.
# These patches modify the actual soil, biome and canopy, not just site names.
for r,k,grid,radius in [(0,'orchard',4,88),(0,'wood',1,84),(0,'mine',0,60),
                        (1,'grove',11,102),(1,'peak',12,132),(1,'mine',7,70),
                        (2,'orchard',19,124),(2,'pond',19,115),(2,'marsh',19,87),
                        (2,'temple',18,95),(2,'mine',20,66),(2,'wood',19,69)]:
    a,b=pos(r,k)
    rad=radius+50
    q=np.s_[b+HALF-rad:b+HALF+rad+1,a+HALF-rad:a+HALF+rad+1]
    dist=np.hypot(x[q]-a,z[q]-b)+strata[q]*10+fine[q]*4+wobble[q]*11
    hab[q][(dist<radius)&(zone[q]==r)]=grid
height=reliefs(hab,x,z,field(128),strata,fine)
soften_contacts(height,hab,wobble)
divide_crest,floodplain,tributary=watersheds(height,x,z,wobble,strata,fine)
height=np.where(heart,70+strata*.75,height)
print('21 geographic profiles',flush=True)
paths=np.zeros_like(x,dtype=bool)
protected=paths.copy()
water=paths.copy()
bridge=paths.copy()
routes=[]
def patch(cx,cz,r):
    a=np.s_[cz+HALF-r:cz+HALF+1+r,cx+HALF-r:cx+HALF+1+r]
    return a,np.hypot(x[a]-cx,z[a]-cz)
def flatten(cx,cz,y,r,fade=10):
    a,d=patch(cx,cz,r+fade)
    w=np.clip((r+fade-d)/fade,0,1)
    height[a]=height[a]*(1-w)+w*y
    protected[a]|=d<=r
def route(points,width=3,trace=True):
    routes.append(points)
    for (a,y,b),(c,v,d) in zip(points,points[1:]):
        N=max(abs(c-a),abs(d-b))
        bend=min(N*.115,55)*(-1 if (a+b+c+d)%2 else 1)
        for j in range(N+1):
            t=j/N
            drift=bend*(math.sin(math.pi*t)+.34*math.sin(math.pi*3*t)+.11*math.sin(math.pi*7*t))
            X,Z=round(a+(c-a)*t+drift*(d-b)/N),round(b+(d-b)*t-drift*(c-a)/N)
            h=round(y+(v-y)*j/N)
            q,dist=patch(X,Z,width+14)
            weight=np.clip((width+14-dist)/14,0,1)
            height[q]=height[q]*(1-weight)+h*weight
            if trace:paths[q]|=dist<=width
            protected[q]|=dist<=width+2

for r in range(3):
    a,b=pos(r,'deep')
    q,d=patch(a,b,80)
    height[q]+=np.clip((80-d)*.42,0,22)
    # Long ascents and an eroded rim around each high sanctuary.
    q,d=patch(*pos(r,'peak'),202)
    crag=d+strata[q]*12+fine[q]*3
    height[q]+=np.clip((190-d)/125,0,1)*(13+13*np.exp(-((crag-69)/22)**2))
    for link in LINKS:
        route([here(r,k) for k in link.split()])
    route([(0,70,0),here(r,'trail')],4)
    route([here(r,'trail'),here(r,'pasture')])
    route([here(r,'brook'),here(r,'pass')])
    route([here(r,'camp'),here(r,'pond')])
    if r:
        route([here(r,'lookout'),here(r,'ford'),here(r,'marsh')])
for d in EXTRA:
    a,h,b=d['pos']
    target=min((j['pos'] for j in LANDMARKS if j['r']==d['r'] and 'extra' not in j and j['site']!='deep'),key=lambda p:math.dist(p,d['pos']))
    route([target,d['pos']],4,False)
    if d['extra']=='wild':
        flatten(a,b,h,16,22)
        for home in DATA:
            if home['site']==d['site'] and home['kind']=='home':
                u,y,v=home['pos']
                route([d['pos'],home['pos']],3,False)
                flatten(u,v,h,7,16)
    else:flatten(a,b,h,27,19)
for r in range(3):
    for key in PLACES:
        a,b=pos(r,key)
        if key!='deep':flatten(a,b,level(key),14 if key=='mine' else (37 if key in WET or key in BOSSES or key in ('grotto','altar') else 25),18)
    for key in WET:
        a,b=pos(r,key)
        q,dist=patch(a,b,36)
        # Sheltered pools, broader open lakes and two-lobed estuaries.
        theta=np.arctan2(z[q]-b,x[q]-a)
        rim={'brook':18,'pond':26,'grove':29,'marsh':24,'estuary':28,'spring':21}[key]
        radius=rim+2.7*np.sin(3*theta+r)+2*np.cos(5*theta+len(key))-1.9*strata[q]-fine[q]
        lake=dist<=np.clip(radius,15,34)
        # A dry lip supports the crop plots on the inland side.
        xx,_,zz=here(r,key,0,-23)
        lake&=np.hypot(x[q]-xx,z[q]-zz)>5
        water[q]|=lake
        height[q]=np.where(lake,65+np.minimum(3,np.maximum(0,dist-17)),height[q])
        bridge[q]|=lake & paths[q]
        for u in range(-36,37):
            for v in (-1,0,1,2,3,7,8):
                X,Z=here(r,key,u,v)[::2]
                bridge[Z+HALF,X+HALF]=water[Z+HALF,X+HALF]
        for v in range(-36,37):
            X,Z=here(r,key,0,v)[::2]
            bridge[Z+HALF-1:Z+HALF+2,X+HALF-1:X+HALF+2]=water[Z+HALF-1:Z+HALF+2,X+HALF-1:X+HALF+2]
# Meltwater and tributaries. Preserve the deck height where a route crosses a river.
bank=np.zeros_like(x,dtype="float32")
rivers=tributary
for line in [[(-1630,-1670),(-950,-1030),(-610,-845),(-350,-600),(30,-480),(330,-370),(748,-410),(1280,-540),(1960,-692)],
    [(-1980,155),(-1060,460),(-622,712),(-463,1070),(-320,1430),(-46,1712)],
    [(1980,45),(1180,405),(1010,675),(638,923),(310,1150),(120,1900)]]:
    for (a,b),(c,d) in zip(line,line[1:]):
        length=math.hypot(c-a,d-b)
        for i in range(0,int(length)+1,2):
            t=i/length
            w=math.sin(t*math.pi*4)*35+math.sin(t*math.pi*11)*8
            X,Z=round(a+t*(c-a)+(d-b)*w/length),round(b+t*(d-b)-(c-a)*w/length)
            if max(abs(X),abs(Z))>1990:continue
            q,dist=patch(X,Z,30)
            bank[q]=np.maximum(bank[q],np.clip((30-dist)/17,0,1))
            rivers[q]|=dist<(10+5*math.cos(t*math.pi*5)+2*strata[q]+fine[q])
# Marsh channels and intermittent brine pans; no direct spawn or quarry pads displaced.
rivers|=((hab==11)&(wobble+.44*strata+.18*fine<-.58))|((hab==20)&(canopy+.37*strata<-.57))
rivers|=(hab==6)&(wobble+.29*strata<-.9)
rivers|=(hab==18)&(np.hypot(x-1440,z-961)+strata*18<127)

for r in range(3):
    for k in PLACES:
        q,d=patch(*pos(r,k),46)
        rivers[q]&=d>45
for site in EXTRA:
    rad=62 if site['extra']=='wild' else 42
    q,dist=patch(*site['pos'][::2],rad)
    rivers[q]&=dist>rad-1
bank[protected]=0
height=height*(1-bank)+(64+np.abs(strata))*bank
flatten(0,0,70,43,20)
rivers&=~heart
land,tide=equalize(coast,protected,zone,water|rivers,heart)
sea=~land&~water&(~rivers|(tide<0))
depth=np.minimum(12,np.clip((1-tide)*.093+1+fine*.5,1,12))
height[sea]=63-depth[sea]
shelf=np.clip(tide/75,0,1)
coastal=land&~protected&(shelf<1)
height[coastal]=(64+(height[coastal]-64)*shelf[coastal])
deck=np.rint(height).astype('int16')
riverdeck=rivers & protected
height[rivers&~sea]=60
height=np.rint(np.minimum(106,height)).astype('int16')
water|=height<63
assert np.array_equal(~water,land)
print('Land check',np.bincount(zone[land&~heart]),'Common',int(heart.sum()),flush=True)
import csv
with open(BUILD/'habitats.csv','w',encoding='utf-8') as out:
    writer=csv.writer(out,delimiter=';')
    writer.writerow(('Reino','Subbioma','Bioma','Columnas terrestres','Cota mínima','Cota máxima'))
    for i,profile in enumerate(PROFILES):
        ys=height[(hab==i)&land&~heart]
        writer.writerow((REALMS[i//7],profile[2],profile[6],len(ys),int(ys.min()),int(ys.max())))
from PIL import Image
Image.fromarray(np.where(land,hab+1,0).astype('uint8')).save(BUILD/'hab.png')
del coast,bank,shelf,depth
# Y indexes represent actual world coordinates from 48 through 127.
blocks=np.zeros((80,size,size),np.uint8)
ids={}
def block(name):
    if name not in ids: ids[name]=len(ids)
    return ids[name]
block('air')
assert height.max()<110
for y in range(48,110):
    layer=blocks[y-48]
    layer[height>=y]=block('stone')
    layer[(height>=y)&(height<y+3)]=block('dirt')
    if y<=63: layer[(height<y)&water]=block('water')
    if y<=69: layer[(height<y)&water&(height>=63)]=block('water')
def put(a,h,b,material):
    blocks[h-48,b+HALF,a+HALF]=block(material)
def box(a,h,b,c,j,d,material):
    blocks[h-48:j-47,b+HALF:d+HALF+1,a+HALF:c+HALF+1]=block(material)
def top(a,b):return int(height[HALF+b,HALF+a])
def paint(mask,m):
    blocks[height[mask]-48,z[mask]+HALF,x[mask]+HALF]=block(m)
# Distinct rock beds and deposits from depth, slope and exposure masks.
slope=np.maximum(abs(height-np.roll(height,1,0)),abs(height-np.roll(height,1,1)))
mottle=strata*.43+fine*.34+wobble*.5
for i,(_,_,_,base,cover,bed,_,profile) in enumerate(PROFILES):
    mask=(hab==i)&land
    paint(mask,base)
    paint(mask&(mottle>.33),cover)
    paint(mask&(slope>=2),bed)
    if profile in ('giants','rain','amber','pines','larch'):paint(mask&(canopy<-.23)&(slope<2),'grass_block')
    if profile in ('ridge','ice','fjord','karst') and i<7:paint(mask&(height>91)&(slope<2),'snow_block')
    if profile in ('caldera','lava'):paint(mask&(mottle<-.73),'obsidian')
    if profile in ('mesa','salt','dune'):paint(mask&(height%9==0)&(slope>0),'yellow_terracotta')
    if profile=='delta':paint(mask&(mottle<-.4),'clay')
    if i in (1,3,4):
        paint(mask&(canopy*.7+wobble*.25+fine*.13>-.14),'snow_block')
    if i==3:paint(mask&(canopy<-.76),'podzol')
    if i>=14 and profile!='orchard':
        bnames=['brown_terracotta','terracotta','red_sandstone','white_terracotta','orange_terracotta','terracotta'] if profile not in ('caldera','lava') else ['tuff','basalt','blackstone']
        for y in range(62,109):
            blocks[y-48,mask&(height>y)]=block(bnames[(y//3)%len(bnames)])
    else:
        for offset in range(1,5):
            blocks[height[mask]-48-offset,z[mask]+HALF,x[mask]+HALF]=block(bed)
for i,m in enumerate(['snow_block','moss_block','red_sandstone']):

    paint((tide<16+fine*5)&land&~protected&(zone==i),['gravel','sandstone','smooth_red_sandstone'][i])
# Shared deposits cross the actual boundary. Altitude determines the snow line.
scree=land & (divide_crest+.12*strata+.075*fine>.28)
paint(scree,'andesite')
paint(scree&(mottle>.08),'tuff')
paint(scree&(x>0)&(mottle<-.2),'basalt')
paint(scree&(height+strata*3>91),'snow_block')
alluvium=land & (floodplain+.1*fine>.24)
paint(alluvium,'coarse_dirt')
paint(alluvium&(wobble+.4*strata<.25),'grass_block')
paint(alluvium&(floodplain>.80),'gravel')
paint(alluvium&(x<0)&(strata>.3),'mud')
del scree,alluvium,floodplain,divide_crest,tributary
# The sheltered north banks stay green even beside the glacier. Exposed
# earth at a waterhole follows the underlying deposit, above the water line.
for r in range(3):
    for k in WET:
        q,dist=patch(*pos(r,k),48)
        apron=land[q]&(dist+strata[q]*4+fine[q]*2<39)
        u,v=np.nonzero(apron)
        a,b=u+q[0].start,v+q[1].start
        mat=['grass_block','moss_block','rooted_dirt'][r]
        if k in ('spring','estuary'):mat=['gravel','clay','calcite'][r]
        blocks[height[a,b]-48,a,b]=np.where(fine[a,b]>.57,block('gravel'),block(mat))
paint(heart,'grass_block')
paint(water,'gravel')
# Only discontinuous remnants of paving survive outside the precinct.
paved=paths&~water&(heart|((canopy>.42)&(strata>-.3)))
paint(paved,'coarse_dirt')
paint(paved&(noise.random(zone.shape)<.23),'gravel')
blocks[70-48,bridge]=block('spruce_planks')
for a,b in zip(x[bridge],z[bridge]):
    if a%5==0 and b%3==0:box(a,top(a,b),b,a,69,b,'spruce_log')
blocks[deck[riverdeck]-48,z[riverdeck]+HALF,x[riverdeck]+HALF]=block('oak_planks')
for a,b in zip(x[riverdeck],z[riverdeck]):
    if a%6==0 and b%4==0:box(a,60,b,a,int(deck[b+HALF,a+HALF])-1,b,'spruce_log')
for a,b in zip(x[paved&heart],z[paved&heart]):
    if rng.random()<.009:
        # Inlaid guide stones are flush with the road.
        put(a,top(a,b),b,'ochre_froglight')
from wilderness import seed
seed(rng,zone,hab,canopy,wobble,fine,protected,water,height,put,box,blocks,block)
del canopy,mottle,slope
entities=defaultdict(list)
def entity(kind,a,y,b,tags,**data):
    uid=uuid.uuid5(uuid.NAMESPACE_URL,f'origins/{kind}/{a}/{y}/{b}/{tags}')
    obj=C(id=S('minecraft:'+kind),Pos=A[D]([a+.5,y,b+.5]),Motion=A[D]([0,0,0]),Rotation=A[F]([0,0]),
          UUID=n.IntArray(struct.unpack('>iiii',uid.bytes)),Tags=A[S](tags),Invulnerable=B(1),PersistenceRequired=B(1),**data)
    entities[a//16,b//16].append(obj)
def title(a,h,b,name,color='gold'):
    entity('text_display',a,h,b,['or.sign'],text=S(json.dumps(dict(text=name,color=color,bold=True),ensure_ascii=False)),billboard=S('center'),alignment=S('center'),shadow=B(1),line_width=I(230))
def villager(a,h,b,name,tag):
    entity('villager',a,h,b,[tag],NoAI=B(1),Silent=B(1),CustomName=S(json.dumps(dict(text=name,color='gold'))),CustomNameVisible=B(1),VillagerData=C(type=S('minecraft:plains'),profession=S('minecraft:nitwit'),level=I(4)))
def circle(a,h,b,rad,m,ring=False):
    for u in range(-rad,rad+1):
        for v in range(-rad,rad+1):
            if math.hypot(u,v)<=rad+.25 and (not ring or math.hypot(u,v)>rad-.85):put(a+u,h,b+v,m)
def arch(a,h,b,stone,cap):
    for s in [-1,1]:
        box(a+4*s,h+1,b,a+4*s,h+6,b,stone)
        box(a+4*s-1,h+1,b-1,a+4*s+1,h+2,b+1,stone)
        put(a+3*s,h+6,b,cap)
    box(a-4,h+7,b,a+4,h+7,b,cap)
    put(a,h+6,b,'sea_lantern')
def ruin(a,h,b,r):
    stone,cap,color=[('stone_bricks','packed_ice','light_blue_wool'),('mossy_stone_bricks','waxed_cut_copper','yellow_wool'),('polished_blackstone_bricks','red_sandstone','orange_wool')][r]
    circle(a,h,b,16,stone)
    for rad,mat in [(14,cap),(9,'chiseled_stone_bricks'),(7,cap),(3,'smooth_quartz')]: circle(a,h,b,rad,mat,True)
    for i in range(16):
        if i%4==0:continue
        u,v=round(13*math.cos(i*math.pi/8)),round(13*math.sin(i*math.pi/8))
        col=rng.choice([2,3,6,7,9])
        box(a+u-1,h+1,b+v-1,a+u+1,h+1,b+v+1,cap)
        box(a+u,h+1,b+v,a+u,h+col,b+v,stone)
        if col>5:
            box(a+u-1,h+col,b+v-1,a+u+1,h+col,b+v+1,cap)
            put(a+u,h+col+1,b+v,'sea_lantern')
            box(a+u,h+col-3,b+v+1,a+u,h+col-1,b+v+1,color)
    arch(a,h,b-10,stone,cap)
    # A pair of raised wings marks the patron of each court.
    for side in (-1,1):
        for j in range(7):
            y=h+9+(j//2 if r==0 else j%3 if r==1 else (6-j)//2)
            box(a+side*(j+1),y-1,b-10,a+side*(j+1),y+1,b-10,color)
    box(a,h+8,b-10,a,h+10,b-10,'gold_block')
    put(a,h+10,b-9,'sea_lantern')
    villager(a,h+1,b-3,SAGE+' · Sabia de las Tres Alas','or.sage')
    title(a,h+4,b-3,'Hablar · /trigger origins set 80')
def hut(a,h,b,r):
    wood=['spruce_planks','oak_planks','acacia_planks'][r]
    roof=['deepslate_tiles','dark_prismarine','polished_blackstone'][r]
    box(a-5,h,b-4,a+5,h,b+4,wood)
    # Missing gable, splintered rafters, creeping vegetation.
    for i,j,up in [(-4,-3,6),(-4,3,4),(4,-3,3),(4,3,1)]:
        box(a+i,h+1,b+j,a+i,h+up,b+j,'stripped_spruce_log')
    for dx in range(-4,5):
        box(a+dx,h+1,b-3,a+dx,h+1+abs(dx-3)%3,b-3,'mossy_cobblestone')
    for j in range(5):
        for side in (-1,1):
            end=rng.randint(-3,0) if side==1 else rng.randint(0,3)
            box(a-5,h+4+j,b+(4-j)*side,a+end,h+4+j,b+(4-j)*side,roof)
            if r==1:put(a+end,h+5+j,b+(4-j)*side,'azalea_leaves')
    box(a-4,h+6,b-3,a-4,h+6,b+3,'spruce_log')
    for dx,dz in [(5,1),(4,2),(3,3),(-5,3),(-3,-4)]:
        put(a+dx,h+1,b+dz,['packed_ice','mossy_cobblestone','cracked_deepslate_bricks'][r])
    put(a-4,h+1,b+1,'lantern')
    for i,m in enumerate(['smithing_table','anvil','loom','stonecutter','cartography_table','crafting_table']):put(a-3+i,h+1,b-2,m)
    entity('marker',a,h+1,b,['or.shop'])

    title(a,h+3,b+3,'Taller · /trigger origins set 81','aqua')
ruin(0,70,0,1)
title(0,77,0,HUB)
title(0,73,5,'/trigger origins · Elige tu reino','aqua')
hut(0,70,21,1)
entity('marker',0,71,0,['or.hub'])
for r,(a,b) in enumerate([(0,-28),(-24,14),(24,14)]):
    stone=['packed_ice','waxed_cut_copper','red_sandstone'][r]
    circle(a,70,b,6,stone,True)
    for side in [-1,1]:
        for j in range(5):
            y=73+(j//2 if r==0 else j%3 if r==1 else (4-j)//2)
            box(a+side*(j+1),y,b,a+side*(j+1),y+1,b,stone)
    put(a,73,b,'glowstone')
    title(a,77,b,REALMS[r]+' · Ala votiva')
    hut(*here(r,'ford'),r)
    hut(*here(r,'camp'),r)
    # Descending timber-supported gallery with spillways into a circular boss chamber.
    def slab(u,v,y,h,mat):
        a,b=xy(r,u,v)
        box(a,y,b,a,h,b,mat)
    for t in range(-1,94):
        floor=70-min(13,max(0,(t-6)//3))
        half=7 if t<52 else 20
        for du in range(-half-1,half+2):
            mu,mv=local(r,'mine')
            u,v=mu+du,mv-t
            slab(u,v,floor-1,floor+9,'stone' if r==0 else 'andesite' if r==1 else 'polished_basalt')
            if abs(du)>half:continue
            slab(u,v,floor+1,floor+6,'air')
            slab(u,v,floor,floor,'gravel' if abs(du)>2 else 'cobblestone')
            if t%7==0:
                slab(u,v,floor+6,floor+6,'spruce_log')
                if abs(du)==half:slab(u,v,floor+1,floor+6,'spruce_log')
                if abs(du)==3:slab(u,v,floor+5,floor+5,'sea_lantern')
    for key in ('den','temple','cliff','pass','ridge'):
        a,h,b=here(r,key)
        if key not in ('den','temple'):
            arch(a,h,b-6,'stone_bricks','chiseled_stone_bricks')
            if key=='cliff':
                for j in range(1,12):
                    circle(a+8,h+j,b-9,4,'stone_bricks',True)
                    box(a+7,h+j,b-5,a+9,h+j,b-5,'air') if j<4 else None
                circle(a+8,h+12,b-9,5,'dark_prismarine')
                put(a+8,h+13,b-9,'sea_lantern')
    for idx,key in enumerate(BOSSES):
        a,h,b=here(r,key)
        circle(a,h,b,8,'polished_deepslate',True)
        circle(a,h,b,5,['blue_ice','raw_gold_block','magma_block'][r] if r!=2 else 'orange_terracotta',True)
        entity('marker',a,h+1,b,['or.arena',f'or.boss{r*3+idx}'])
        title(a,h+3,b,BOSS_NAMES[r][idx]+' · /trigger origins set 84')
        if idx==2:
            for i in range(8):
                a1,b1=a+round(10*math.cos(math.pi*i/4)),b+round(10*math.sin(math.pi*i/4))
                if i%2:
                    box(a1,h+1,b1,a1,h+8,b1,'quartz_pillar')
                    put(a1,h+9,b1,'sea_lantern')
            box(a-1,h+1,b-5,a+1,h+1,b-3,'chiseled_quartz_block')
            entity('block_display',a,h+2,b-4,['or.egg'],block_state=C(Name=S('minecraft:dragon_egg')),transformation=n.parse_nbt('{translation:[-0.5f,0f,-0.5f],scale:[1f,1f,1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}'))
            title(a,h+4,b-4,'Huevo en letargo · '+REALMS[r],'aqua')
# Regional landmarks, built away from the marked harvesting and encounter pads.
for r in range(3):
    for key in WET:
        a,h,b=here(r,key)
        for u in range(-10,1):
            for v in (-3,-2):
                xx,_,zz=here(r,key,u,v)
                put(xx,70,zz,'spruce_planks')
                box(xx,71,zz,xx,73,zz,'air')
        for u in range(-16,17,8):
            xx,zz=xy(r,local(r,key)[0]+u,local(r,key)[1]-1)
            if paths[zz+HALF,xx+HALF]:continue
            box(xx,66,zz,xx,72,zz,'spruce_log')
            put(xx,73,zz,'lantern')
    a,h,b=here(r,'camp')
    for side in (-1,1):
        X=a+side*12
        for dz in (-2,2):box(X-2,h+1,b+dz,X-2,h+(4 if dz<0 else 1),b+dz,'stripped_oak_log')
        box(X-2,h+1,b-2,X+2,h+1,b-2,'mossy_stone_bricks')
        box(X-2,h+4,b-2,X+1,h+4,b-2,'spruce_log')
        put(X-1,h+2,b-2,'grindstone')
        for dx,dz in [(2,0),(2,1),(1,2)]:put(X+dx,h+1,b+dz,'cracked_stone_bricks')
    a,h,b=here(r,'peak')
    # Pillars frame the final seal. The three sanctuaries have different skylines.
    for side in (-1,1):
        for j in range(4):
            X,Z=a+side*(10+j*2),b-7+j*4
            high=[9+j*2,15-j,7+j*2][r]
            mat=['packed_ice','cut_copper','blackstone'][r]
            box(X-1,h+1,Z-1,X+1,h+high-3,Z+1,mat)
            box(X,h+high-2,Z,X,h+high,Z,['blue_ice','lightning_rod','orange_stained_glass'][r])
            put(X,h+high+1,Z,['sea_lantern','end_rod','shroomlight'][r])
    if r==0:
        a,h,b=here(r,'temple')
        for y in range(1,21):circle(a+8,h+y,b-9,3 if y<18 else 4,'white_concrete' if y%5 else 'red_concrete',True)
        circle(a+8,h+21,b-9,4,'sea_lantern')
        circle(a+8,h+22,b-9,5,'dark_prismarine')
        box(a+7,h+1,b-6,a+9,h+4,b-5,'air')
        box(a+9,h+15,b-13,a+12,h+22,b-9,'air')
    elif r==1:
        a,h,b=here(r,'cliff')
        for offset in (-9,9):
            X=a+offset
            box(X,h+1,b+8,X,h+15,b+8,'waxed_copper_block')
            box(X-2,h+15,b+8,X+2,h+15,b+8,'waxed_copper_block')
            put(X,h+16,b+8,'lightning_rod')
        for j in range(-8,9):put(a+j,h+12+j*j//30,b+8,'iron_bars')
    else:
        a,h,b=here(r,'orchard')
        for dx in (-13,-9,9,13):
            for dz in range(-6,7):
                if (dx,dz) in [(-9,-6),(-9,6)]:continue
                put(a+dx,h,b+dz,'water' if abs(dx)==13 else 'moss_block')
                if abs(dx)==9 and dz%2:put(a+dx,h+1,b+dz,'flowering_azalea')

# Wayside structures and local contracts.
for r in range(3):
    accent=['blue_ice','waxed_cut_copper','red_sandstone'][r]
    wall=['prismarine_bricks','deepslate_tiles','polished_blackstone_bricks'][r]
    for k in ('haven','lookout','ford'):
        a,h,b=here(r,k)
        for j in range(8):
            x1,z1=a+round(13*math.cos(j*.785+.36)),b+round(13*math.sin(j*.785+.36))
            y1=h+{'haven':5,'lookout':9,'ford':3}[k]+j%3
            mat=wall if k!='ford' else ['stone','andesite','terracotta'][r]
            box(x1,h+1,z1,x1,y1,z1,mat)
            if k!='ford':put(x1,y1+1,z1,'sea_lantern' if j%2 else accent)
        if k=='haven':
            circle(a,h,b,8,'mossy_stone_bricks',True)
            arch(a,h,b+8,wall,accent)
        if k=='lookout':
            for j in range(10):
                box(a+2,h+1,b+9-j,a+4,h+1+j,b+9-j,wall)
            for dx,dz in [(-4,-6),(4,-6),(-4,0)]:
                box(a+dx,h+1,b+dz,a+dx,h+9,b+dz,wall)
            box(a-4,h+10,b-7,a+4,h+10,b,accent)
    for k in HUNTS:
        a,h,b=here(r,k)
        title(a,h+4,b-3,'Caza · '+HUNTS[k][r].title()+' · /trigger origins set 131','yellow')
        entity('marker',a,h+1,b,['or.hunt','or.hunt_'+HUNTS[k][r]])
    for k in ('camp','ford'):
        a,h,b=here(r,k)
        entity('marker',a,h+1,b,['or.post',f'or.post{r*2+int(k=="ford")}'])
        title(a,h+3,b+6,'Viajes · /trigger origins set 132')
from scenery import carve,sanctuaries
carve(here,put,box,circle,arch,top)
sanctuaries(here,put,box,circle)
from margins import detail
detail(put,box,circle,top,block,blocks,paths,protected,water)
from relics import furnish
furnish(put,box,circle,arch,entity,title)
for row in DATA:
    a,h,b=row['pos']
    kind=row['kind']
    if kind=='site':continue
    elif kind=='node':
        i=row['id']
        if 6<=i<9:put(a,h,b,'grass_block')
        if i>=9:
            box(a-1,h-2,b-1,a+1,h,b+1,'water')
            box(a-1,h+1,b-1,a+1,h+3,b+1,'air')
            entity('marker',a,h+1,b,['or.node','or.pool','or.n'+str(i),'or.catch_'+row['catch'].lower()])
            continue
        box(a,h+1,b,a,h+3,b,'air')
        put(a,h+1,b,NODES[i][3])
        if 3<=i<6:
            for j in range(2,5):put(a,h+j,b,NODES[i][3])
            for j in (5,6):circle(a,h+j,b,2 if j==5 else 1,'oak_leaves')
        entity('interaction',a,h+1,b,['or.node','or.n'+str(i)],width=F(1.06),height=F(1.06),response=B(1))
    else:
        box(a,h+1,b,a,h+3,b,'air')
        if row['site'] in WET:
            # Low vegetated spits, just above the water beside the fishing decks.
            for u in range(-1,2):
                for v in range(-1,2):
                    box(a+u,h-3,b+v,a+u,h,b+v,['gravel','moss_block','sandstone'][row['r']])
        entity('marker',a,h+1,b,['or.hab']+(['or.pack'] if row['hunt'] else [])+(['or.'+row['phase']] if 'phase' in row else []),data=C(family=S(row['name'])))
for i,d in enumerate(LANDMARKS):
    a,h,b=d['pos']
    entity('marker',a,h+1,b,['or.discovery'],data=C(idx=I(i)))
# A navigable neighbour is insufficient if an atlas coordinate lies in a wall.
for obj in DATA:
    a,h,b=obj['pos']
    column=blocks[:,b+HALF,a+HALF]
    if obj['kind']=='node':
        i=obj['id']
        assert column[h-48+(i<9)]==block(NODES[i][3] if i<9 else 'water'),obj
    else:
        assert column[h-48]!=block('air') and not column[h-47:h-45].any(),obj
assert len(ids)<256
assert len({tuple(e['UUID']) for batch in entities.values() for e in batch})==sum(map(len,entities.values()))
assert sum(e['id']=='minecraft:villager' for batch in entities.values() for e in batch)==1
print('Blocks',len(ids),'entities',sum(map(len,entities.values())),flush=True)

def packed(data,bits):
    per=64//bits
    nums=data.astype('uint64').ravel()
    if len(nums)%per:nums=np.pad(nums,(0,per-len(nums)%per))
    words=np.bitwise_or.reduce(nums.reshape(-1,per)<<(np.arange(per,dtype='uint64')*bits),axis=1)
    return n.LongArray(words.view('int64'))
def state(key):
    c=C(Name=S('minecraft:'+key))
    if key.endswith('_leaves'): c['Properties']=C(persistent=S('true'),distance=S('1'),waterlogged=S('false'))
    return c
block("bedrock")
states=[state(name) for name in ids]
def section(y,section_data,biome):
    if type(section_data)==int:
        bs=C(palette=A[C]([states[section_data]]))
    else:
        used,inv=np.unique(section_data,return_inverse=True)
        bs=C(palette=A[C]([states[i] for i in used]))
        if len(used)>1:bs['data']=packed(inv,max(4,(len(used)-1).bit_length()))
    return C(Y=B(y),block_states=bs,biomes=C(palette=A[S]([S('minecraft:'+biome)])))
def chunk(cx,cz):
    a,b=cx*16+HALF,cz*16+HALF
    t=zone[b+8,a+8]
    alt=height[b+8,a+8]
    biome='meadow' if heart[b+8,a+8] else PROFILES[hab[b+8,a+8]][6]
    if water[b+8,a+8]:biome=('cold_ocean' if t==0 else 'lukewarm_ocean') if sea[b+8,a+8] else 'river'
    sect=[section(-4,block('bedrock'),biome)]+[section(i,block('stone'),biome) for i in range(-3,3)]
    for k in range(5):
        subset=blocks[k*16:k*16+16,b:b+16,a:a+16]
        if np.any(subset):sect.append(section(k+3,subset,biome))
    return C(DataVersion=I(3955),xPos=I(cx),zPos=I(cz),yPos=I(-4),Status=S('minecraft:full'),
        LastUpdate=L(0),InhabitedTime=L(0),isLightOn=B(0),sections=A[C](sect),
        block_entities=A[C](),block_ticks=A[C](),fluid_ticks=A[C](),structures=C(starts=C(),References=C()))
def save_region(rx,rz,kind):
    body=bytearray(8192)
    for i in range(1024):
        cx,cz=rx*32+i%32,rz*32+i//32
        if kind=='region':d=chunk(cx,cz)
        else:
            if (cx,cz) not in entities:continue
            d=C(DataVersion=I(3955),Position=n.IntArray([cx,cz]),Entities=A[C](entities[cx,cz]))
        buf=io.BytesIO()
        n.File(d).write(buf)
        payload=zlib.compress(buf.getvalue(),5)
        count=(len(payload)+5+4095)//4096
        body[i*4:i*4+4]=struct.pack('>I',((len(body)//4096)<<8)|count)
        body.extend(struct.pack('>IB',len(payload)+1,2)+payload)
        body.extend(bytes((-len(body))%4096))
    dest=OUT/kind
    dest.mkdir(exist_ok=True)
    (dest/f'r.{rx}.{rz}.mca').write_bytes(body)
def world_info():
    settings=n.parse_nbt("""{generate_features:0b,bonus_chest:0b,seed:18271L,dimensions:{
        "minecraft:overworld":{type:"minecraft:overworld",generator:{type:"minecraft:flat",settings:{
        features:0b,lakes:0b,biome:"minecraft:plains",structure_overrides:[],layers:[{block:"minecraft:bedrock",height:1},{block:"minecraft:stone",height:128}]}}},
        "minecraft:the_end":{type:"minecraft:the_end",generator:{type:"minecraft:noise",settings:"minecraft:end",biome_source:{type:"minecraft:the_end"}}},
        "minecraft:the_nether":{type:"minecraft:the_nether",generator:{type:"minecraft:noise",settings:"minecraft:nether",biome_source:{type:"minecraft:multi_noise",preset:"minecraft:nether"}}}}}""")
    rules=C({k:S('false') for k in 'doFireTick doMobSpawning doMobLoot doWeatherCycle doTraderSpawning mobGriefing doPokemonLoot doPatrolSpawning announceAdvancements'.split()})
    rules.update(doDaylightCycle=S('true'),keepInventory=S('true'),spawnRadius=S('0'),randomTickSpeed=S('0'),doImmediateRespawn=S('true'))
    data=C(DataVersion=I(3955),version=I(19133),Version=C(Name=S('1.21.1'),Id=I(3955),Series=S('main'),Snapshot=B(0)),
      LevelName=S('ORIGINS · Tres Coronas'),initialized=B(1),GameType=I(2),Difficulty=B(2),allowCommands=B(0),
      SpawnX=I(0),SpawnY=I(71),SpawnZ=I(0),BorderSize=D(BORDER),BorderSizeLerpTarget=D(BORDER),BorderCenterX=D(0),BorderCenterZ=D(0),
      DragonFight=C(NeedsStateScanning=B(1),DragonKilled=B(0),PreviouslyKilled=B(0)),Time=L(6000),DayTime=L(6000),GameRules=rules,WorldGenSettings=settings,
      DataPacks=C(Enabled=A[S](['vanilla','fabric','cobblemon','fabric-convention-tags-v2','file/ORIGINS-Data.zip']),Disabled=A[S](['bundle','trade_rebalance'])))
    n.File({'Data':data},gzipped=True).save(OUT/'level.dat')
def overview():
    from PIL import Image
    surface=np.zeros_like(height)
    for i,layer in enumerate(blocks):surface[layer!=0]=i
    palette={'snow_block':'bad5d9','packed_ice':'77abc5','water':'327999','grass_block':'86a766','moss_block':'587a45','stone':'89817b','spruce_leaves':'315d58','oak_leaves':'42673c','acacia_leaves':'82833b','red_sandstone':'c58454','terracotta':'daaa72','basalt':'785656','dirt_path':'ffdc96','gravel':'ceb889','spruce_planks':'ad814c','stone_bricks':'9c9591','oak_planks':'c89764','dead_bush':'ad7956'}
    palette.update(blue_ice='73b5d7',calcite='e4ebdf',azalea_leaves='35663f',birch_leaves='77a555',coarse_dirt='aa985c',orange_terracotta='ca7643',white_terracotta='e3b78a',blackstone='594546')
    from wilderness import render
    render(BUILD,blocks,surface,height,ids,palette,sea,hab)
    del surface
    # Walkable block at foot level, two blocks of clearance. Allow a one-block step.
    from collections import deque
    # Limit memory to corridors, protected areas and the mine shafts, not the whole wilderness.
    corridor=protected.copy()
    for r in range(3):
        a,b=pos(r,'mine')
        c,d=pos(r,'deep')
        corridor[min(b,d)+HALF-25:max(b,d)+HALF+26,min(a,c)+HALF-25:max(a,c)+HALF+26]=True
    lookup=np.zeros(256,dtype=bool)
    for k in ('air','fern','short_grass','azure_bluet','allium'):lookup[block(k)]=True
    # One layer at a time keeps the check below the heap budget.
    safe=np.zeros((len(blocks)-2,size,size),dtype=bool)
    for idx,layer in enumerate(blocks[:-2]):
        safe[idx]=lookup[blocks[idx+1]]&lookup[blocks[idx+2]]&~lookup[layer]&(layer!=block('water'))&corridor
    seen=set()
    queue=deque([(0,71,0)])
    while queue:
        a,h,b=queue.popleft()
        if (a,h,b) in seen:continue
        seen.add((a,h,b))
        for p,q in ((a-1,b),(a+1,b),(a,b-1),(a,b+1)):
            if abs(p)>=BORDER//2 or abs(q)>=BORDER//2:continue
            for y in (h,h+1,h-1):
                if y<49 or y>126 or not safe[y-49,q+HALF,p+HALF]:continue
                if y>h and not lookup[blocks[h-46,b+HALF,a+HALF]]:continue
                if y<h and not lookup[blocks[h-47,q+HALF,p+HALF]]:continue
                if (p,y,q) not in seen:queue.append((p,y,q))
                break
    bad=[]
    for obj in DATA+[dict(pos=(d["pos"][0],60,d["pos"][2]-6)) for d in EXTRA if d["extra"]=="vault"]+[dict(pos=p) for d in EXTRA if d["extra"]=="vault" for p in seals(d)]+[dict(pos=(int(e['Pos'][0]-.5),int(e['Pos'][1]-1),int(e['Pos'][2]-.5))) for batch in entities.values() for e in batch if 'or.res' in e['Tags'] or 'or.shop' in e['Tags']]:
        a,h,b=obj['pos']
        if not any((a+i,y,b+j) in seen for i in range(-2,3) for j in range(-2,3) for y in range(h,h+3)):bad.append(obj['pos'])
    for r in range(3):
        for k in ['altar',*BOSSES]:
            a,h,b=here(r,k)
            if (a,h+1,b) not in seen:bad.append((a,h,b))
        for j in range(3):
            for a,h,b in resonators(r,j):
                if (a,h+1,b) not in seen:bad.append((a,h,b))
    print(len(seen),'reachable positions. Inaccessible locations:',bad,flush=True)
    if bad:raise RuntimeError('Routes need repair')
if __name__=='__main__':
    overview()
    world_info()
    if __import__('os').getenv('PREVIEW'):raise SystemExit
    for rx in range(-4,4):
        for rz in range(-4,4):
            for kind in ['region','entities']:save_region(rx,rz,kind)
            print('Region',rx,rz,flush=True)
