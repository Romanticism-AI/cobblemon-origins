"""Hand-authored Windfold Grove on the exact Zapdos ecological substrate. OFF."""
from argparse import ArgumentParser
from collections import Counter,deque
from heapq import heappop,heappush
from hashlib import sha256
from math import hypot
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'platform')]
from zapdos_ecological_surface import (OLD,SOURCE,input_regions,need,rebuild_region,encode)
from offline_anvil import chunk_nbt,parse_chunk
from galespine_lee_spall import records,payload
from rimefold_basin import zip_item

ECO='b798b3f9646525b9fdcb5d6c89b68c482f742c0d4fb5a80b1b22faf9d6067997'
BOX=(2408,-1016,2648,-882)
CONTROL=((2630,-932),(2596,-949),(2567,-942),(2539,-958),(2512,-952),(2485,-951),(2460,-926),(2425,-912))
GLADE=(2539,-958)
CARDINAL=((1,0),(0,1),(-1,0),(0,-1))
PLANTS={'minecraft:fern','minecraft:short_grass'}
# Each tree is individually placed. Fields: x,z, height, max crown reach,
# signed x/z crown lean, low-branch height, silhouette architecture.
GROVES=(
 ('runnel screen',((2624,-951,8,3,-1,1,3,'flag'),(2617,-955,11,4,-2,0,4,'tall'),
    (2608,-962,9,4,-2,1,3,'flag'),(2619,-966,7,3,-2,1,3,'fork'),
    (2600,-956,9,3,-1,1,3,'tall'),(2636,-943,7,3,-1,0,2,'flag'),
    (2621,-916,8,4,-1,-1,3,'fork'),(2608,-918,11,4,-2,0,4,'tall'),
    (2598,-927,7,3,-2,0,3,'flag'),(2597,-912,8,4,-2,-1,3,'fork'))),
 ('eastern shelter',((2577,-961,9,4,-1,1,3,'tall'),(2574,-973,13,5,-2,1,5,'tall'),
    (2566,-970,10,4,-1,0,4,'fork'),(2586,-975,12,5,-2,1,4,'tall'),
    (2588,-954,7,4,-2,0,2,'flag'),(2580,-923,10,4,-1,0,4,'fork'),
    (2567,-924,8,4,-2,1,3,'flag'),(2557,-913,11,5,-2,0,4,'tall'),
    (2553,-929,9,4,-1,1,3,'fork'),(2577,-909,8,3,-2,-1,3,'flag'))),
 ('glade north curtain',((2548,-976,13,5,-2,0,4,'tall'),(2540,-981,10,4,-1,1,4,'fork'),
    (2530,-982,12,5,-2,1,4,'tall'),(2521,-976,8,4,-2,0,3,'flag'),
    (2511,-972,10,4,-2,1,3,'fork'),(2554,-986,8,3,-1,1,3,'flag'),
    (2536,-995,11,5,-2,0,4,'tall'),(2518,-989,9,4,-1,1,3,'fork'))),
 ('glade south shoulder',((2552,-938,10,4,-2,1,4,'flag'),(2542,-934,13,5,-2,0,4,'tall'),
    (2533,-935,9,4,-1,1,3,'fork'),(2519,-932,12,5,-2,0,4,'tall'),
    (2506,-930,8,4,-2,-1,3,'flag'),(2500,-943,9,4,-2,0,3,'fork'),
    (2546,-919,8,4,-1,0,3,'flag'),(2526,-917,10,4,-2,1,4,'tall'))),
 ('high alpine toe',((2487,-961,7,3,-2,0,2,'flag'),(2479,-970,10,4,-2,1,4,'tall'),
    (2467,-967,8,4,-2,1,3,'fork'),(2454,-961,8,3,-1,1,3,'flag'),
    (2446,-939,6,3,-2,0,2,'flag'),(2436,-933,8,4,-2,-1,3,'fork'),
    (2474,-920,7,3,-2,1,3,'flag'),(2461,-907,9,4,-2,0,3,'tall'),
    (2447,-901,7,3,-2,0,3,'fork'),(2430,-900,6,3,-1,1,2,'flag'))),
)
# Rock centers, horizontal radii, climb and strike; not tied to grid/noise.
ROCKS=((2600,-938,6,4,3,-1),(2579,-950,7,3,4,1),(2555,-967,5,3,3,-1),
       (2522,-961,5,3,3,1),(2515,-940,9,4,4,1),(2494,-957,6,4,4,-1),
       (2470,-936,10,5,5,-1),(2461,-943,8,4,4,-1),(2447,-919,7,5,4,1),
       (2437,-925,8,5,4,1),(2423,-923,5,4,3,1))
UNDER=((2615,-957,6,4),(2609,-919,7,5),(2585,-969,7,4),(2571,-921,8,6),(2550,-973,8,5),
       (2537,-979,8,4),(2520,-972,9,4),(2548,-936,8,6),(2531,-930,9,5),(2519,-937,7,6),
       (2502,-941,9,5),(2481,-970,9,4),(2464,-963,7,4),(2454,-922,6,4),(2440,-929,7,4))

def digest(raw):return sha256(raw).hexdigest()
def chunk(cx,cz):return f'region/r.{cx//32}.{cz//32}.mca',cx%32+32*(cz%32)
def in_box(x,z):return BOX[0]<=x<=BOX[2] and BOX[1]<=z<=BOX[3]

def surface(cells):
    top={}
    for (x,y,z),m in cells.items():
        if m not in PLANTS:top[x,z]=max(y,top.get((x,z),-65))
    return top

def crop(regions):
    selected={}
    for name,(rx,rz,old,source,current,fresh) in regions.items():
        for i in sorted(fresh):
            cx,cz=32*rx+i%32,32*rz+i//32
            if cx*16>BOX[2] or cx*16+15<BOX[0] or cz*16>BOX[3] or cz*16+15<BOX[1]:continue
            candidate=parse_chunk(payload(current[i]),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            need(chunk_nbt(cx,cz,candidate,persistent_spruce=True,wetland_plants=True)==payload(current[i]),'Source chunk metadata not reproduced')
            selected[cx,cz]=candidate
    need(len(selected)>100,'Grove does not occupy the pinned native shelf')
    world={}
    for (cx,cz),c in selected.items():
        for (x,y,z),m in c.items():world[16*cx+x,y,16*cz+z]=m
    return world,selected

def segment(h,a,b):
    x0,z0=a;x1,z1=b;dx=x1-x0;dz=z1-z0
    norm=max(1,hypot(dx,dz));Q=[(0,0,a)];dist={a:0};parent={a:None}
    while Q:
        _,g,p=heappop(Q)
        if g!=dist[p]:continue
        if p==b:break
        for ax,az in CARDINAL:
            x,z=p[0]+ax,p[1]+az;t=x,z
            if t not in h or abs(h[t]-h[p])>1:continue
            if not min(x0,x1)-8<=x<=max(x0,x1)+8 or not min(z0,z1)-8<=z<=max(z0,z1)+8:continue
            lateral=abs((x-x0)*dz-(z-z0)*dx)/norm
            score=g+10+int(2*lateral)
            if score>=dist.get(t,10**9):continue
            parent[t]=p;dist[t]=score;heappush(Q,(score+10*(abs(x-x1)+abs(z-z1)),score,t))
    need(b in parent,'No native dry grade through hand-authored route control')
    route=[b]
    while route[-1]!=a:route.append(parent[route[-1]])
    return route[::-1]

def tree(h,profile,block,closed):
    x,z,height,wide,leanx,leanz,low,form=profile
    y=h[x,z]
    # Trunk keeps four-connected cross sections as it bends, then vanishes
    # into individualized layers rather than a single cone primitive.
    centers=[];px,pz=x,z
    for i in range(height):
        a=x+round(leanx*(i/(height-1))**1.45);b=z+round(leanz*(i/(height-1))**1.45)
        if i and (a,b)!=(px,pz):block(px,y+i+1,pz,'spruce_log',3)
        if a!=px and b!=pz:block(a,y+i+1,pz,'spruce_log',3)
        block(a,y+i+1,b,'spruce_log',3);centers.append((a,b));px,pz=a,b
    for i in range(low-1,height+1):
        a,b=centers[min(i,height-1)]
        lift=i-(low-1);span=height+1-(low-1)
        if form=='tall':
            radius=max(0,round(wide*(1-lift/span)**.74) - (lift%3==1))
        elif form=='fork':
            radius=max(0,round(wide*.81*(1-lift/span)**.65) - (lift%4==2))
        else:
            radius=max(0,round(wide*(1-lift/span)**.93) - (lift%2))
        for za in range(-radius-1,radius+2):
            for xa in range(-radius-2,radius+2):
                f=hypot(xa/(1.25 if form=='flag' and xa<0 else 1.0),za/(.84 if form=='flag' else 1.0))
                if f>radius+.09 or (f>radius-.75 and ((xa*39+za*17+i*23+x+z)%9 in (2,7))):continue
                block(a+xa,y+i+1,b+za,'spruce_leaves',2)
        if form=='fork' and i in (height-4,height-3,height-2):
            # Asymmetric second leader tucked into the main crown.
            fz=b+(1 if leanz>=0 else -1);fx=a-2
            block(fx,y+i+1,fz,'spruce_log',3)
            block(fx+1,y+i+1,fz,'spruce_log',3)
            block(fx+2,y+i+1,fz,'spruce_log',3)
            for za in (-1,0,1):
                for xa in (-1,0,1):block(fx+xa,y+i+2,fz+za,'spruce_leaves',2)
    for dx,dz in ((0,1),(-1,0)):
        p=x+dx,z+dz
        if h.get(p,-999) in (y-1,y) and p not in closed:
            block(p[0],h[p]+1,p[1],'spruce_log',3)
    return {'feet':[x,y+1,z],'height':height,'crown':wide,'lean':[leanx,leanz],'architecture':form}

def design(world,editable=None):
    h=surface(world);route=[]
    for a,b in zip(CONTROL,CONTROL[1:]):
        s=segment(h,a,b);route.extend(s if not route else s[1:])
    need(len(route)>=210 and len(route)<=325 and len(set(route))==len(route),'Route distance or loop differs from reviewed design')
    closed={(x+dx,z+dz) for x,z in route for dx in range(-2,3) for dz in range(-2,3) if abs(dx)+abs(dz)<=2}
    routes=set(route);leaf_guard={(x,z) for x,z in h if x in range(2525,2553) and z in range(-968,-947)
                  and ((x-GLADE[0])/14)**2+((z-GLADE[1])/10)**2<1.0}
    planned={};priority={};top_changes={}
    def block(x,y,z,k,p):
        a=x,z
        if not in_box(x,z) or a not in h or y<=h[a] or (editable is not None and a not in editable):return
        if a in closed and y<=h[a]+3:return
        if a in leaf_guard and k in {'spruce_log','spruce_leaves'}:return
        j=x,y,z
        if p>=priority.get(j,-1):
            planned[j]='minecraft:'+k;priority[j]=p
    def cap(x,z,k):
        if (x,z) not in h or (editable is not None and (x,z) not in editable):return
        j=x,h[x,z],z;mat='minecraft:'+k
        if world[j]!=mat:top_changes[j]=mat
    for i,(x,z) in enumerate(route):
        cap(x,z,'stone' if i%23 in (9,10) else 'tuff')
        if i%13 in (3,4,5,8):
            s=1 if i%17<8 else -1
            a=(x+s,z) if i%9<5 else (x,z+s)
            if a in closed and abs(h.get(a,-999)-h[x,z])<=1:cap(*a,'andesite')
    rock_shapes=[]
    for x,z,rx,rz,tall,skew in ROCKS:
        y=h[x,z]
        for dz in range(-rz-1,rz+2):
            for dx in range(-rx-1,rx+2):
                a,b=x+dx,z+dz
                if (a,b) not in h or (a,b) in closed:continue
                reach=((dx-skew*dz*.35)/rx)**2+(dz/rz)**2
                if reach>1:continue
                ridge=y+round(tall*(1-reach)**.7)
                for gy in range(h[a,b]+1,ridge+1):
                    # A fractured dark seam over a lighter porous apron.
                    mat='andesite' if gy==ridge and (dx+dz+skew)%5!=1 else ('tuff' if gy<=y+1 else 'basalt')
                    block(a,gy,b,mat,4)
                if reach>.64 and ridge>=h[a,b] and (dx-dz)%5!=0:cap(a,b,'tuff')
        rock_shapes.append([x,y+1,z])
    built=[];excluded=[]
    for name,profiles in GROVES:
        for p in profiles:
            x,z=p[:2]
            if (x,z) in closed or (x,z) in leaf_guard or priorities_rock(planned,x,z,h[x,z]):
                excluded.append([x,z]);continue
            before=len(planned)
            record=tree(h,p,block,closed)
            need(len(planned)>before,'Tree yields no native blocks')
            built.append({'grove':name,**record})
    for x,z,rx,rz in UNDER:
        for dz in range(-rz,rz+1):
            for dx in range(-rx,rx+1):
                a,b=x+dx,z+dz;p=a,b
                if p in closed or p not in h or (dx/rx)**2+(dz/rz)**2>.99:continue
                if (dx*7+dz*17+x+z)%11 not in (1,2,5,8):continue
                if (a,h[p]+1,b) in planned:continue
                cap(a,b,'moss_block')
                block(a,h[p]+1,b,'fern' if (dx+2*dz)%4 else 'short_grass',1)
    need(len(built)>=38 and len(rock_shapes)==11 and sum(m in PLANTS for m in planned.values())>=350,'Grove density fell outside approved review')
    need(not set(planned)&world.keys() and all(p in world for p in top_changes),'Changed older dry occupation unexpectedly')
    # A supported woodland cannot contain a detached cap voxel, even if a
    # clip at the trail or glade edge cut through an asymmetric twig.
    roots=[(x,y,z) for x,y,z in planned if (x,y-1,z) in world]
    connected=set(roots);queue=deque(roots)
    while queue:
        x,y,z=queue.popleft()
        for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            q=x+dx,y+dy,z+dz
            if q in planned and q not in connected:
                connected.add(q);queue.append(q)
    pruned=planned.keys()-connected
    need(all(planned[p]=='minecraft:spruce_leaves' for p in pruned),'Detached wood, plant, or rock')
    for p in pruned:del planned[p]
    need(all(top_changes.get((x,y-1,z),world.get((x,y-1,z)))=='minecraft:moss_block'
             for (x,y,z),m in planned.items() if m in PLANTS),'Thin undergrowth has no native moss support')
    merged=world|top_changes|planned
    for x,z in route:
        y=h[x,z]
        need(all((x,y+i,z) not in merged for i in (1,2,3)), 'Tree or stone blocks the route')
    need(all(abs(h[a]-h[b])<=1 for a,b in zip(route,route[1:])),'Unexpected two-block jump')
    return planned,top_changes,{'centerLineFeet':[[x,h[x,z]+1,z] for x,z in route],
        'routeSteps':len(route)-1,'routeTotalClimb':h[route[-1]]-h[route[0]],'treeForms':built,
        'excludedTreeAnchors':excluded,'rockAnchors':rock_shapes,
        'gladeFeet':[GLADE[0],h[GLADE]+1,GLADE[1]],
        'detachedLeavesPruned':len(pruned),'openGladeColumns':len(leaf_guard),'clearTreadColumns':len(closed)}

def priorities_rock(planned,x,z,y):
    return (x,y+1,z) in planned

def write(inherited,source,parent,out):
    for p,h in ((inherited,OLD),(source,SOURCE),(parent,ECO)):
        need(digest(p.read_bytes())==h,'Wrong exact Windfold input')
    with ZipFile(inherited) as old,ZipFile(source) as stock,ZipFile(parent) as eco:
        regions=input_regions(old,eco,stock)
        world,selected=crop(regions)
        editable=surface(world)
        additions,replaced,proof=design(world,editable)
        mods={}
        for (x,y,z),m in (replaced|additions).items():
            q=x//16,z//16
            need(q in selected,'Attempt to edit outside substrate packet set')
            mods.setdefault(q,{})[x%16,y,z%16]=m
        region_edits={};native_counts=Counter()
        for (cx,cz),change in mods.items():
            base=selected[cx,cz];raw=chunk_nbt(cx,cz,base|change,persistent_spruce=True,wetland_plants=True)
            end=parse_chunk(raw,cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            need(end==base|change and all(end[k]==v for k,v in base.items() if k not in change),'Native rewrite drift')
            name,i=chunk(cx,cz)
            need(i in regions[name][5],'Affected chunk not part of new surface')
            # Only two chunks at Galespine were modified during initial connection.
            need((name,i)!=('region/r.4.-2.mca',840),'Must not touch the protected Galespine connector')
            region_edits.setdefault(name,{})[i]=encode(raw)
            native_counts[name]+=len(end)-len(base)
        manifest=json.loads(eco.read('geometry-receipt.json'))
        with ZipFile(out,'x') as target:
            for name,m in sorted(manifest['regions'].items()):
                old_region=eco.read(name);need(digest(old_region)==m['sha256'],'Parent region hash mismatch')
                if name in region_edits:
                    prior=records(old_region);patch=region_edits[name]
                    final=prior|patch
                    data=rebuild_region(old_region,final)
                    need(records(data)==final,'Region packet metadata drift')
                    m['sha256']=digest(data);m['dry_blocks']+=native_counts[name]
                else:data=old_region
                zip_item(target,name,data)
            proof.update({'parent':ECO,'newVoxels':len(additions),'natureCounts':dict(Counter(additions.values())),
                'newSurfaceMaterials':len(replaced),'affectedRegions':sorted(region_edits),
                'modifiedChunks':len(mods),'installed':False,'nativePlayer':False,'visualApproval':False})
            need(sum(native_counts.values())==len(additions),'Native total additions mismatch')
            manifest['dry_blocks']+=len(additions)
            manifest['composition']={'windfoldGrove':proof,'notAPlayableSave':True}
            zip_item(target,'geometry-receipt.json',json.dumps(manifest,sort_keys=True).encode()+b'\n')
            zip_item(target,'README.txt',b'OFF native ecological landscape study. No gameplay runtime or visual approval.\n')
    return {**proof,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('inherited','source','parent','out'):p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(write(**vars(p.parse_args())),indent=2))
