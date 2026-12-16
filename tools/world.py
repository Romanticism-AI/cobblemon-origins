"""Build a fresh overworld as Java Anvil regions. No player data or save template."""
import json, math, io, zlib, struct, uuid, shutil, random
from collections import defaultdict
from pathlib import Path
import numpy as np
import nbtlib as n
from lands import *
from continent import PROFILES, shore, equalize
from geography import masterplan, ecology, RIVER_LINES, channel_points
from echo_mine import approach_points, grade_clear, clear_ray, landmark_ray, CAMERAS, MOUTH, HOIST, ORE_ACCESS
from waterfronts import sculpt, furnish as shore_furnish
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
coast=shore(wobble,strata,fine)
height,temp,humid,divide_crest,floodplain=masterplan(wobble,strata,fine)
hab=ecology(PROFILES,x,z,zone,height,temp,humid)
del temp,humid
height=np.where(heart,70+strata*.4,height)
print('21 geographic profiles',flush=True)
paths=np.zeros_like(x,dtype=bool)
protected=paths.copy()
fixed=paths.copy()
water=paths.copy()
bridge=paths.copy()
bankwalk=paths.copy()
tracks=paths.copy()
routes=[]
def patch(cx,cz,r):
    a=np.s_[cz+HALF-r:cz+HALF+1+r,cx+HALF-r:cx+HALF+1+r]
    return a,np.hypot(x[a]-cx,z[a]-cz)
def flatten(cx,cz,y,r,fade=10):
    # Adaptive feather: a high cut requires a broad graded shoulder.
    q0,d0=patch(cx,cz,r+8)
    fade=max(fade,min(95,int(np.max(np.abs(height[q0]-y))*2.7)))
    a,d=patch(cx,cz,r+fade)
    w=np.clip((r+fade-d)/fade,0,1)
    w=w*w*(3-2*w)
    active=~water[a]&~fixed[a]
    height[a][active]=height[a][active]*(1-w[active])+w[active]*y
    protected[a]|=(d<=r)&~water[a]
    fixed[a]|=(d<=max(1,r-3))&~water[a]
def route(points,width=3,trace=True):
    routes.append(points)
    for (a,y,b),(c,v,d) in zip(points,points[1:]):
        N=max(abs(c-a),abs(d-b))
        if not N:continue
        # Select a contour-biased horizontal corridor; use local terrain height
        # rather than a linear Y interpolation between distant markers.
        def center(t,bend):
            drift=bend*math.sin(math.pi*t)
            return round(a+(c-a)*t+drift*(d-b)/N),round(b+(d-b)*t-drift*(c-a)/N)
        def cost(bend):
            total=0;last=y
            for j in range(0,N+1,10):
                t=j/N;X,Z=center(t,bend)
                if max(abs(X),abs(Z))>1950:return 1e12
                h=float(height[Z+HALF,X+HALF])
                total+=3*(h-last)**2+(.12*(h-(y+(v-y)*t))**2)
                if water[Z+HALF,X+HALF]:total+=900
                last=h
            return total+abs(bend)*.1
        spread=min(N*.30,220)
        bend=min((0,-spread,-spread*.66,-spread*.33,spread*.33,spread*.66,spread),key=cost)
        points2=[center(j/N,bend) for j in range(N+1)]
        profile=np.array([height[Z+HALF,X+HALF] for X,Z in points2],dtype='float32')
        from scipy.ndimage import gaussian_filter1d
        profile=gaussian_filter1d(profile,11)
        # Endpoints merge into the site floors; the center follows topography.
        for i in range(N+1):
            l=max(0,1-i/48);r=max(0,1-(N-i)/48)
            w=max(l,r)
            profile[i]=profile[i]*(1-w)+(y*l+v*r)*w/max(.0001,l+r)
        profile[0]=y;profile[-1]=v
        for j,(X,Z) in enumerate(points2):
            h=round(profile[j]);q,dist=patch(X,Z,width+16)
            weight=np.clip((width+16-dist)/16,0,1)
            weight=weight*weight*(3-2*weight)
            active=~water[q]&~fixed[q]
            height[q][active]=height[q][active]*(1-weight[active])+h*weight[active]
            tracks[q]|=dist<=width
            if trace:paths[q]|=dist<=width
            protected[q]|=dist<=width+2

# The shore is part of the landscape before roads or structures.
for r in range(3):
    for key in WET:
        a,b=pos(r,key);q,_=patch(a,b,150)
        sculpt(r,key,x[q],z[q],strata[q],height[q],water[q],protected[q],fixed[q],bankwalk[q])

for r in range(3):
    a,b=pos(r,'deep')
    q,d=patch(a,b,110)
    height[q]+=np.clip(1-d/110,0,1)**2*15
    # Long ascents and an eroded rim around each high sanctuary.
    # Existing mountain mass supplies the summit; avoid a circular mound/ring.
    q,d=patch(*pos(r,'peak'),160)
    height[q]+=np.clip(1-d/160,0,1)**2*5
    for link in REGIONAL_LINKS[r]:
        points=[approach_points()[0] if r==0 and k=='mine' else here(r,k) for k in link.split()]
        route(points,4 if link.startswith('trail') else 3)
    if r==0:
        route(approach_points(),3)
        route(approach_points(ORE_ACCESS),2,False)
    route([(0,70,0),here(r,'trail')],4)
    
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
        if key!='deep' and key not in WET:
            structural=key in ('mine','den','grotto','altar','camp','ford','haven','lookout','cliff','grave','orchard',*BOSSES)
            flatten(a,b,level(key),14 if key=='mine' else (37 if key in BOSSES or key in ('grotto','altar') else 25 if structural else 19),22)
    # Anchor only the occupied natural bank cells, not a circular platform.
    for d in DATA:
        if d['r']!=r or d['site'] not in WET or d.get('id',0)>=9:continue
        a,h,b=d['pos']
        if d['kind']=='site':continue
        q,dist=patch(a,b,14)
        mask=(dist<=5)&~water[q]
        blend=np.clip((14-dist)/9,0,1)*(~water[q])*(~fixed[q])
        height[q]=height[q]*(1-blend)+70*blend
        height[q][mask&~fixed[q]]=70
        protected[q]|=mask
        fixed[q]|=(dist<=2)&~water[q]
        # Connect to the dry bank through the shore-facing side.
        route([here(r,d['site']),d['pos']],2,False)
# Only actual intersections receive a bridge; no artificial X or plus-shaped piers.
bridge|=water&tracks
protected|=bridge
# Keep the natural casting strip open and do not build decks on casting cells.
for d in DATA:
    if d.get('id',0)<9:continue
    a,h,b=d['pos'];q,dist=patch(a,b,2)
    bridge[q]&=dist>1.5
    paths[q]&=dist>1.5
    tracks[q]&=dist>1.5
    water[b+HALF,a+HALF]=True
    height[b+HALF,a+HALF]=67
# Meltwater and tributaries. Preserve the deck height where a route crosses a river.
bank=np.zeros_like(x,dtype="float32")
rivers=np.zeros_like(paths)
for line in RIVER_LINES:
    for X,Z in channel_points(line):
        if max(abs(X),abs(Z))>1990:continue
        q,dist=patch(X,Z,42)
        bank[q]=np.maximum(bank[q],np.clip((42-dist)/26,0,1))
        rivers[q]|=dist<(12+2*strata[q])
# Only authored wetland basins are flooded; no disconnected random pans.
for r in range(3):
    for k in PLACES:
        q,d=patch(*pos(r,k),46)
        # Natural banks do not sever a drainage line; structures retain clearance.
        if k not in WET:rivers[q]&=d>45
for site in EXTRA:
    rad=62 if site['extra']=='wild' else 42
    q,dist=patch(*site['pos'][::2],rad)
    rivers[q]&=dist>rad-1
rivers&=~bankwalk
rivers&=~water
bank[protected|water]=0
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
# Grade the shared network after every site and coast has been shaped.
# Wet bridge decks use the existing fishing pier elevation.
from traversal import grade
walk=protected & (~water | bridge)
surface=np.rint(height).astype('int16')
surface[bridge]=70
deck=grade(surface,walk,fixed&~water)
height[walk&~water]=deck[walk&~water]
del fixed,walk,surface
riverdeck=rivers & tracks
height[rivers&~sea]=60
height=np.rint(np.minimum(148,height)).astype('int16')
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
# Y indexes represent actual world coordinates from 48 through 175.
blocks=np.zeros((128,size,size),np.uint8)
ids={}
def block(name):
    if name not in ids: ids[name]=len(ids)
    return ids[name]
block('air')
assert height.max()<150
for y in range(48,150):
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
mottle=strata*.40+fine*.16+wobble*.23
for i,(_,_,_,base,cover,bed,_,profile) in enumerate(PROFILES):
    mask=(hab==i)&land
    paint(mask,base)
    paint(mask&(mottle>.56),cover)
    paint(mask&(slope>=2),bed)
    if profile in ('giants','rain','amber','pines','larch'):paint(mask&(canopy<-.23)&(slope<2),'grass_block')
    if profile in ('ridge','ice','fjord','karst') and i<7:paint(mask&(height>91+strata*2)&(slope<3),'snow_block')
    if profile in ('caldera','lava'):paint(mask&(mottle<-.73),'obsidian')
    if profile in ('mesa','salt','dune'):paint(mask&(height%9==0)&(slope>0),'yellow_terracotta')
    if profile=='delta':paint(mask&(mottle<-.4),'clay')
    if i in (1,3,4):
        paint(mask&(height+canopy*2+strata*.7>(76 if i==1 else 82))&(slope<3),'snow_block')
    if i==3:paint(mask&(canopy<-.76),'podzol')
    if i>=14 and profile!='orchard':
        bnames=['brown_terracotta','terracotta','red_sandstone','white_terracotta','orange_terracotta','terracotta'] if profile not in ('caldera','lava') else ['tuff','basalt','blackstone']
        for y in range(62,150):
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
del scree,alluvium,floodplain,divide_crest
# Riverbank substrate tracks the shoreline rather than a circular apron.
from scipy.ndimage import distance_transform_edt
for r in range(3):
    for k in WET:
        q,dist=patch(*pos(r,k),100)
        edge=distance_transform_edt(~water[q])
        apron=land[q]&(edge<8)
        u,v=np.nonzero(apron)
        a,b=u+q[0].start,v+q[1].start
        mat=('gravel','mud','sandstone')[r]
        blocks[height[a,b]-48,a,b]=block(mat)
        outer=land[q]&(edge>=8)&(edge<18)&~paths[q]
        u,v=np.nonzero(outer);a,b=u+q[0].start,v+q[1].start
        blocks[height[a,b]-48,a,b]=block(('grass_block','moss_block','rooted_dirt')[r])
paint(heart,'grass_block')
paint(water,'gravel')
# Only discontinuous remnants of paving survive outside the precinct.
from scipy.ndimage import minimum_filter
paved=paths&~water
core=minimum_filter(paths,size=3)&paved
for r,mat in enumerate(('gravel','coarse_dirt','sandstone')):
    paint(paved&(zone==r)&(core|heart|(mottle>.2)),mat)
paint(core&(mottle>.72),'coarse_dirt')
# Faint animal tracks instead of full roads to every hidden habitat.
paint(tracks&~paths&~water&~bankwalk&(mottle>.35),'coarse_dirt')
blocks[deck[bridge]-48,z[bridge]+HALF,x[bridge]+HALF]=block('spruce_planks')
for a,b in zip(x[bridge],z[bridge]):
    if a%5==0 and b%3==0:box(a,min(top(a,b),int(deck[b+HALF,a+HALF])-1),b,a,int(deck[b+HALF,a+HALF])-1,b,'spruce_log')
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
from architecture import hub as build_hub, gateway, workshop, wayside
from dungeons import mine as build_mine, temple as build_temple, peak as build_peak, vault as build_vault
build_hub(put,box,villager,title,SAGE)
title(0,77,0,HUB)
title(0,73,5,'/trigger origins · Elige tu reino','aqua')
workshop(0,70,21,1,put,box,entity,title)
entity('marker',0,71,0,['or.hub'])
for r,(a,b) in enumerate([(0,-28),(-24,14),(24,14)]):
    gateway(r,a,b,put,box,title)
    workshop(*here(r,'ford'),r,put,box,entity,title)
    workshop(*here(r,'camp'),r,put,box,entity,title)
    build_mine(r,put,box,top)
    build_temple(r,put,box)
    build_peak(r,put,box)
    for idx,key in enumerate(BOSSES):
        a,h,b=here(r,key)
        # Arena is integrated with the room floor; no identical arena circles.
        entity('marker',a,h+1,b,['or.arena',f'or.boss{r*3+idx}'])
        title(a,h+3,b,BOSS_NAMES[r][idx]+' · /trigger origins set 84')
        if idx==2:
            # The egg rests on the structure's own altar plinth.
            entity('block_display',a,h+2,b-4,['or.egg'],block_state=C(Name=S('minecraft:dragon_egg')),transformation=n.parse_nbt('{translation:[-0.5f,0f,-0.5f],scale:[1f,1f,1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}'))
            title(a,h+4,b-4,'Huevo en letargo · '+REALMS[r],'aqua')
# Purpose-built small landing structures, not identical cross-shaped decks.
for r in range(3):
    for key in WET:shore_furnish(r,key,put,box,top)
    wayside(r,put,box)
    for k in HUNTS:
        a,h,b=here(r,k)
        title(a,h+4,b-3,'Caza · '+HUNTS[k][r].title()+' · /trigger origins set 131','yellow')
        entity('marker',a,h+1,b,['or.hunt','or.hunt_'+HUNTS[k][r]])
    for k in ('camp','ford'):
        a,h,b=here(r,k)
        entity('marker',a,h+1,b,['or.post',f'or.post{r*2+int(k=="ford")}'])
        title(a,h+3,b+6,'Viajes · /trigger origins set 132')
for d in EXTRA:
    if d['extra']=='vault':build_vault(d,put,box)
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
# Check clearance in the actual generated voxel grid.
for r in range(3):
    for key,offset in [('mine',(0,5)),('grotto',(0,19)),('den',(0,15))]:
        a,h,b=here(r,key,*offset)
        assert not blocks[h-47:h-44,b+HALF,a+HALF].any(),('blocked mouth',r,key)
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
    for k in range(8):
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
    from visor import export as export_visor
    export_visor(BUILD,blocks,ids,surface)
    del surface
    from world_review import export_review
    export_review(BUILD,blocks,ids,hab,height,land)
    mine_x,mine_y,mine_z=here(0,'mine')
    names=list(ids)
    def echo_read(u,h,v):return names[blocks[mine_y+h-48,mine_z+v+HALF,mine_x+u+HALF]]
    def echo_top(u,v):return top(mine_x+u,mine_z+v)-mine_y
    bad_echo=grade_clear(echo_read,echo_top)
    assert echo_read(*HOIST)=='stripped_spruce_log','Echo Mine hoist landmark is absent'
    visibility=[]
    for u,h,v in CAMERAS:
        eye=(u+.5,echo_top(u,v)+2.62 if v>15 else h+2.62,v+.5)
        mouth=clear_ray(echo_read,eye,tuple(t+.5 for t in MOUTH))
        hoist=landmark_ray(echo_read,eye,tuple(t+.5 for t in HOIST))
        visibility.append((mouth,hoist))
    assert not bad_echo,('Echo Mine exterior clearance',bad_echo[:24])
    assert visibility[0][1] and all(view[0] for view in visibility[1:]),('Echo Mine visibility',visibility)
    print('Echo Mine approach: three-wide clearance; first-person rays (mouth, hoist):',visibility,flush=True)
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
    safe=np.zeros((104,size,size),dtype=bool)
    for idx,layer in enumerate(blocks[:104]):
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
                if y<49 or y>152 or not safe[y-49,q+HALF,p+HALF]:continue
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
