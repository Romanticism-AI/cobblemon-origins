"""Cinderwake Scar: authored dry volcanic erosion in the retained Moltres terrain."""
from argparse import ArgumentParser
from collections import Counter,deque
from math import hypot
from pathlib import Path
from zipfile import ZipFile
import json

from windfold_tread_review import SOILS,load,sha,chunk,encode,rebuild_region,zip_item
from windfold_stormfern_survey import walking,standable
from zapdos_windfold_grove import tree,segment
from zapdos_ecological_surface import need
from offline_anvil import chunk_nbt,parse_chunk
from galespine_lee_spall import records,payload

PARENT='a22a5e31abd3ba66beb77ebe8599490ccfb4de3c401cf4a65a57ecbb09891206'
OLD='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
BOX=(-652,2158,-418,2250)
ERODE=((-622,2236,3,2,1),(-614,2231,6,5,3),(-603,2227,8,6,5),(-589,2223,11,8,6),
 (-573,2220,12,9,7),(-559,2223,10,10,6),(-544,2227,13,8,7),
 (-532,2225,15,9,8),(-519,2219,13,12,8),(-507,2216,11,11,7),
 (-491,2214,12,9,7),(-472,2211,10,10,5),(-459,2206,9,8,5),(-447,2200,7,6,4),
 (-437,2196,5,4,3),(-426,2193,3,4,1))
# Separate staggered buttresses, sharing a weathered regional foundation.
FINS=((-571,2237,12,7,5,.34),(-549,2239,9,7,7,-.29),(-529,2240,15,8,10,.42),
      (-512,2237,12,7,13,.27),(-500,2232,10,7,15,-.35),(-484,2231,9,6,8,.40),
      (-466,2225,10,5,7,.27),(-448,2216,7,6,5,.45))
TRAIL=((-640,2224),(-622,2218),(-602,2208),(-583,2206),(-560,2208),(-540,2209),
       (-518,2202),(-496,2197),(-474,2197),(-450,2188),(-427,2184))
SURVIVORS=((-602,2217,6,3,-2,0,2,'flag'),(-577,2213,5,3,-1,0,2,'flag'),
           (-551,2215,6,3,-2,0,3,'fork'),(-514,2209,6,3,-2,-1,2,'flag'),
           (-485,2203,5,2,-1,0,2,'flag'),(-450,2194,6,3,-2,0,2,'flag'))
BEDS=((-612,2221,3,2),(-587,2212,4,2),(-553,2215,3,3),(-516,2211,4,2),(-477,2203,3,2),(-451,2195,3,3))
SOLID=SOILS|{'minecraft:terracotta','minecraft:cobblestone','minecraft:calcite','minecraft:granite'}

def relief(cells):
    out={}
    for (x,y,z),m in cells.items():
        if m in SOLID:out[x,z]=max(out.get((x,z),-65),y)
    return out

def sections():
    for a,b in zip(ERODE,ERODE[1:]):
        n=b[0]-a[0]
        for dx in range(n):
            yield (a[0]+dx,*[a[i]+(b[i]-a[i])*dx/n for i in range(1,5)])
    yield ERODE[-1]

def compose(world):
    h=relief(world);route=[]
    for a,b in zip(TRAIL,TRAIL[1:]):
        seg=segment(h,a,b);route.extend(seg if not route else seg[1:])
    # Leave the existing protected stair context and all original retreat
    # stations unchanged. The scar is well east of them.
    keep={(x+dx,z+dz) for x,z in route for dx in (-1,0,1) for dz in (-1,0,1)}
    edits={};carve=set();profile={};uprock={};dist={};geo=h.copy()
    for x,z0,n,s,depth in sections():
        mid=round(z0)
        for z in range(mid-round(n)-3,mid+round(s)+4):
            p=x,z
            if p in keep or p not in h:continue
            span=n if z<mid else s
            q=abs(z-z0)/span
            if q>1.08:continue
            incision=round(depth*max(0.,1-q**1.40))
            if q<.36 and ((x+z)%11)<3:incision+=1
            y=h[p]-incision
            for k in range(y+1,h[p]+1):
                need(world.get((x,k,z)) in SOLID,'Would carve older cover');carve.add((x,k,z))
            mat=('basalt' if q<.32 else 'blackstone' if q<.57 and (x*2-z)%15<7 else
                 'terracotta' if q>.61 and (x-2*z)%17<8 else 'tuff')
            edits[x,y,z]='minecraft:'+mat;geo[p]=y;profile[p]=y;dist[p]=q
    for x,z,rx,rz,n,twist in FINS:
        for u in range(-rx,rx+1):
            for v in range(-rz,rz+1):
                a,b=x+u,z+v;p=a,b
                if p not in h or p in keep or dist.get(p,100)<.58:continue
                shape=(u/rx)**2+((v-twist*u)/rz)**2
                if shape>1.04:continue
                hold=round(n*max(0.,1-shape)**.47)
                if hold:uprock[p]=max(uprock.get(p,-65),h[p]+hold)
    for (x,z),y in uprock.items():
        base=geo[x,z]
        for k in range(base+1,y+1):
            mat=('terracotta' if k<=base+3 and (x+z+k)%7!=2 else
                 'andesite' if k<=base+5 else 'basalt' if (x-k)%9<7 else 'blackstone')
            edits[x,k,z]='minecraft:'+mat
        geo[x,z]=y
    # Modest warm tuff and broken ash at the trail's inner edge only:
    # no terrain grade/support changes on the handline.
    for i,(x,z) in enumerate(route):
        if x<-620:continue
        a=(x,h[x,z],z)
        if i%17 in (1,2,3,4,5):
            edits[a]='minecraft:tuff' if i%5 else 'minecraft:terracotta'
    nature={}
    def plant(x,y,z,m,q):
        if (x,z) not in geo or (x,z) in keep or y<=geo[x,z] or (x,y,z) in edits or ((x,y,z) in world and (x,y,z) not in carve):return
        if (x,y,z) not in nature or m=='spruce_log':nature[x,y,z]='minecraft:'+m
    grown=0
    for stem in SURVIVORS:
        x,z=stem[:2]
        if (x,z) in keep or dist.get((x,z),100)<.58:continue
        tree(geo,stem,plant,keep);grown+=1
    for x,z,rx,rz in BEDS:
        for v in range(-rz,rz+1):
            for u in range(-rx,rx+1):
                p=(x+u,z+v)
                if p not in geo or p in keep or (u/rx)**2+(v/rz)**2>1.0 or (u*7+v*11+x)%13 not in (3,5,6):continue
                a,b=p;y=geo[p]
                if (a,y+1,b) in nature or (a,y+1,b) in world or (a,y+1,b) in edits:continue
                if geo[p]-h[p]>1 or dist.get(p,100)<.68:continue
                edits[a,y,b]='minecraft:moss_block';plant(a,y+1,b,'fern' if (a+b)%3 else 'short_grass',1)
    dry={p:m for p,m in world.items() if p not in carve}|edits
    roots={p for p in nature if (p[0],p[1]-1,p[2]) in dry}
    seen=roots.copy();q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for a,b,c in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            t=(x+a,y+b,z+c)
            if t in nature and t not in seen:seen.add(t);q.append(t)
    need(all(nature[p]=='minecraft:spruce_leaves' for p in nature.keys()-seen),'Detached wood or dry fern: '+str(sorted((p,nature[p]) for p in nature.keys()-seen if nature[p]!='minecraft:spruce_leaves')))
    dry.update({p:nature[p] for p in seen})
    feet=[(x,h[x,z]+1,z) for x,z in route]
    need(198<=len(feet)-1<=280,'Reviewed volcanic route not within intended scale')
    need(all(standable(dry,p) for p in feet),'Authored ridge obstructs preserved tread')
    need(all(abs(a[0]-b[0])+abs(a[2]-b[2])==1 and abs(a[1]-b[1])<=1 for a,b in zip(feet,feet[1:])), 'Unsafe north-terrace move')
    old_contact=(-641,129,2224)
    from_den=walking(dry,old_contact,feet[0])
    need(len(from_den)<=5,'Detached from the proved Embercrust–Rhyolite bank')
    return dry,{'name':'Cinderwake Scar','initiallyOff':True,'nativeClient':False,'activeLava':False,
        'trailSteps':len(feet)-1,'connectionFromExistingBankSteps':len(from_den)-1,'trailFeet':[list(p) for p in feet],
        'maximumErosion':max(h[p]-y for p,y in profile.items()),'maximumNewRim':max(y-h[p] for p,y in uprock.items()),
        'erosionColumns':sum(h[p]!=y for p,y in profile.items()),'rimColumns':len(uprock),
        'anchoredScrubTreeForms':grown,'newBlocks':len(dry.keys()-world.keys()),'removedNewSubstrateBlocks':len(world.keys()-dry.keys()),
        'visualApproval':False}

def build(inherited,parent,out):
    need(sha(inherited.read_bytes())==OLD and sha(parent.read_bytes())==PARENT,'Expected exact Cinderwake terrain sources')
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as host,ZipFile(inherited) as base:
        manifest=json.loads(host.read('geometry-receipt.json'));loaded,worlds=load((host,),BOX);before=worlds[host]
        dry,proof=compose(before);delta={}
        for v in before.keys()|dry.keys():
            if before.get(v)==dry.get(v):continue
            x,y,z=v;name,i=chunk(x//16,z//16)
            delta.setdefault(name,{}).setdefault(i,{})[x%16,y,z%16]=dry.get(v)
        counts={};net=0
        with ZipFile(out,'x') as dst:
            for name,row in sorted(manifest['regions'].items()):
                data=host.read(name);need(sha(data)==row['sha256'],'Cinderwake input region drift')
                if name in delta:
                    ex=records(base.read(name)) if name in base.namelist() else {}
                    old=loaded[host][name];after=dict(old);r=0
                    rx,rz=map(int,name.removesuffix('.mca').split('.')[1:])
                    for i,patch in delta[name].items():
                        need(i not in ex,f'Cinderwake would touch inherited authored packet {name}/{i}')
                        cx,cz=32*rx+i%32,32*rz+i//32
                        cells=parse_chunk(payload(old[i]),cx,cz,**opts);new=cells.copy()
                        for p,m in patch.items():
                            if m is None:del new[p]
                            else:new[p]=m
                        raw=chunk_nbt(cx,cz,new,persistent_spruce=True,wetland_plants=True)
                        need(parse_chunk(raw,cx,cz,**opts)==new,'Volcanic packet readback mismatch')
                        r+=len(new)-len(cells);after[i]=encode(raw)
                    data=rebuild_region(data,after);need(records(data)==after,'Native bank encoding drift')
                    row['sha256']=sha(data);row['dry_blocks']+=r;counts[name]=len(delta[name]);net+=r
                zip_item(dst,name,data)
            need(net==len(dry)-len(before),'Native dry block delta drift')
            proof.update({'parent':PARENT,'changedRegions':counts,'netDryBlocks':net,'preservedAllInheritedPackets':True})
            manifest['dry_blocks']+=net;manifest['composition']['cinderwakeScar']=proof
            zip_item(dst,'geometry-receipt.json',json.dumps(manifest,sort_keys=True).encode()+b'\n')
            zip_item(dst,'README.txt',b'OFF dry volcanic sculpture only. No installed gameplay, lava, root hunts, or native client proof.\n')
    return {**proof,'sha256':sha(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('inherited','parent','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
