"""Hand-shaped dry Windfold catchwater with separately contained inert source states."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json

from windfold_tread_review import SOILS,load,sha,chunk,encode,rebuild_region,zip_item
from windfold_stormfern_survey import walking,standable
from zapdos_windfold_grove import tree
from zapdos_ecological_surface import need
from offline_anvil import chunk_nbt,parse_chunk,field,tag_array,padded_words,decode_words,MIN_Y
from galespine_lee_spall import records,payload
from fulgar_backwater_wet import SENTINEL,WATER,FAKE_FIELD,SOURCE_FIELD,read_wet

PARENT='10d9509c52574a9783153b81a9800139f20789dce963ad84fbb316c4b464992a'
BOX=(2390,-1130,2499,-935)
SURVEY_BOX=(2390,-1130,2499,-1040)
RANGES=((-1104,2447,2452),(-1101,2443,2456),(-1098,2440,2458),(-1094,2436,2455),
        (-1089,2431,2451),(-1084,2430,2448),(-1080,2431,2446),(-1077,2435,2445),(-1074,2438,2443))
LEVEL=73
REGION='region/r.4.-3.mca'
SILL=((2439,74,-1073),(2438,74,-1070),(2435,73,-1066),(2432,72,-1061),(2428,71,-1056),(2426,71,-1051),(2421,70,-1047))
# Native eye position and shield trees on the eastern, rising side.
WATCH=(2450,-1086)
TREES=((2455,-1091,9,4,-2,0,3,'flag'),(2455,-1081,11,4,-1,1,4,'tall'),
       (2449,-1076,7,3,-1,0,3,'fork'))
OUTCROPS=((2442,-1103,3,2,3),(2456,-1098,4,3,3),(2430,-1090,3,4,4),
          (2428,-1084,4,2,3),(2447,-1080,3,2,2),(2435,-1073,2,2,2))
ADJ=((1,0),(-1,0),(0,1),(0,-1))
PASSABLE={'minecraft:short_grass','minecraft:fern','minecraft:air'}

def ground(w):
    c={}
    for (x,y,z),m in w.items():
        if m in SOILS:c[x,z]=max(c.get((x,z),-65),y)
    return c

def walk_line(rows):
    out=[]
    for a,b in zip(rows,rows[1:]):
        n=max(abs(a[0]-b[0]),abs(a[2]-b[2]))
        for i in range(n):
            out.append(tuple(round(u+(v-u)*i/n) for u,v in zip(a,b)))
    return out+[rows[-1]]

def pool_columns():
    base={}
    for (z0,l0,r0),(z1,l1,r1) in zip(RANGES,RANGES[1:]):
        for z in range(z0,z1+1):
            a=(z-z0)/(z1-z0)
            l=round(l0+a*(l1-l0));r=round(r0+a*(r1-r0))
            if z in (-1100,-1091,-1086):l-=1
            if z in (-1102,-1096,-1082,-1078):r+=1
            for x in range(l,r+1):base[x,z]=(l,r)
    return base

def containment(dry,water):
    contacts=Counter()
    for (x,y,z) in water:
        need((x,y,z) not in dry,'Source overlaps dry solids')
        for dx,dy,dz in ((-1,0,0),(1,0,0),(0,0,-1),(0,0,1),(0,-1,0)):
            q=x+dx,y+dy,z+dz
            if q in water:continue
            need(dry.get(q,'minecraft:air') not in PASSABLE,'Uncontained still-water coordinate: '+str(q))
            contacts[q]+=1
    return contacts

def geometry(w,entry):
    top=ground(w);pool=pool_columns()
    need(all(p in top for p in pool),'Tarn falls off authored substrate')
    shore=set()
    for x,z in pool:
        shore.update((x+dx,z+dz) for dx,dz in ADJ if (x+dx,z+dz) not in pool)
    remove=set();new={};water={};bed={};allowed=SOILS|{'minecraft:stone'}
    for (x,z),(l,r) in pool.items():
        old=top[x,z];edge=min(x-l,r-x,z-RANGES[0][0],RANGES[-1][0]-z)
        y=72-max(0,min(4,(edge+1)//2));bed[x,z]=y
        need(abs(old-y)<=10,'Basin excavation exceeds conservative depth')
        for n in range(y+1,old+1):
            q=x,n,z;need(w.get(q) in allowed,'Tarn would delete trees or vegetation')
            remove.add(q)
        for n in range(old+1,y):new[x,n,z]='minecraft:tuff'
        new[x,y,z]='minecraft:clay' if edge<4 or (x+2*z)%9<4 else 'minecraft:tuff'
        for n in range(y+1,LEVEL+1):water[x,n,z]='water'
    # Packed moraine lip, exactly one block higher than the retained pool.
    for x,z in shore:
        y=top[x,z]
        for h in range(y+1,75):
            need((x,h,z) not in w,'Dry containment lip overlaps existing detail')
            new[x,h,z]='minecraft:basalt' if (x+2*z)%4==0 else 'minecraft:tuff'
        if y in (74,75) and w[x,y,z] in SOILS:new[x,y,z]='minecraft:tuff'
    # Visible dry overflow cut begins at the sill and grades down into the
    # observed southwest valley. It is not a fluid source and is not counted
    # as part of the retained pool. Only dry top surfaces are shaped here.
    spill={}
    for x,y,z in walk_line(SILL):
        for u in range(-1,2):
            a=x+u,z
            if a in pool or a not in top:continue
            spill[a]=max(74 if a in shore else 0,y)
    for (x,z),y in spill.items():
        old=top[x,z]
        need(abs(old-y)<=5,'Overflow channel abruptly leaves the native valley')
        for n in range(y+1,old+1):
            q=x,n,z;need(w.get(q) in allowed,'Spillway would remove habitat')
            remove.add(q)
        for n in range(old+1,y):new[x,n,z]='minecraft:tuff'
        new[x,y,z]='minecraft:clay' if y<74 else 'minecraft:basalt'
    for x,z,rx,rz,h in OUTCROPS:
        for dz in range(-rz,rz+1):
            for dx in range(-rx,rx+1):
                p=x+dx,z+dz;q=p[0],p[1]
                if q in pool or q in spill or q not in top:continue
                v=(dx/rx)**2+(dz/rz)**2
                if v>1:continue
                lo=top[q];hi=top[x,z]+round(h*(1-v*.72))
                for y in range(lo+1,hi+1):
                    a=q[0],y,q[1]
                    if a not in w:new[a]='minecraft:basalt' if y>=hi-1 else 'minecraft:tuff'
    facing=dict(top)
    for x,y,z in new:
        if (x,z) in facing:facing[x,z]=max(y,facing[x,z])
    canopy={}
    def leaf(x,y,z,m,p):
        q=x,y,z
        if ((x,z) in pool or (x,z) in shore or (x,z) in spill or (x,z) not in facing
                or q in w or q in new or y<=facing[x,z]):return
        if q not in canopy or m=='spruce_log':canopy[q]='minecraft:'+m
    for profile in TREES:
        x,z=profile[:2]
        need((x,z) not in pool.keys()|shore|spill.keys(),'Tree anchor would intrude into wet basin')
        tree(facing,profile,leaf,set())
    dry={p:m for p,m in w.items() if p not in remove}|new|canopy
    # Avoid any static-fluid edge that could flow into a non-source neighbor
    # if actual fluid ticks were ever permitted. The artifact never ticks.
    contacts=containment(dry,water)
    need(all(REGION==chunk(x//16,z//16)[0] for x,y,z in water),'Water not isolated to reviewed region')
    need(len(pool)>=360 and 850<=len(water)<=2300,'Tarn size outside review scope')
    # The dry approach never occupies an eventual water column. Use lower
    # full-voxel support, not the maximum canopy elevation.
    X,Z=WATCH;floor=ground(dry)[X,Z];look=X,floor+1,Z
    need(standable(dry,look) and WATCH not in pool,'Eye shore not on dry floor')
    walked=walking(dry,tuple(entry),look,set(pool))
    need(len(walked)>=110 and len(walked)<=250,'Unexpected dry Windfold approach length')
    return dry,water,{'name':'Windfold Stilltarn','newDryBlocks':len(dry.keys()-w.keys()),'dryCarvedVoxels':len(w.keys()-dry.keys()),
       'footprintColumns':len(pool),'retainedSourceVoxels':len(water),'sealingSolidCells':len(contacts),'waterBlockY':LEVEL,
       'maxStaticDepth':max(LEVEL-y for y in bed.values()),'dryOverflowProfile':[list(p) for p in SILL],
       'watchFeet':list(look),'dryApproachFeet':[list(p) for p in walked],
       'dryApproachSteps':len(walked)-1,'rawWetStatesNeverMounted':True,'nativePlayer':False,'activeWaterTest':False,
       'fishingEnabled':False,'runtimeVerified':False,'visualApproval':False}

def wet_chunk(dry,cx,cz,adds):
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    before=parse_chunk(dry,cx,cz,**opts);need(not before.keys()&adds,'Wet source collides with solid')
    req={k:SENTINEL for k in adds};raw=chunk_nbt(cx,cz,before|req,persistent_spruce=True,wetland_plants=True)
    need(FAKE_FIELD in raw,'Still-water codec sentinel absent')
    raw=raw.replace(FAKE_FIELD,SOURCE_FIELD)
    surfaces=[0]*256;solid_floor=[0]*256
    for x,y,z in before.keys()|adds:
        idx=x+16*z;surfaces[idx]=max(surfaces[idx],y-MIN_Y+1)
        if (x,y,z) in before and before[x,y,z] not in PASSABLE|{'minecraft:spruce_leaves'}:
            solid_floor[idx]=max(solid_floor[idx],y-MIN_Y+1)
    # The canonical Fulgar source codec explicitly corrects OCEAN_FLOOR
    # and preserves world surface; compute the originally-written floor
    # from those exact semantics rather than assuming no foliage nearby.
    c,_=read_wet(raw,cx,cz)
    old=field(12,'OCEAN_FLOOR',tag_array(padded_words(decode_words(c['Heightmaps']['OCEAN_FLOOR'],9,256),9)))
    new=field(12,'OCEAN_FLOOR',tag_array(padded_words(solid_floor,9)))
    need(raw.count(old)==1,'Unexpected still-water ocean floor')
    raw=raw.replace(old,new);c,v=read_wet(raw,cx,cz)
    need(v==before|dict.fromkeys(adds,WATER) and decode_words(c['Heightmaps']['OCEAN_FLOOR'],9,256)==solid_floor
         and decode_words(c['Heightmaps']['WORLD_SURFACE'],9,256)==surfaces,
         'Water codec disturbed native dry state or heightmaps')
    return raw

def build(parent,out,wet=None):
    need(sha(parent.read_bytes())==PARENT,'Wrong exact native terrain parent')
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as older:
        receipt=json.loads(older.read('geometry-receipt.json'))
        trail=receipt['composition']['windfoldGrove']['centerLineFeet']
        originals,worlds=load((older,),BOX);w=worlds[older]
        dry,water,proof=geometry(w,trail[195])
        delta={}
        for p in w.keys()|dry.keys():
            if w.get(p)==dry.get(p):continue
            x,y,z=p;name,i=chunk(x//16,z//16)
            delta.setdefault(name,{}).setdefault(i,{})[x%16,y,z%16]=dry.get(p)
        changed_regions={};dry_delta=0
        with ZipFile(out,'x') as new:
            for name,state in sorted(receipt['regions'].items()):
                prior=older.read(name);need(sha(prior)==state['sha256'],'Parent native digest changed')
                if name in delta:
                    rx,rz=map(int,name.removesuffix('.mca').split('.')[1:])
                    f=originals[older][name];g=dict(f);n=0
                    for i,patch in delta[name].items():
                        cx,cz=32*rx+i%32,32*rz+i//32
                        previous=parse_chunk(payload(f[i]),cx,cz,**opts);a=previous.copy()
                        for q,m in patch.items():
                            if m is None:del a[q]
                            else:a[q]=m
                        raw=chunk_nbt(cx,cz,a,persistent_spruce=True,wetland_plants=True)
                        need(parse_chunk(raw,cx,cz,**opts)==a,'Native tarn packet did not roundtrip')
                        n+=len(a)-len(previous);g[i]=encode(raw)
                    prior=rebuild_region(prior,g)
                    need(records(prior)==g,'Native tarn region record drift')
                    state['sha256']=sha(prior);state['dry_blocks']+=n;dry_delta+=n
                    changed_regions[name]=len(delta[name])
                zip_item(new,name,prior)
            need(dry_delta==len(dry)-len(w),'Native dry count drift')
            proof.update({'parent':PARENT,'changedRegions':changed_regions,'dryVoxelNet':dry_delta,
                'possibleWaterRegion':REGION,'waterSourceCoordinates':[list(p) for p in sorted(water)]})
            receipt['dry_blocks']+=dry_delta;receipt['composition']['windfoldStilltarn']=proof
            zip_item(new,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
            zip_item(new,'README.txt',b'Dry canal/tarn bed and banks only. No water, NPC, fishing or installation.\n')
    if wet:
        if wet.exists():raise FileExistsError(wet)
        with ZipFile(out) as z:base=z.read(REGION)
        f=records(base);g=dict(f);per={}
        for x,y,z in water:
            per.setdefault((x//16,z//16),set()).add((x%16,y,z%16))
        for (cx,cz),adds in per.items():
            _,i=chunk(cx,cz);g[i]=encode(wet_chunk(payload(f[i]),cx,cz,adds))
        native=rebuild_region(base,g);need(records(native)==g,'Still-water region readback drift')
        with ZipFile(wet,'x') as dst:
            zip_item(dst,REGION,native)
            zip_item(dst,'Still-Water-Proof.json',json.dumps({'dryParent':sha(out.read_bytes()),'artifactOnlyRegion':REGION,
                  'regionSha256':sha(native),'sourceCount':len(water),'changedPackets':len(per),
                  'nativeTicksQueued':False,'fluidSpillTested':False,'containsLevelData':False,
                  'notInstallable':True,'staticExampleOnly':True},sort_keys=True).encode()+b'\n')
        proof['wetArchive']=sha(wet.read_bytes())
    return {**proof,'sha256':sha(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('parent',type=Path);p.add_argument('out',type=Path);p.add_argument('--wet',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
