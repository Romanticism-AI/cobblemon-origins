"""Hand-swept Windfold glade tread without changing any native air/solid bit."""
from argparse import ArgumentParser
from collections import Counter,deque
from hashlib import sha256
import json
from math import hypot
from pathlib import Path
from zipfile import ZipFile

from zapdos_windfold_grove import chunk,need,encode,rebuild_region
from offline_anvil import parse_chunk,chunk_nbt
from galespine_lee_spall import records,payload
from rimefold_basin import zip_item

PARENT='ffd32e79538ffe8f89fe2290d273163c55f7d4b7e583a5bf2fa9a7a834e1f467'
ECO='b798b3f9646525b9fdcb5d6c89b68c482f742c0d4fb5a80b1b22faf9d6067997'
# Cross sections hand aligned to a shelf rather than the Manhattan path.
# (x, z, south tread half-width, north tread half-width). Narrow ends
# retain the existing course; the lower glade receives an open sweep.
SECTIONS=((2581,-945,1.0,1.25),(2572,-944,1.3,1.7),(2564,-946,2.0,1.7),
 (2557,-948,1.7,2.3),(2549,-952,2.0,2.75),(2543,-954,2.6,2.4),
 (2535,-957,2.1,2.3),(2527,-956,2.55,2.15),(2519,-954,2.2,1.55),
 (2510,-952,1.55,1.8),(2503,-951,1.6,2.2),(2492,-951,2.2,1.85),
 (2485,-950,2.2,1.55),(2479,-945,1.6,2.15),(2474,-941,1.15,1.0))
# Deliberate stony edge on the uphill side by the glade entry and rock toe.
# The darker inner cobble positions stay flush and never block a stance.
SEAMS=(((2553,-952),(2549,-955),(2543,-957)),((2519,-957),(2514,-956),(2510,-954)),
       ((2495,-954),(2491,-954),(2487,-953)),((2479,-948),(2477,-946),(2475,-944)))
BOX=(2469,-962,2586,-931)
SOILS={'minecraft:andesite','minecraft:tuff','minecraft:moss_block','minecraft:stone','minecraft:basalt',
       'minecraft:clay','minecraft:smooth_basalt','minecraft:blackstone'}
PLANTS={'minecraft:short_grass','minecraft:fern'}
MATERIALS=('minecraft:tuff','minecraft:andesite','minecraft:stone','minecraft:basalt')

def sha(data):return sha256(data).hexdigest()
def d(a,b):return hypot(a[0]-b[0],a[1]-b[1])

def xy_range():
    x,z,X,Z=BOX
    return range(x,X+1),range(z,Z+1)

def point_segment(x,z,a,b):
    dx=b[0]-a[0];dz=b[1]-a[1];size=hypot(dx,dz)
    t=max(0.,min(1.,((x-a[0])*dx+(z-a[1])*dz)/(size*size)))
    lat=(dz*(x-a[0])-dx*(z-a[1]))/size # positive toward south-facing (downhill) side
    distance=hypot(x-a[0]-t*dx,z-a[1]-t*dz)
    width=(a[2 if lat>0 else 3]*(1-t)+b[2 if lat>0 else 3]*t)
    return distance,width

def profile(x,z):
    aim=min((point_segment(x,z,a,b) for a,b in zip(SECTIONS,SECTIONS[1:])),key=lambda p:p[0])
    return aim[0]/aim[1]

def join_rows():
    d0=set()
    for row in SEAMS:
        for p,q in zip(row,row[1:]):
            n=max(abs(p[0]-q[0]),abs(p[1]-q[1]))
            d0.update((round(p[0]+(q[0]-p[0])*j/n),round(p[1]+(q[1]-p[1])*j/n)) for j in range(n+1))
    return d0

def caps(parent,base,trail):
    tops={}
    for (x,y,z),m in base.items():
        if m in SOILS and (x,z) not in tops:tops[x,z]=y
        if m in SOILS:tops[x,z]=max(tops[x,z],y)
    seams=join_rows();lower={(x,z) for x,_,z in trail[66:220]};edits={};walkable=set();carried=set()
    material_count=Counter()
    X,Z=xy_range()
    for z in Z:
        for x in X:
            pos=x,z
            if pos not in tops:continue
            y=tops[pos];key=x,y,z
            if key not in parent or any((x,y+i,z) in parent for i in (1,2,3)):continue
            before=parent[key];source=base[key]
            if before not in SOILS:continue
            s=profile(x,z)
            if pos in lower and s>1.04 and before in MATERIALS[:3]:
                # Erase only the redundant thread of the original footpath.
                if source!=before:edits[key]=source
                continue
            if s>1.21:continue
            if s<=1.04:walkable.add(pos)
            # Broad soft turf discontinuities on the edge, never rectangular
            # pavers. Each short exposed shelf gets a different grain mix.
            f=(x*11-z*19+(x*z)%17)%31
            if pos in seams:
                m='minecraft:basalt' if f<13 else 'minecraft:andesite'
            elif s<.65:
                m='minecraft:tuff' if f<22 else 'minecraft:andesite'
            elif s<.96:
                m='minecraft:tuff' if f<12 else ('minecraft:andesite' if f<28 else source)
            else:
                m=source if f<18 else ('minecraft:tuff' if f<25 else 'minecraft:andesite')
            if m!=before:edits[key]=m
            if pos in lower:carried.add(pos)
    need(len(walkable)>420 and len(carried)>100,('review ribbon fails to cover actual trail',len(walkable),len(carried)))
    # The smooth appearance isn't sufficient: check an ordinary dry stance
    # path through the physically clear core of the proposed ribbon.
    start=tuple([trail[72][0],trail[72][2]])
    stop=tuple([trail[212][0],trail[212][2]])
    for p in (start,stop):need(p in walkable,'Ribbon endpoints not dry')
    q=deque([start]);back={start:None}
    while q and stop not in back:
        x,z=q.popleft()
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            t=(x+dx,z+dz)
            if t not in back and t in walkable and abs(tops[t]-tops[x,z])<=1:
                back[t]=x,z;q.append(t)
    need(stop in back,'Ribbon has no native dry route')
    path=[stop]
    while path[-1]!=start:path.append(back[path[-1]])
    path.reverse()
    for p in edits:material_count[parent[p]+'→'+edits[p]]+=1
    return edits,{'clearRibbonColumns':len(walkable),'retainedGladeTread':len(carried),
       'nativeRibbonSteps':len(path)-1,'ribbonCenterFeet':[[x,tops[x,z]+1,z] for x,z in path],
       'materialChanges':dict(sorted(material_count.items()))}

def load(containers,trail_bounds):
    patches={};vertices={}
    opt={'extra_dry':{'moss_block'},'persistent_spruce':True,'wetland_plants':True}
    x,z,X,Z=trail_bounds
    for cz in range(z//16,Z//16+1):
        for cx in range(x//16,X//16+1):
            name,i=chunk(cx,cz)
            for v in containers:
                patches.setdefault(v,{})
                if name not in patches[v]:patches[v][name]=records(v.read(name))
                if i not in patches[v][name]:continue
                local=parse_chunk(payload(patches[v][name][i]),cx,cz,**opt)
                vertices.setdefault(v,{}).update({(cx*16+a,y,cz*16+b):m for (a,y,b),m in local.items()})
    return patches,vertices

def build(parent,ecology,out):
    need(sha(parent.read_bytes())==PARENT and sha(ecology.read_bytes())==ECO,'Unreviewed path source')
    with ZipFile(parent) as old,ZipFile(ecology) as eco:
        receipt=json.loads(old.read('geometry-receipt.json'));trail=receipt['composition']['windfoldGrove']['centerLineFeet']
        packet,vertices=load((old,eco),BOX)
        before=vertices[old];edits,proof=caps(before,vertices[eco],trail)
        edits_local={}
        for (x,y,z),m in edits.items():
            name,i=chunk(x//16,z//16)
            edits_local.setdefault(name,{}).setdefault(i,{})[x%16,y,z%16]=m
        native_receipt={}
        opt={'extra_dry':{'moss_block'},'persistent_spruce':True,'wetland_plants':True}
        with ZipFile(out,'x') as result:
            for name,state in sorted(receipt['regions'].items()):
                block=old.read(name)
                need(sha(block)==state['sha256'],'Region source corrupted')
                if name in edits_local:
                    rx,rz=map(int,name.removesuffix('.mca').split('.')[1:])
                    oldrows=packet[old][name];replaced=dict(oldrows)
                    for i,delta in edits_local[name].items():
                        cx,cz=rx*32+i%32,rz*32+i//32
                        v=parse_chunk(payload(oldrows[i]),cx,cz,**opt)
                        need(delta.keys()<=v.keys() and all(v[p] in SOILS and delta[p] in SOILS for p in delta),'Would alter collisions or non-soil')
                        data=chunk_nbt(cx,cz,v|delta,persistent_spruce=True,wetland_plants=True)
                        k=parse_chunk(data,cx,cz,**opt)
                        need(k==v|delta and k.keys()==v.keys(),'Changed non-air bits during native write')
                        replaced[i]=encode(data)
                    new=rebuild_region(block,replaced)
                    need(records(new)==replaced,'Rebuilt region mismatch')
                    block=new;state['sha256']=sha(block);native_receipt[name]=len(edits_local[name])
                zip_item(result,name,block)
            proof.update({'parent':PARENT,'nativeOccupancyUnchanged':True,'supportHeightsUnchanged':True,'treesAndPlantsUnchanged':True,
                'changedTopVoxels':len(edits),'changedRegions':native_receipt,'visualApproval':False,'nativePlayer':False})
            receipt['composition']={'windfoldGrove':receipt['composition']['windfoldGrove'],'windfoldTread':proof,'notAPlayableSave':True}
            zip_item(result,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
            zip_item(result,'README.txt',b'OFF native tread only; no changes to air/solid bits, tree, native world, or gameplay.\n')
    return {**proof,'sha256':sha(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','ecology','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
