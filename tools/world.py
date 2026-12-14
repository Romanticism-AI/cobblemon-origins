"""Build a fresh overworld as Java Anvil regions. No player data or save template."""
import json, math, io, zlib, struct, uuid, shutil, random
from collections import defaultdict
from pathlib import Path
import numpy as np
import nbtlib as n
from lands import *
from cosmetics import BUILD
from models import png
from nbtlib import Compound as C, String as S, Byte as B, Int as I, Long as L, Double as D, Float as F, List as A

OUT=BUILD/'Tres-Coronas'
OUT.mkdir(exist_ok=True,parents=True)
(OUT/'datapacks').mkdir(exist_ok=True)
rng=random.Random(420713)
size=1024
z,x=np.mgrid[-512:512,-512:512]
noise=np.random.default_rng(805)
def field(step):
    a=noise.normal(size=(size//step+1,size//step+1))
    coords=np.arange(size)/step
    i=coords.astype(int)
    t=(coords-i)**2*(3-2*(coords-i))
    b=a[:,i]*(1-t)+a[:,i+1]*t
    return b[i,:]*(1-t[:,None])+b[i+1,:]*t[:,None]
wobble=field(32)
relief=field(64)*6+3*wobble+field(16)*1.6+field(8)*.58
zone=np.argmin(np.stack([((x-a)**2+(z-b)**2)+wobble*4400*r for r,(a,b) in enumerate(CENTER)]),axis=0)
coast=np.maximum(abs(x),abs(z))+wobble*9
height=70+relief+np.maximum(coast-395,0)*.20
height=np.where(coast>456,height-np.minimum(42,(coast-456)*1.7),height)
height=np.maximum(56,np.minimum(108,height))
paths=np.zeros_like(x,dtype=bool)
protected=paths.copy()
water=paths.copy()
bridge=paths.copy()
routes=[]
def patch(cx,cz,r):
    a=np.s_[cz+512-r:cz+513+r,cx+512-r:cx+513+r]
    return a,np.hypot(x[a]-cx,z[a]-cz)
def flatten(cx,cz,y,r,fade=10):
    a,d=patch(cx,cz,r+fade)
    w=np.clip((r+fade-d)/fade,0,1)
    height[a]=height[a]*(1-w)+w*y
    protected[a]|=d<=r
def route(points,width=3):
    routes.append(points)
    for (a,y,b),(c,v,d) in zip(points,points[1:]):
        N=max(abs(c-a),abs(d-b))
        for j in range(N+1):
            X,Z=round(a+(c-a)*j/N),round(b+(d-b)*j/N)
            h=round(y+(v-y)*j/N)
            q,dist=patch(X,Z,width+6)
            weight=np.clip((width+6-dist)/6,0,1)
            height[q]=height[q]*(1-weight)+h*weight
            paths[q]|=dist<=width
            protected[q]|=dist<=width+2

for r in range(3):
    # Broad stone spines over the main galleries.
    a,b=xy(r,-111,-95)
    height+=np.clip((70-np.hypot(x-a,z-b))*.47,0,23)
    def road(*parts):
        route([here(r,k) if isinstance(k,str) else (xy(r,*k[:2])[0],k[2],xy(r,*k[:2])[1]) for k in parts])
    road('ruin',(24,9,70),'camp',(80,38,70),'pond','grove','pass')
    road('ruin','meadow',(-77,43,71),'wood',(-65,122,73),'pass')
    road('ruin',(-59,-14,70),(-86,-38,70),(-111,-29,70),'mine')
    road('meadow',(-85,18,70),'den',(-176,-50,72),'ridge',(-77,-178,83),'peak')
    road('ruin',(52,-38,72),'temple',(100,-115,76),'cliff',(70,-148,82),'peak')
    road('pond','orchard',(130,-34,72),'temple')
    road('wood',(-142,63,71),'den')
    road('camp','orchard')
    q=here(r,'pass')
    route([q,[(12,71,-75),(-74,71,103),(80,72,83)][r],[(0,70,-30),(-40,70,32),(35,70,31)][r],(0,70,0)],4)
    for key in PLACES:
        if key!='deep':flatten(*[pos(r,key)[0],pos(r,key)[1],level(key)],20 if key!='mine' else 14)
    # Separate water basins with shallow shelves and marked fishing piers.
    for key in ('pond','grove'):
        a,b=pos(r,key)
        q,dist=patch(a,b,22)
        lake=dist<=17
        water[q]|=lake
        height[q]=np.where(lake,66+np.minimum(2,np.maximum(0,dist-14)),height[q])
        bridge[q]|=lake & paths[q]
        for u in range(-18,19):
            for v in (-1,0,1,2,3,7,8):
                X,Z=xy(r,PLACES[key][0][0]+u,PLACES[key][0][1]+v)
                bridge[Z+512,X+512]=True
flatten(0,0,70,26)
height=np.rint(height).astype('int16')
water|=height<63
# Y indexes represent actual world coordinates from 48 through 127.
blocks=np.zeros((80,size,size),np.uint8)
ids={}
def block(name):
    if name not in ids: ids[name]=len(ids)
    return ids[name]
block('air')
for y in range(48,110):
    layer=blocks[y-48]
    layer[height>=y]=block('stone')
    layer[(height>=y)&(height<y+3)]=block('dirt')
    if y<=63: layer[(height<y)&water]=block('water')
    if y<=69: layer[(height<y)&water&(height>=63)]=block('water')
def put(a,h,b,material):
    blocks[h-48,b+512,a+512]=block(material)
def box(a,h,b,c,j,d,material):
    blocks[h-48:j-47,b+512:d+513,a+512:c+513]=block(material)
def top(a,b):return int(height[512+b,512+a])
def paint(mask,m):
    blocks[height[mask]-48,z[mask]+512,x[mask]+512]=block(m)
paint(zone==0,'grass_block')
paint((zone==0)&(wobble>-.42),'snow_block')
paint((zone==0)&(height>83),'packed_ice')
paint(zone==1,'grass_block')
paint((zone==1)&(wobble>1.1),'moss_block')
paint(zone==2,'red_sandstone')
paint((zone==2)&(wobble>.18),'terracotta')
paint((zone==2)&(height>82),'basalt')
paint(water,'gravel')
paint(paths&~water,'dirt_path')
paint(paths&~water&(noise.random(zone.shape)<.20),'gravel')
blocks[70-48,bridge]=block('spruce_planks')
for a,b in zip(x[paths&~water],z[paths&~water]):
    if rng.random()<.009:
        # Inlaid guide stones are flush with the road.
        put(a,top(a,b),b,'ochre_froglight')
for _ in range(8800):
    a,b=rng.randint(-501,501),rng.randint(-501,501)
    if protected[b+512,a+512] or water[b+512,a+512]:continue
    r=zone[b+512,a+512]
    h=top(a,b)
    if r==2 and rng.random()<.61:
        box(a,h+1,b,a,h+rng.randint(1,4),b,'terracotta')
        continue
    wood,leaf=[('spruce_log','spruce_leaves'),('oak_log','oak_leaves'),('acacia_log','acacia_leaves')][r]
    tall=rng.randint(5,9)
    box(a,h,b,a,h+tall,b,wood)
    for j,rad in enumerate([[3,2,2,1,1,0],[2,3,3,2,1],[3,3,2]][r]):
        for u in range(-rad,rad+1):
            for v in range(-rad,rad+1):
                if u*u+v*v>(rad+.28)**2:continue
                y=h+tall-2+j
                if not blocks[y-48,b+512+v,a+512+u]:put(a+u,y,b+v,leaf)

entities=defaultdict(list)
def entity(kind,a,y,b,tags,**data):
    uid=uuid.uuid5(uuid.NAMESPACE_URL,f'origins/{kind}/{a}/{y}/{b}/{tags}')
    obj=C(id=S('minecraft:'+kind),Pos=A[D]([a+.5,y,b+.5]),Motion=A[D]([0,0,0]),Rotation=A[F]([0,0]),
          UUID=n.IntArray(struct.unpack('>iiii',uid.bytes)),Tags=A[S](tags),Invulnerable=B(1),PersistenceRequired=B(1),**data)
    entities[a//16,b//16].append(obj)
def title(a,h,b,name,color='gold'):
    entity('text_display',a,h,b,['or.sign'],text=S(json.dumps(dict(text=name,color=color,bold=True),ensure_ascii=False)),billboard=S('center'),alignment=S('center'),shadow=B(1),line_width=I(230))
def villager(a,h,b,name,tag):
    entity('villager',a,h,b,[tag],NoAI=B(1),Silent=B(1),CustomName=S(json.dumps(dict(text=name,color='gold'))),CustomNameVisible=B(1),VillagerData=C(type=S('minecraft:plains'),profession=S('minecraft:librarian'),level=I(4)))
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
    villager(a,h+1,b-3,SAGES[r]+' · '+REALMS[r],'or.sage')
    title(a,h+4,b-3,'Hablar · /trigger origins set 80')
def hut(a,h,b,r):
    wood=['spruce_planks','oak_planks','acacia_planks'][r]
    roof=['deepslate_tiles','dark_prismarine','polished_blackstone'][r]
    box(a-5,h,b-4,a+5,h,b+4,wood)
    for i in (-4,4):
        for j in (-3,3):box(a+i,h+1,b+j,a+i,h+5,b+j,'stripped_spruce_log')
    box(a-4,h+1,b-3,a+4,h+2,b-3,wood)
    for j in range(5):
        for side in (-1,1):box(a-6,h+4+j,b+(4-j)*side,a+6,h+4+j,b+(4-j)*side,roof)
    box(a,h+4,b,a,h+6,b,'chain')
    put(a,h+3,b,'lantern')
    for i,m in enumerate(['smithing_table','anvil','loom','stonecutter','cartography_table','crafting_table']):put(a-3+i,h+1,b-2,m)
    entity('marker',a,h+1,b,['or.shop'])
    villager(a+3,h+1,b+1,'Intendencia · Taller','or.trader')
    title(a,h+3,b+3,'Taller · /trigger origins set 81','aqua')
for r in range(3):
    ruin(*here(r,'ruin'),r)
    hut(*here(r,'camp'),r)
    # Descending timber-supported gallery with spillways into a circular boss chamber.
    def slab(u,v,y,h,mat):
        a,b=xy(r,u,v)
        box(a,y,b,a,h,b,mat)
    for t in range(-1,86):
        floor=70-min(13,max(0,(t-6)//3))
        half=6 if t<56 else 16
        for du in range(-half-1,half+2):
            u,v=-111+du,-43-t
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
        if key=='den':
            for u in range(-17,18):
                for v in range(-17,18):
                    if abs(u)<4 or abs(v)<4:continue
                    roof=h+7
                    box(a+u,h+1,b+v,a+u,roof,b+v,'stone')
                    if u*u+v*v<256: box(a+u,h+1,b+v,a+u,roof-1,b+v,'air')
            for t in [-9,9]: put(a+t,h+6,b+6,'sea_lantern')
        else:
            arch(a,h,b-6,'stone_bricks','chiseled_stone_bricks')
            if key in ('cliff','temple'):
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
    for key in ['wood','meadow','orchard']:
        a,h,b=here(r,key)
        for u,v in [(4,4),(-6,2),(3,-6),(-7,-3)]:
            box(a+u,h+1,b+v,a+u,h+5,b+v,'oak_log')
            for j in range(3):circle(a+u,h+5+j,b+v,3-j,'oak_leaves')
# Regional landmarks, built away from the marked harvesting and encounter pads.
for r in range(3):
    for key in ['pond','grove']:
        a,h,b=here(r,key)
        for u in range(-16,17,8):
            xx,zz=xy(r,PLACES[key][0][0]+u,PLACES[key][0][1]-1)
            if paths[zz+512,xx+512]:continue
            box(xx,66,zz,xx,72,zz,'spruce_log')
            put(xx,73,zz,'lantern')
    a,h,b=here(r,'camp')
    for side in (-1,1):
        X=a+side*12
        for dx in (-2,2):
            for dz in (-2,2):box(X+dx,h+1,b+dz,X+dx,h+3,b+dz,'stripped_oak_log')
        for j in range(-3,4):
            box(X+j,h+4,b-3,X+j,h+4,b+3,['cyan_wool','yellow_wool','orange_wool'][r] if j%2 else 'white_wool')
        box(X-2,h+1,b-2,X+2,h+1,b-2,'oak_planks')
        for dx,m in enumerate(['flower_pot','hay_block','grindstone']):put(X+dx-1,h+2,b-2,m)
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
        for y in range(13,21):circle(a+8,h+y,b-9,3 if y<18 else 4,'white_concrete' if y%5 else 'red_concrete',True)
        circle(a+8,h+21,b-9,4,'sea_lantern')
        circle(a+8,h+22,b-9,5,'dark_prismarine')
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

for row in DATA:
    a,h,b=row['pos']
    kind=row['kind']
    if kind=='site':
        if row['site'] not in BOSSES:title(a,h+5,b,row['name'],'aqua')
    elif kind=='node':
        i=row['id']
        if 6<=i<9:put(a,h,b,'grass_block')
        if i>=9:put(a,h,b,'spruce_planks')
        box(a,h+1,b,a,h+3,b,'air')
        put(a,h+1,b,NODES[i][3])
        if 3<=i<6:
            for j in range(2,5):put(a,h+j,b,NODES[i][3])
            for j in (5,6):circle(a,h+j,b,2 if j==5 else 1,'oak_leaves')
        entity('interaction',a,h+1,b,['or.node','or.n'+str(i)],width=F(1.06),height=F(1.06),response=B(1))
    else:
        if row['site'] not in ('pond','grove'):
            box(a,h+1,b,a,h+3,b,'air')
        entity('marker',a,h+1,b,['or.hab'],data=C(family=S(row['name'])))
circle(0,70,0,22,'stone_bricks')
circle(0,70,0,16,'cut_sandstone',True)
for r,(a,b) in enumerate([(0,-13),(-14,9),(14,9)]):hut(a,70,b,r)
title(0,74,0,'MERCADO DE LAS TRES CORONAS','gold')
title(0,72,0,'Elige tu reino · /trigger origins','aqua')
assert len(ids)<256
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
    a,b=cx*16+512,cz*16+512
    biome=['snowy_plains','plains','badlands'][zone[b+8,a+8]]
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
    rules=C({k:S('false') for k in 'doFireTick doMobSpawning doMobLoot doWeatherCycle doTraderSpawning mobGriefing doPokemonLoot doDaylightCycle doPatrolSpawning announceAdvancements'.split()})
    rules.update(keepInventory=S('true'),spawnRadius=S('0'),randomTickSpeed=S('0'),doImmediateRespawn=S('true'))
    data=C(DataVersion=I(3955),version=I(19133),Version=C(Name=S('1.21.1'),Id=I(3955),Series=S('main'),Snapshot=B(0)),
      LevelName=S('ORIGINS · Tres Coronas'),initialized=B(1),GameType=I(2),Difficulty=B(2),allowCommands=B(0),
      SpawnX=I(0),SpawnY=I(71),SpawnZ=I(0),BorderSize=D(984),BorderSizeLerpTarget=D(984),BorderCenterX=D(0),BorderCenterZ=D(0),
      DragonFight=C(NeedsStateScanning=B(1),DragonKilled=B(0),PreviouslyKilled=B(0)),Time=L(6000),DayTime=L(6000),GameRules=rules,WorldGenSettings=settings,
      DataPacks=C(Enabled=A[S](['vanilla','fabric','cobblemon','fabric-convention-tags-v2','file/ORIGINS-Data.zip']),Disabled=A[S](['bundle','trade_rebalance'])))
    n.File({'Data':data},gzipped=True).save(OUT/'level.dat')
def overview():
    from PIL import Image
    surface=79-np.argmax(blocks[::-1]!=0,axis=0)
    palette={'snow_block':'bad5d9','packed_ice':'77abc5','water':'327999','grass_block':'86a766','moss_block':'587a45','stone':'89817b','spruce_leaves':'315d58','oak_leaves':'42673c','acacia_leaves':'82833b','red_sandstone':'c58454','terracotta':'daaa72','basalt':'785656','dirt_path':'ffdc96','gravel':'ceb889','spruce_planks':'ad814c','stone_bricks':'9c9591'}
    rgb=np.array([list(bytes.fromhex(palette.get(k,'706567'))) for k in ids])
    color=rgb[blocks[surface,z+512,x+512]]
    gy,gx=np.gradient(surface.astype(float))
    image=Image.fromarray(np.uint8(np.clip(color*(1+np.clip((gy+gx)*.094,-.33,.25))[:,:,None],0,255)))
    image.save(BUILD/'relief.png')
    # Walkable block at foot level, two blocks of clearance. Allow a one-block step.
    from collections import deque
    empty=np.isin(blocks,[block(k) for k in ('air','fern','short_grass','azure_bluet','allium')])
    safe=empty[1:-1]&empty[2:]&~empty[:-2]&(blocks[:-2]!=block('water'))
    seen=set()
    queue=deque([(0,71,0)])
    while queue:
        a,h,b=queue.popleft()
        if (a,h,b) in seen:continue
        seen.add((a,h,b))
        for p,q in ((a-1,b),(a+1,b),(a,b-1),(a,b+1)):
            if abs(p)>490 or abs(q)>490:continue
            for y in (h,h+1,h-1):
                if y<49 or y>126 or not safe[y-49,q+512,p+512]:continue
                if y>h and not empty[h-46,b+512,a+512]:continue
                if y<h and not empty[h-47,q+512,p+512]:continue
                if (p,y,q) not in seen:queue.append((p,y,q))
                break
    bad=[]
    for obj in DATA:
        a,h,b=obj['pos']
        if not any((a+i,y,b+j) in seen for i in range(-2,3) for j in range(-2,3) for y in range(h,h+3)):bad.append(obj['pos'])
    print(len(seen),'reachable positions. Inaccessible locations:',bad,flush=True)
    if bad:raise RuntimeError('Routes need repair')
if __name__=='__main__':
    overview()
    world_info()
    for rx in (-1,0):
        for rz in (-1,0):
            for kind in ['region','entities']:save_region(rx,rz,kind)
            print('Region',rx,rz,flush=True)
