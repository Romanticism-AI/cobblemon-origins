"""Slagveil Ravine: optional dry backcountry between Blackglass and Ashen Crown."""
import argparse,json
from collections import Counter,deque
from gzip import decompress
from math import exp,hypot
from pathlib import Path
from zipfile import ZipFile
from rimefold_basin import MASK,digest,line,pinned,req,write_packets,zip_item
from galespine_lee_spall import records,payload,walk,first_hit
from offline_anvil import parse_chunk,SECTOR
from sparse_world import parse_masks

HOST='2c0826cc3acdbebb8b9313bec5d7fa79443935b4ee85d18fe5bbdc567747a4c2'
SOURCE='273dbf8ab5e35e676043e44a483eb0adbf2602a478c42c4fab113aa4136a9c02'
KILN='46cdda3d49b30edb81a4f675856d1247662ac186f6d275237d2a386c188cbab3'
REGION='region/r.-2.4.mca'
WEST=(-732,139,2304); EAST=(-630,143,2298)
OLD_W=(-732,150,2317);OLD_E=(-631,151,2310)
A=(-724,138,2252); B=(-623,145,2250)
LINKS=((WEST,(-732,139,2292),(-733,140,2276),A),
       (EAST,(-630,143,2287),(-622,144,2275),B))
LOW=(A,(-711,135,2239),(-697,132,2227),(-678,132,2226),(-651,135,2233),B)
RIM=(A,(-739,147,2238),(-748,153,2216),(-745,155,2194),(-720,158,2176),
     (-687,160,2163),(-663,160,2168),(-638,157,2184),(-617,154,2207),(-611,150,2234),B)
# Overlapping ribs, not a convex blob: pinch over compressed north lava lobe,
# side gully against datum, flared south apron; two irregular arms fall into
# old ridge, leaving the central lee gap unfilled.
BANDS=((2155,-694,-674),(2163,-723,-652),(2174,-733,-641),(2188,-747,-626),
       (2206,-750,-616),(2225,-750,-613),(2244,-744,-615),(2255,-741,-614),
       (2262,-740,-621),(2268,-736,-631))
WEST_ARM=((2259,-744,-713),(2272,-745,-716),(2284,-743,-720),(2295,-741,-724),
          (2301,-740,-719),(2305,-737,-722),(2307,-732,-723))
EAST_ARM=((2253,-652,-604),(2266,-646,-600),(2280,-644,-611),(2290,-639,-613),
          (2295,-642,-619),(2299,-640,-622),(2301,-635,-625))
ADJ=((1,0),(-1,0),(0,1),(0,-1))
WITNESS=(-686,132,2226)
TARGET=(-686,133,2218)
RIM_WITNESS=(-745,155,2194)
RIM_TARGET=(-743,158,2198)


def read(raw):
    packets=records(raw);cells={}
    for i,p in packets.items():
        cx,cz=-64+i%32,128+i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz).items():
            cells[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,cells

def area(sections):
    return {(x,z) for (a,l0,r0),(b,l1,r1) in zip(sections,sections[1:]) for z in range(a,b+1)
            for x in range(round(l0+(l1-l0)*(z-a)/(b-a)),round(r0+(r1-r0)*(z-a)/(b-a))+1)}

def summit(x,z):
    # Two opposing cooling fronts: fluted outer flow and a fine ash gully.
    trough_axis=-690 + 13*exp(-((z-2262)/26)**2)-11*exp(-((z-2188)/21)**2)
    west_axis=-752+22*exp(-((z-2166)/23)**2)
    east_axis=-624-21*exp(-((z-2175)/34)**2)+12*exp(-((z-2253)/32)**2)
    shade=16*exp(-((x-trough_axis)/24)**2-((z-2223)/56)**2)
    w=22*exp(-((x-west_axis)/27)**2-((z-2200)/66)**2)
    e=22*exp(-((x-east_axis)/27)**2-((z-2212)/50)**2)
    scar=4*exp(-((z-(2240+.20*(x+690)))/10)**2)*exp(-((x+672)/45)**2)
    y=144+.04*(2260-z)-shade+max(w,e)+scar
    if shade>11:mat='tuff'
    elif shade>7 and x<trough_axis:mat='terracotta'
    elif abs(z-(2210+.19*(x+670)))<3 and (w>7 or e>8):mat='obsidian'
    elif e>10 and abs(x-east_axis+10)<5:mat='blackstone'
    elif w>6 or e>7:mat='basalt'
    else:mat='terracotta'
    return y,mat

def face_supported(b,landmark):
    steps=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
    face=lambda p:(tuple(a+c for a,c in zip(p,step)) for step in steps)
    inside={q for q in landmark if any(p in b and p not in landmark for p in face(q))}
    queue=deque(inside)
    while queue:
        for q in face(queue.popleft()):
            if q in landmark and q not in inside:inside.add(q);queue.append(q)
    return len(inside)==len(landmark)


def build(host,mask,macro,dest):
    pinned(host.read_bytes(),HOST)
    m=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    main=json.loads(pinned(macro.read_bytes(),KILN))['main_route']
    req(all(list(p) in main for p in (OLD_W,OLD_E)),'old seam witness not in signed corridor')
    with ZipFile(host) as z:raw=pinned(z.read(REGION),SOURCE)
    packets,old=read(raw);oldcol={p[::2] for p in old}
    oldtop={}
    for x,y,z in old:oldtop[x,z]=max(y,oldtop.get((x,z),-64))
    paths=[line(p) for p in (*LINKS,LOW,RIM)]
    route={}
    for leg in paths:
        for x,y,z in leg:req(route.setdefault((x,z),y)==y,f'route elevation conflict {(x,z)}')
    for p in (WEST,EAST):route.pop(p[::2])
    low,high=[{p[::2] for p in leg[4:-4]} for leg in paths[2:]]
    req(not low&high,'low and upper signed routes overlap')
    core=area(BANDS)|area(WEST_ARM)|area(EAST_ARM)
    near=lambda q:min(hypot(q[0]-p[0],q[1]-p[2]) for p in (WEST,EAST))<15
    touches=lambda q:any((q[0]+a,q[1]+c) in oldcol for a,c in ADJ)
    # Shore collars are tapered into exact old ground; never occupy a prior
    # column or attach to old terrain elsewhere.
    req(not (route.keys()&oldcol),f'route overwrites prior {sorted(route.keys()&oldcol)[:6]}')
    field={q for q in core|route.keys() if q not in oldcol and (not touches(q) or near(q))}
    req(route.keys()<=field and 10000<=len(field)<=16000,f'invalid footprint {len(field)}')
    req(all((x//512,z//512)==(-2,4) and m.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in field),'territory overflow')
    blend={}
    for (x,z),h in route.items():
        for a in range(-9,10):
            for c in range(-9,10):
                q=x+a,z+c;d=hypot(a,c)
                if q in field and d<=9:blend[q]=min(blend.get(q,(99,0)),(d,h))
    def clays(x,z):
        return -694<=x<=-679 and 2214<=z<=2224
    staged={}; tops={}
    for x,z in sorted(field):
        natural,mat=summit(x,z);d,h=blend.get((x,z),(99,0));w=max(0,1-d/9)
        h=round(natural*(1-w)+h*w)-1
        if near((x,z)) and (x,z) not in route:
            nearby=sorted((hypot(i,j),oldtop[x+i,z+j]) for i in range(-4,5) for j in range(-4,5)
                          if (x+i,z+j) in oldtop and hypot(i,j)<=4)
            if nearby:
                close=nearby[:4]
                grade=sum(y/(dist+.3) for dist,y in close)/sum(1/(dist+.3) for dist,y in close)
                t=max(0,(5-close[0][0])/5)
                h=round(h*(1-t)+grade*t)
        h=route.get((x,z),h+1)-1
        if (x,z) in route:mat='polished_tuff' if (x,z) in high else 'tuff'
        elif clays(x,z):h=131;mat='tuff'
        tops[x,z]=h
        for y in range(h-6,h):
            staged[x,y,z]='basalt' if y<h-2 else 'tuff'
        staged[x,h,z]=mat
    # Slagveil Prospect: a small diagonal lee working, not a gate. Basalt
    # trough leads back into a fractured copper clamping frame. Open south
    # apron faces low trail; east side has a deliberately broken wall.
    work={}
    def set_(x,y,z,m):
        req((x,z) in field and (x,z) not in route,'prospect intersects signed path')
        work[x,y,z]=m
    for x,z in ((-692,2217),(-692,2218),(-691,2217),(-689,2215),(-688,2215),
                (-687,2215),(-686,2215),(-685,2216),(-683,2216),(-682,2216)):
        high_y=135 if x<=-686 else 134
        for y in range(132,high_y+1):set_(x,y,z,'blackstone' if y==high_y else 'basalt')
    for x,z in ((-692,2219),(-691,2219),(-692,2220),(-691,2221),(-686,2218),(-683,2218)):
        high_y=136 if x<-689 else 134
        for y in range(132,high_y+1):set_(x,y,z,'copper_block' if x==-686 and y in (133,134) else 'polished_andesite')
    for x in range(-692,-682):
        z=2217+(x+692)//3
        if x<=-686:
            for dz in (-1,0,1):set_(x,136 if x<-688 else 135,z+dz,'polished_andesite' if dz==1 else 'blackstone')
        if x>=-689:set_(x,132,z,'polished_tuff')
    for z in range(2219,2225):
        x=-686+(z-2219)//3
        set_(x,131,z,'polished_andesite')
        set_(x+1,131,z,'polished_tuff')
        if z<2222:set_(x+2,132,z,'basalt')
    req(face_supported(staged|work,work),'floating prospect geometry')
    staged.update(work)
    # Distinct cooled spur material on the upper approach (no resource node).
    x,y,z=RIM_TARGET
    req((x,z) not in route and (x,z) in staged_cols(staged),'rim face conflicts with route')
    cap=tops[x,z]
    req(y>=cap and y-cap<=7,f'bad signed upper outcrop floor {cap}')
    for h in range(cap,y+1):staged[x,h,z]='obsidian' if h==y else 'basalt'
    b=old|staged
    req(not (staged.keys()&old.keys()) and not (staged_cols(staged)&oldcol),'not strictly additive')
    for path in paths:
        for seq in (path,path[::-1]):
            req(all((x,y-1,z) in b and all((x,y+i,z) not in b for i in range(3)) for x,y,z in seq),'signed floor/headroom failure')
            req(all(abs(x-a)+abs(z-c)==1 and abs(y-h)<=1 and (x,min(y,h)+2,z) not in b and
                    (a,min(y,h)+2,c) not in b for (x,y,z),(a,h,c) in zip(seq,seq[1:])),'signed step failure')
    dist=[len(walk(old,a,c))-1 for a,c in ((WEST,OLD_W),(EAST,OLD_E),(OLD_W,OLD_E))]
    req(dist==[17,13,160],'old paths not exact')
    req(len(walk(b,OLD_W,OLD_E))-1==dist[2],'new terrain bypasses old signed progression')
    surface={}
    for x,y,z in staged:surface[x,z]=max(y,surface.get((x,z),-64))
    reached={A[::2]};q=deque(reached)
    while q:
        x,z=q.popleft()
        for i,j in ADJ:
            p=(x+i,z+j)
            if p not in surface or p in reached or abs(surface[p]-surface[x,z])>1:continue
            reached.add(p);q.append(p)
    req(len(reached)>=.97*len(field) and low|high<=reached,'too little connected new surface')
    req(all(len(walk(b,a,c))==len(walk(b,c,a)) for a,c in ((WEST,EAST),(A,B))),'rendezvous not reciprocal')
    eyes={}
    for k,seat,target,trail in (('low prospect',WITNESS,TARGET,paths[2]),('upper ridge',RIM_WITNESS,RIM_TARGET,paths[3])):
        req(seat in trail,f'{k} camera stance {seat} is not signed')
        eye=tuple(v+h for v,h in zip(seat,(.5,1.62,.5)))
        hit=first_hit(b,eye,tuple(q+.5 for q in target))
        req(hit==target,f'{k} first hit {hit}, wanted {target}')
        eyes[k]={'feet':seat,'eye':eye,'target':target,'material':b[target],'firstHit':hit}
    out,changed=write_packets(raw,packets,staged)
    native,decoded=read(out)
    stays=sum(native[k]==v for k,v in packets.items())
    req(decoded==b and out[SECTOR:2*SECTOR]==raw[SECTOR:2*SECTOR] and len(native)-stays==changed,'Anvil exact byte/voxel parity failed')
    contacts={q for q in field if touches(q)}
    proof={'schema':'origins/private-slagveil-ravine/1','name':'Slagveil Ravine','landmark':'Slagveil Prospect',
           'region':REGION,'source':HOST,'sourceRegion':SOURCE,'candidateRegion':digest(out),'signedMacroProof':KILN,
           'priorColumnsChanged':0,'authoredColumns':len(field),'contiguousDrySurfaceColumns':len(reached),'nativeAddedBlocks':len(staged),
           'unchangedPackets':stays,'oldContacts':[WEST,EAST],'oldMacroStances':[OLD_W,OLD_E],
           'oldRoadGeometrySteps':dist,'trailEdges':[len(p)-1 for p in paths],'trails':paths,
           'sightlines':eyes,'masonryVoxels':len(work),'oldAdjacencyColumns':sorted(contacts),
           'runtimeEdited':False,'fluidBlocks':0,'nativeGameplayVerified':False,
           'addedMaterials':dict(Counter(staged.values()))}
    dest.mkdir()
    with ZipFile(dest/'Slagveil-Ravine-Private.zip','x') as z:
        zip_item(z,REGION,out)
        zip_item(z,'Slagveil-Ravine-Proof.json',json.dumps(proof,indent=2).encode()+b'\n')
    with ZipFile(dest/'Slagveil-Ravine-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,out)
        receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(native),'dry_blocks':len(decoded),
                 'regions':{REGION:{'chunks':len(native),'dry_blocks':len(decoded),'sha256':digest(out)}}}
        zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode())
        zip_item(z,'README.txt',b'Optional terrain-only late Moltres ravine; not a save or runtime installer.')
    print(json.dumps({k:v for k,v in proof.items() if k!='trails'},indent=2))

def staged_cols(v):return {p[::2] for p in v}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('host','mask','macro','dest'):p.add_argument(k,type=Path)
    a=p.parse_args();build(a.host,a.mask,a.macro,a.dest)
