"""Two-region dry Fulgar floodplain candidate; retained water exists only as a plan."""
import argparse
from collections import Counter, defaultdict, deque
from gzip import decompress
from hashlib import sha256
import json
from math import cos, exp, floor, hypot, sin
from pathlib import Path
import sys
from zipfile import ZipFile
from zlib import compress

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/n) for n in ('platform','qa')]
from fulgar_backwater import ADJ, EAST, reach
from galespine_lee_spall import records, payload, chunk_key
from offline_anvil import chunk_nbt, parse_chunk
from rimefold_basin import MASK,pinned,req,zip_item
from sparse_world import parse_masks

BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
DRAFT='4bceb1b008678924bf6406adad0dd924eb7a54588995c6c9908695c717273b82'
WETLAND='region/r.3.1.mca'
EAST_ROAD='region/r.4.1.mca'
NAMES=(WETLAND,EAST_ROAD)
BANDS=((767,1930,2152),(778,1918,2215),(797,1948,2258),(819,1957,2298),
       (841,1970,2299),(865,1966,2305),(880,1945,2301),(900,1954,2282),
       (921,1968,2266),(940,1997,2234),(951,2044,2198),(955,2086,2166))
GROVES=((1997,802,16,12),(2215,805,22,14),(2227,878,18,10),
        (2119,928,19,14),(2070,781,17,9),(2090,891,14,12),(2264,848,14,9))
PLANTS={'short_grass','fern'}
EXTRA={'moss_block'}
SECTOR=4096
HOST=(1959,78,854)
WATCH=(1880,70,828)
FOOT=(1958,79,854)


def sha(raw):return sha256(raw).hexdigest()


def parse_region(raw,rx):
    vox={}
    for k,p in records(raw).items():
        cx,cz=rx*32+k%32,32+k//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,extra_dry=EXTRA,persistent_spruce=True,wetland_plants=True).items():
            vox[16*cx+x,y,16*cz+z]=m.removeprefix('minecraft:')
    return vox


def write_region(raw,added):
    packets=records(raw)
    bychunk=defaultdict(dict)
    for (x,y,z),m in added.items():
        bychunk[x//16,z//16][x%16,y,z%16]='minecraft:'+m
    for (cx,cz),new in sorted(bychunk.items()):
        k=chunk_key(cx,cz)
        old=parse_chunk(payload(packets[k]),cx,cz,extra_dry=EXTRA,persistent_spruce=True,wetland_plants=True) if k in packets else {}
        if k in packets:
            previous=payload(packets[k])
            req(previous in (chunk_nbt(cx,cz,old),chunk_nbt(cx,cz,old,persistent_spruce=True)),
                'Must not touch unsupported existing metadata')
        req(not old.keys()&new.keys(),'old voxel overwrite')
        raw_chunk=compress(chunk_nbt(cx,cz,old|new,persistent_spruce=True,wetland_plants=True),9)
        packet=(len(raw_chunk)+1).to_bytes(4,'big')+b'\2'+raw_chunk
        packets[k]=packet+bytes(-len(packet)%SECTOR)
    header=bytearray(SECTOR);sector=2;contents=[]
    for k,p in sorted(packets.items()):
        n=len(p)//SECTOR
        req(n<256,'chunk size')
        header[k*4:k*4+4]=sector.to_bytes(3,'big')+bytes([n])
        contents.append(p);sector+=n
    return bytes(header)+raw[SECTOR:2*SECTOR]+b''.join(contents)


def bend(x):
    return 843+13*sin((x-2006)/34)+7*sin((x-1980)/85)


def field(top,mask):
    target=set()
    for (z0,l0,r0),(z1,l1,r1) in zip(BANDS,BANDS[1:]):
        for z in range(z0,z1+1):
            a=(z-z0)/(z1-z0)
            for x in range(round(l0+(l1-l0)*a),round(r0+(r1-r0)*a)+1):
                if (x,z) in top:continue
                req(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)),'outside Zapdos territory')
                target.add((x,z))
    return target


def neighbors(p):
    x,z=p
    return tuple((x+dx,z+dz) for dx,dz in ADJ)


def from_edges(target,top):
    entry={}
    for p in sorted(target):
        old=[top[n] for n in neighbors(p) if n in top]
        if old:entry[p]=round(sum(old)/len(old)),0
    q=deque(entry)
    while q:
        at=q.popleft()
        base,depth=entry[at]
        for n in neighbors(at):
            if n in target and n not in entry:
                entry[n]=base,depth+1;q.append(n)
    req(len(entry)==len(target),'disconnected new landscape')
    return entry


def silhouette(x,z,base,dist):
    # Long downstream sickle; gentle shelves and old-route shoulders.
    u=z-bend(x)
    width=8+3*sin(x/39)
    strength=max(0,1-abs(x-2130)/162)
    incision=max(0,1-abs(u)/width)*strength
    bench=exp(-((u+14)/7)**2)+.6*exp(-((u-19)/11)**2)
    hummock=2.5*cos((x+z*.4)/37)+1.7*sin(z/22-x/31)
    old_blend=min(1,dist/25)
    datum=75+hummock+2.7*bench-8.8*incision
    # Three unconnected retainers behind intact earthen necks, not a live river.
    for px,pz,rx,rz,depth in ((2073,849,16,10,8),(2133,837,16,11,8),(2223,845,19,13,8)):
        k=exp(-((x-px)/rx)**2-((z-pz)/rz)**2)
        datum-=depth*k
    return round(base*(1-old_blend)+datum*old_blend),incision,bench


def wet_plan(floor_map,top):
    whole=top|floor_map
    wet={};receipts=[]
    for cx,cz in ((2084,859),(2129,843),(2214,842)):
        if (cx,cz) not in floor_map:continue
        chosen=set()
        for level in range(floor_map[cx,cz]+1,min(74,floor_map[cx,cz]+6)):
            seen={(cx,cz)};q=deque(seen);open_edge=False
            while q:
                for n in neighbors(q.popleft()):
                    if n in seen:continue
                    if n not in whole or n not in floor_map and whole[n]<level:
                        open_edge=True;continue
                    if whole[n]<level:seen.add(n);q.append(n)
            if open_edge or len(seen)>700 or seen & wet.keys():break
            if len(seen)>=18:chosen=seen;want=level
        if not chosen:continue
        req(not chosen & wet.keys(),'retainers overlap')
        for p in chosen:wet[p]=want
        rim={n for p in chosen for n in neighbors(p) if n not in chosen}
        req(all(whole.get(n,-64)>=want for n in rim),'uncontained retained source blueprint')
        receipts.append(dict(center=(cx,cz),level=want,columns=len(chosen),intact_rim=len(rim)))
    req(len(receipts)>=2,'Retained water would not remain physically contained')
    return wet,receipts


def crossing(old, new, wet, generated_heights):
    bounds=(1820,2350,751,965)
    original=reach(old,EAST,bounds)
    collision={p:m for p,m in new.items() if m not in PLANTS}
    virtual=dict(collision)
    for (x,z),level in wet.items():
        for y in range(generated_heights[x,z]+1,level+1):
            virtual[x,y,z]='water'
    before_fill=reach(old|collision,EAST,bounds)
    after_fill=reach(old|virtual,EAST,bounds)
    east=[(p,steps) for p,steps in original.items() if p[0]>=2180 and p[2]<=905 and p in after_fill]
    req(east,'no verified route to the already-existing eastern hillside')
    # Maximal witnessed walking saving, not a new proven gameplay shortcut.
    destination,previous=max(east,key=lambda row:(row[1]-after_fill[row[0]],row[0]))
    accessible=sum((x,h+1,z) in before_fill for (x,z),h in generated_heights.items())
    persistent=sum((x,h+1,z) in after_fill for (x,z),h in generated_heights.items() if (x,z) not in wet)
    req(accessible>=len(generated_heights)*.90 and persistent>=len(generated_heights)*.88,
        'terrain is not a walkable landscape sector')
    return {'from_old_fulgar_east':EAST,'to_old_east_slope':destination,
            'old_walk_edges':previous,'dry_candidate_edges':before_fill[destination],
            'inert_water_blueprint_walk_edges':after_fill[destination],
            'dry_ground_reachable':accessible,'ground_reachable_with_blueprint_not_activated':persistent,
            'no_class_dungeon_gate_test':True}


def landscape(base,draft,mask_path):
    pinned(base.read_bytes(),BASE);pinned(draft.read_bytes(),DRAFT)
    with ZipFile(base) as a,ZipFile(draft) as b:
        supplied={WETLAND:b.read(WETLAND),EAST_ROAD:a.read(EAST_ROAD)}
    old={name:parse_region(supplied[name],3+i) for i,name in enumerate(NAMES)}
    solids=old[WETLAND]|old[EAST_ROAD]
    top={}
    for x,y,z in solids:top[x,z]=max(y,top.get((x,z),-64))
    mask=parse_masks(json.loads(decompress(pinned(mask_path.read_bytes(),MASK))))['zapdos']
    area=field(top,mask);entry=from_edges(area,top);floor_map={};attributes={}
    for (x,z),(height,dist) in entry.items():
        h,incision,bench=silhouette(x,z,height,dist)
        floor_map[x,z]=h
        attributes[x,z]=incision,bench
    wet,retainers=wet_plan(floor_map,top)
    blocks={};flora={};mats=Counter()
    for (x,z),h in floor_map.items():
        incision,bench=attributes[x,z]
        damp=(x,z) in wet or any(p in wet for p in neighbors((x,z)))
        if damp and sin(x/8+z/12)<.35:
            surface='clay'
        elif incision>.45 and sin(z/11-x/17)>.38:
            surface='clay'
        elif h>=80 and sin(x/13+z/10)>.28:
            surface='andesite'
        elif damp or bench>.5 or sin(x/27)*cos(z/18)>.02:
            surface='moss_block'
        else:
            surface='tuff'
        mats[surface]+=1
        for y in range(h-6,h+1):
            blocks[x,y,z]=surface if y==h else 'tuff' if (y+floor(sin(x/10+z/20)*2))%4<=1 else 'andesite'
        if (surface=='moss_block' and (x,z) not in wet and entry[x,z][1]>=6
                and ((damp and sin(x*.78+z*.33)>.37) or
                     (bench>.68 and sin(x*.42-z*.76)>.67 and cos(z*.56+x*.35)>.26))):
            flora[x,h+1,z]='fern' if damp else 'short_grass'
    # Deterministic irregular copses, biologically zoned on the dry shoulders.
    # No trees on old terrain, near known working/encounter stances or in water.
    trees=[]
    for i,(a,b,rx,rz) in enumerate(GROVES):
        for z0 in range(b-rz,b+rz+1,6):
            for x0 in range(a-rx,a+rx+1,7):
                # Small deterministic offsets break plantation rows while
                # retaining a common dry grove footprint and minimum spacing.
                x=x0+round(2*sin(x0*.87+z0*.46+i))
                z=z0+round(2*cos(z0*.75-x0*.39+i))
                if ((x-a)/rx)**2+((z-b)/rz)**2>.87 or (x,z) not in area:continue
                support=floor_map[x,z]
                fringe={(x+dx,z+dz) for dx in range(-2,3) for dz in range(-2,3)}
                if (support<74 or entry[x,z][1]<8 or any(p not in area or p in wet or any(n in wet for n in neighbors(p)) for p in fringe)
                        or any(hypot(x-u,z-v)<5.6 for u,_,v in trees)):
                    continue
                length=5+(x+z+i)%3
                for y in range(support+1,support+length+1):
                    flora[x,y,z]='spruce_log'
                for k,width in enumerate((1,1,2,1,2)):
                    cy=support+length-k
                    for dx in range(-width,width+1):
                        for dz in range(-width,width+1):
                            if abs(dx)+abs(dz)>width+1 or (width==2 and (x+3*z+dx+2*dz+k)%8==0):continue
                            point=x+dx,cy,z+dz
                            if point not in blocks and cy>floor_map.get(point[::2],cy):
                                flora.setdefault(point,'spruce_leaves')
                flora[x,support+length+1,z]='spruce_leaves'
                trees.append((x,support+1,z))
    req(len(area)>=35_000 and len(trees)>=30 and len(flora)>=600,'landscape ecology below planned breadth')
    for x,y,z in flora:
        req((x,z) not in top and (x,z) not in wet,'ecology overlaps existing or reserved water')
    submerged=[(x,y,z) for (x,z),level in sorted(wet.items()) for y in range(floor_map[x,z]+1,level+1)]
    placed=blocks|flora
    output={}
    for i,name in enumerate(NAMES):
        added={p:m for p,m in placed.items() if p[0]//512==3+i}
        raw=write_region(supplied[name],added)
        req(parse_region(raw,3+i)==old[name]|added,'exact Anvil voxel readback failed')
        output[name]=raw
    req(not solids.keys()&placed.keys() and len(area)==sum(len({p[::2] for p in blocks if p[0]//512==i}) for i in (3,4)),
        'old voxel/column or regional exterior changed')
    ecology=Counter(flora.values())
    access=crossing(solids,placed,wet,floor_map)
    proof=dict(schema='origins/fulgar-floodplain-reach/1',canonical_base=BASE,fulgar_dry=DRAFT,
               regions={name:dict(original=sha(supplied[name]),candidate=sha(output[name]),chunks=len(records(output[name])),
                              dry_blocks=len(parse_region(output[name],3+i))) for i,name in enumerate(NAMES)},
               new_dry_columns=len(area),ground_voxels=len(blocks),sedges=ecology['short_grass'],
               ferns=ecology['fern'],trees=len(trees),persistent_needles=ecology['spruce_leaves'],
               surface_palette=dict(mats),retainers=retainers,walk_access=access,inert_water_source_coordinates=submerged,
               old_occupied_columns_edited=0,existing_hunt_resource_sites_edited=False,water_activated=False,
               spawned=False,stock_added=False,installation_authorized=False)
    return output,proof,floor_map


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('base','fulgar-dry','mask','out'):
        p.add_argument('--'+name,required=True,type=Path)
    a=p.parse_args()
    regions,proof,_=landscape(a.base,a.fulgar_dry,a.mask)
    with ZipFile(a.out,'x') as z:
        for name,raw in regions.items():zip_item(z,name,raw)
        zip_item(z,'Fulgar-Floodplain-Reach-Proof.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps({k:v for k,v in proof.items() if k!='inert_water_source_coordinates'},indent=2))
