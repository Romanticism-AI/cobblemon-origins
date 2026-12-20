"""Stormlee Raincrown: dry, grounded split shed and windward shrine setting."""
from argparse import ArgumentParser
from collections import Counter,deque
from pathlib import Path
from zipfile import ZipFile
import json

from articuno_moraine_ecology import OLD,digest,OPTS
from zapdos_ecological_surface import need,records,payload,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from stormlee_weather_feather import exact_walk,ALTAR
from galespine_lee_spall import first_hit

PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
ORIGINAL='bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68'
REGION='region/r.1.0.mca'
PAD=(672,79,290);EYE=(672.5,80.62,290.5)
RAIN=(666,79,290);BENCH=(677,79,289);DESK=(678,79,301)
EXIT=(672,76,320);ROAD=(672,78,336);APPROACH=(672,78,312)
SERVICES=(RAIN,BENCH,DESK,EXIT,ROAD)
WINDOW=(657,251,712,343)
ADJ=((1,0,0),(-1,0,0),(0,-1,0),(0,1,0),(0,0,1),(0,0,-1))
# Hand laid weathered volcanic foot, stronger to the windward west and
# shallower beside the open east catch edge. Tuples x range, z range, toe
# height, bank crown. Range manually splits exposed shelving at two bays.
OUTCROP=((657,661,266,284,76,84),(662,666,262,279,76,84),
 (667,671,260,275,75,82),(672,677,260,275,74,81),
 (678,683,262,278,74,82),(684,688,265,284,74,81),(689,694,270,281,73,78))
# Cross sections of two descending gutters. The upwind oak rib forms a
# stepped folded arrival hood; its downstream side is intentionally
# independent from the open-air level gauge and older Hall.
ROOF=((268,664,681,87,668),(269,662,684,88,669),(270,661,685,89,669),
      (271,661,687,89,670),(272,660,686,90,670),(273,660,685,90,671),
      (274,661,684,89,671),(275,662,683,89,671),(276,663,682,88,672),
      (277,663,682,88,672),(278,665,681,87,672),(279,667,680,87,672),
      (280,668,677,86,672))
WINGS=(
  (663,83,279,'copper_block'),(664,83,279,'yellow_terracotta'),(664,84,279,'yellow_terracotta'),
  (665,83,279,'yellow_terracotta'),(665,82,279,'copper_block'),(666,82,279,'yellow_terracotta'),
  (667,82,279,'yellow_terracotta'),(668,82,279,'copper_block'),
  (675,83,279,'copper_block'),(676,83,279,'yellow_terracotta'),(677,83,279,'yellow_terracotta'),
  (677,84,279,'copper_block'),(678,84,279,'yellow_terracotta'),(679,85,279,'yellow_terracotta'),
  (680,85,279,'copper_block'),(680,84,279,'copper_block'),(681,85,279,'yellow_terracotta'),
)

def xy(i):return 32+i%32,i//32

def decode(i,p):return parse_chunk(payload(p),*xy(i),**OPTS)

def read(chunks,window=WINDOW):
    x0,z0,x1,z1=window;out={}
    for i,p in chunks.items():
        cx,cz=xy(i)
        if 16*cx>x1 or 16*cx+15<x0 or 16*cz>z1 or 16*cz+15<z0:continue
        for (x,y,z),m in decode(i,p).items():
            X,Z=x+16*cx,z+16*cz
            if x0<=X<=x1 and z0<=Z<=z1:out[X,y,Z]=m
    return out

def build_shape(old):
    planned={};families={}
    def put(x,y,z,kind,family):
        p=x,y,z
        if p in old or (277<=z<=280 and 670<=x<=674 and 85<=y<=86):return
        need(x>656 and z<=284,'Crosses the neutral reserve or protected arrival pad')
        planned[p]='minecraft:'+kind;families[p]=family

    for x0,x1,z0,z1,toe,crown in OUTCROP:
        for x in range(x0,x1+1):
            a=z0+abs(x-(x0+x1)//2)//2;b=z1-abs(x-(x0+x1)//2)//3
            for z in range(a,b+1):
                H=toe+min(max(0,min(z-a,b-z)),crown-toe)
                if x>=684:H-=int(x>=688)
                for y in range(68,H+1):
                    k='basalt' if y<=H-3 else ('smooth_basalt' if (7*x+z)%13<4 else 'tuff')
                    put(x,y,z,k,'storm-side natural bank')

    # Actual backed box recess behind original altar: the northern
    # screen rises from old footing and never projects through the
    # court's protected stepped platform or original copper gauges.
    for z,x0,x1,minY,H in ((273,662,682,78,84),(272,661,684,78,85),(271,661,685,78,86),
                           (270,662,686,80,87),(269,664,683,81,87)):
        for x in range(x0,x1+1):
            top=H-max(0,abs(x-672)-6)//3
            for y in range(minY,top+1):
                mat=('polished_diorite' if y>=83 and abs(x-672)<=10 and z>=271 else
                     ('tuff_bricks' if y>=81 and (z==273 or abs(x-672)<3) else 'smooth_basalt'))
                if y==top and abs(x-672)>5:mat='polished_tuff'
                put(x,y,z,mat,'stepped wind screen')

    # Load-bearing blackstone shoulders connect actual roof timbers to
    # the bedrock behind the court, not standalone upright decorations.
    for x,z,h in ((661,272,87),(663,274,87),(664,275,86),(683,272,87),
                  (682,274,86),(681,276,86),(675,269,88)):
        for a in (0,1):
            for b in (0,1):
                for y in range(79,h+1):
                    put(x+a,y,z+b,'blackstone' if y<84 else 'dark_oak_planks','braced roof spring')

    for z,lo,hi,ridge,center in ROOF:
        if z>275:continue
        for x in range(lo,hi+1):
            if center-1<=x<=center+4 and 269<=z<=275:continue
            h=ridge-(center-x)//3 if x<center else ridge-(x-center)//4
            copper=x in (lo,hi) or x in (center-2,center+5) and z in (270,272,274)
            palette='copper_block' if copper else ('dark_oak_planks' if (z in (268,270,273,277,280) or x in (lo+1,hi-1)) else 'spruce_planks')
            put(x,h,z,palette,'real split runoff roof')
            if z in (270,273,277) or abs(x-center)<=1:
                put(x,h-1,z,'dark_oak_planks','timber tie beam')
            if x in (lo+1,hi-1):
                put(x,h+1,z,'copper_block' if x==hi-1 else 'blackstone','upper gutter edge')
    # Add two rooted wind-crest inlay faces, leaving sight of the historic
    # central copper and cyan altar unchanged.
    for x,y,z,k in WINGS:
        for b in range(277,z):
            put(x,y,b,'polished_tuff' if y<84 else 'polished_diorite','fixed wing relief backing')
        put(x,y,z,k,'Zapdos wing inlay')

    linked={p for p in planned if any((p[0]+a,p[1]+b,p[2]+c) in old for a,b,c in ADJ)}
    queue=deque(linked);reached=set(linked)
    while queue:
        x,y,z=queue.popleft()
        for a,b,c in ADJ:
            p=x+a,y+b,z+c
            if p in planned and p not in reached:reached.add(p);queue.append(p)
    unattached=planned.keys()-reached
    need(len(unattached)<90,'A main storm roof or windwall panel floats')
    for p in unattached:del planned[p];del families[p]
    return planned,dict(Counter(families.values())),len(linked)

def render_archive(original,parent,out):
    need(tuple(digest(f.read_bytes()) for f in (original,parent))==(OLD,PARENT),'Wrong exact Stormlee source')
    with ZipFile(original) as orig,ZipFile(parent) as base:
        raw=base.read(REGION);need(raw==orig.read(REGION) and digest(raw)==ORIGINAL,'Canonical enclosure differs')
        prior=records(raw);world=read(prior)
        addon,families,contacts=build_shape(world)
        bins={}
        for (x,y,z),mat in addon.items():bins.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]=mat
        outp=dict(prior)
        for i,extra in sorted(bins.items()):
            old=decode(i,prior[i]) if i in prior else {}
            need(not old.keys()&extra.keys(),'Original Stormlee voxel replaced')
            N=chunk_nbt(*xy(i),old|extra,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(N,*xy(i),**OPTS)==old|extra,'Original native data differs')
            outp[i]=encode(N)
        native=rebuild_region(raw,outp)
        need(records(native)==outp and read(outp)==world|addon,'Native Stormlee local replay drift')
        W=(512,0,1023,511)
        old_feet=exact_walk(read(prior,W));new_feet=exact_walk(read(outp,W))
        need(old_feet==new_feet,'Some original reachable stance or distance changes')
        for x in range(670,675):
            for z in range(288,293):
                need(world[x,78,z]=='minecraft:andesite' and all((x,y,z) not in world|addon for y in range(79,83)),
                     'Original 5x5 spawn reserve differs')
        for aim in ALTAR:
            t=tuple(q+.5 for q in aim)
            need(first_hit(world,EYE,t)==first_hit(world|addon,EYE,t)==aim,'Signed Stormlee altar sightlines changed')
        full=json.loads(base.read('geometry-receipt.json'));regions=full['regions']
        regions[REGION]['sha256']=digest(native);regions[REGION]['dry_blocks']+=len(addon);full['dry_blocks']+=len(addon)
        delta=len(outp)-len(prior)
        regions[REGION]['chunks']+=delta;full['terrain_chunks']+=delta
        summary={'parent':PARENT,'region':REGION,'sourceRegionSha256':ORIGINAL,'newRootedNativeVoxels':len(addon),
            'existingRootContacts':contacts,'sameExistingReachableStances':len(new_feet),
            'actualServices':{str(k):new_feet[k] for k in SERVICES},'authoredFamilies':families,
            'nativePacketsChanged':len(bins),'newPackets':delta,'originalPad':PAD,'originalYawDegrees':180,
            'headroomBlocks':4,'oldVoxelsRemoved':0,'nativeClient':False,'visualApproval':False,'runtimeEnabled':False}
        full['composition']['stormleeRaincrown']=summary
        with ZipFile(out,'x') as z:
            for n,row in sorted(regions.items()):
                v=native if n==REGION else base.read(n)
                need(digest(v)==row['sha256'],'Nonlocal regions altered')
                zip_item(z,n,v)
            zip_item(z,'geometry-receipt.json',json.dumps(full,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Stormlee Raincrown geometry-only review. No water, arrival change or installation.\n')
    return {**summary,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','out'):p.add_argument(k,type=Path)
    print(json.dumps(render_archive(**vars(p.parse_args())),indent=2))
