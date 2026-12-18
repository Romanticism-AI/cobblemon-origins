"""Private Moltres expansion from two existing Emberwell shoulders."""
import argparse
from collections import Counter,deque
from gzip import decompress
import json
from math import exp,hypot
from pathlib import Path
from zipfile import ZipFile

from rimefold_basin import HOST,MASK,WORLD,digest,line,pinned,req,write_packets,zip_item
from galespine_lee_spall import records,payload,walk
from offline_anvil import parse_chunk,SECTOR
from sparse_world import parse_masks

REGION='region/r.-2.1.mca'
REGION_SOURCE='2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126'
HOME=(-896,104,673)
EAST=(-879,104,673)
WEST=(-905,104,682)
A=(-847,99,701)
B=(-911,95,725)
EAST_SPUR=(EAST,(-861,102,673),(-855,100,686),A)
WEST_SPUR=(WEST,(-905,101,696),(-916,97,709),B)
LOW=(A,(-833,95,720),(-844,90,740),(-853,87,757),(-871,87,757),
     (-881,89,754),(-900,93,744),B)
LEDGE=(A,(-817,102,721),(-801,108,747),(-791,107,774),
       (-811,103,790),(-840,100,807),(-873,98,787),(-894,95,761),(-918,97,752),(-921,96,741),(-919,95,729),B)
# Dry alluvial terraces: wind cut behind the cistern, a narrow NW outlet,
# a broader lobe toward the south with an intentionally crooked old weir.
SECTIONS=((693,-888,-838),(704,-902,-815),(719,-922,-805),(739,-928,-786),
          (759,-929,-775),(779,-914,-775),(799,-890,-791),(817,-865,-815),
          (825,-839,-826))
# Intentionally different heights/forms on the dark side of the old runoff.
BASALT_WINGS=((-824,751,5),(-819,757,8),(-815,759,10),(-811,762,6),
              (-804,771,4),(-853,795,3),(-886,736,3),(-904,761,4),
              (-868,783,5))


def read(raw):
    packet=records(raw);cells={}
    for i,r in packet.items():
        cx,cz=-64+i%32,32+i//32
        for (x,y,z),m in parse_chunk(payload(r),cx,cz).items():
            cells[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packet,cells


def core():
    return {(x,z) for (a,la,ra),(b,lb,rb) in zip(SECTIONS,SECTIONS[1:]) for z in range(a,b+1)
            for x in range(round(la+(lb-la)*(z-a)/(b-a)),round(ra+(rb-ra)*(z-a)/(b-a))+1)}


def terrain(old,mask):
    paths=[line(p) for p in (EAST_SPUR,WEST_SPUR,LOW,LEDGE)]
    low,high=({(x,z) for x,_,z in a[6:-6]} for a in paths[2:])
    req(not low&high,'routes do not share their interior')
    route={}
    for p in paths:
        for x,y,z in p:
            req(route.setdefault((x,z),y)==y,'conflicting signed elevations')
    route.pop(EAST[::2]);route.pop(WEST[::2])
    occupied={p[::2] for p in old}
    core_set=core()
    field=set(core_set)
    req(not (field|route.keys())&occupied,'new design touches an occupied prior column')
    for x,z in route:
        if (x,z) in field:continue
        field.add((x,z))
        for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
            if (x+a,z+b) not in occupied:field.add((x+a,z+b))
    # Do not leave a side stub kissing the skirt of the sanctuary away from the signed toe.
    field={p for p in field if (p in route or p in core_set or
           min(hypot(p[0]-t[0],p[1]-t[2]) for t in (WEST,EAST))<4 or
           not any((p[0]+a,p[1]+b) in occupied for a,b in ((1,0),(-1,0),(0,1),(0,-1))))}
    req(14000<len(field)<20500,'expected one bounded, broad flood fan')
    req(all((x//512,z//512)==(-2,1) and mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16))
            for x,z in field),'shape leaves exact Moltres realm')
    near_original=[(x,z) for x,z in field
                   if any((x+a,z+b) in occupied for a,b in ((1,0),(-1,0),(0,1),(0,-1)))]
    req(near_original and all(min(hypot(x-p[0],z-p[2]) for p in (WEST,EAST))<4 for x,z in near_original),
        'unintended native border contact')
    taper={}
    for (x,z),y in route.items():
        for a in range(-8,9):
            for b in range(-8,9):
                q=(x+a,z+b);d=hypot(a,b)
                if d<=8 and q in field:taper[q]=min(taper.get(q,(100,0)),(d,y))
    qlow={(x,z) for x,_,z in paths[2]}
    cap={};bits={}
    for x,z in sorted(field):
        cleft_x=-872+21*exp(-((z-740)/43)**2)-4*exp(-((z-800)/22)**2)
        channel=14*exp(-((x-cleft_x)/16)**2-((z-752)/58)**2)
        bedrock=17*exp(-((x+810)/25)**2-((z-753)/47)**2)
        toe=6*exp(-((x+912)/34)**2-((z-746)/41)**2)
        beds=exp(-((z-784)/28)**2)*exp(-((x+855)/45)**2)
        y=97+(716-z)*.024-channel+bedrock+toe-4*beds
        d,walk_y=taper.get((x,z),(99,0));a=max(0,1-d/8)
        y=round(y*(1-a)+walk_y*a)
        top=route.get((x,z),y)-1
        mat=('tuff' if (x,z) in qlow else 'polished_tuff') if (x,z) in route else (
            'clay' if channel>10 else 'yellow_terracotta' if channel>7 and x>cleft_x+8 else
            'blackstone' if bedrock>12 and abs(z-759)<11 else
            'basalt' if bedrock>7 or toe>4.5 else
            'terracotta' if channel>4 or beds>.38 else 'tuff')
        cap[x,z]=top
        for yy in range(top-(8 if (x,z) in route else 5),top):
            bits[x,yy,z]='basalt' if yy<top-2 else 'tuff'
        bits[x,top,z]=mat
    for x,z,h in BASALT_WINGS:
        for a,b,s in ((0,0,h),(1,0,h-2),(-1,0,h-3),(0,1,h-1),(0,-1,2)):
            i,j=x+a,z+b
            req((i,j) in field and taper.get((i,j),(99,0))[0]>2.1,'formed rib touches a route')
            for y in range(1,max(0,s)+1):
                bits[i,cap[i,j]+y,j]='blackstone' if y==s and s>2 else 'basalt'
    # Open-air pressure weir. Thick cut basalt piers, offset oxidized copper gauge and
    # a stone fan spill lip explain where water once ran without generating any fluid.
    # Both terraces stay open; the exact crossing on z=757 never receives above-floor changes.
    weir={}
    for x,end in ((-869,4),(-868,5),(-867,6),(-866,6),(-865,5),(-864,4),(-863,3),
                  (-862,2),(-861,2),(-860,1),(-859,1),(-858,2),(-857,3),(-856,4)):
        for z in range(759,762):
            req((x,z) in field and (x,z) not in route,'weir above signed tread')
            for y in range(cap[x,z]+1,87+end-(z-759)):
                weir[x,y,z]='polished_andesite' if z==759 and y==86+end else 'stone_bricks'
    for x,z,dy,m in ((-866,759,2,'copper_block'),(-866,759,3,'copper_block'),
                     (-866,759,4,'copper_block'),(-865,759,4,'copper_block'),(-857,759,1,'calcite'),
                     (-861,761,1,'basalt'),(-865,761,1,'blackstone')):
        weir[x,87+dy,z]=m
    # Support under the compact cross-axis work ledge instead of an enclosing prefab.
    for x in (-869,-867,-865):
        for z in (758,759):
            req((x,z) not in route and (x,z) in field,'weir toes enter signed route')
            for y in range(cap[x,z]+1,87):
                weir[x,y,z]='basalt'
    # One full native anchor under the older displaced retaining stone.
    for y in range(cap[-861,761]+1,88):
        weir.setdefault((-861,y,761),'basalt')
    adjacent=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
    def faces(p):
        return [tuple(a+b for a,b in zip(p,n)) for n in adjacent]
    stone_base=(old|bits).keys()-weir.keys()
    ground={p for p in weir if any(q in stone_base for q in faces(p))}
    beam=deque(ground)
    while beam:
        p=beam.popleft()
        for q in faces(p):
            if q in weir and q not in ground:
                beam.append(q);ground.add(q)
    req(ground==weir.keys(),'unattached spillway masonry')
    bits.update(weir)
    new=old|bits
    for path in paths:
        req(all((x,y-1,z) in new and all((x,y+i,z) not in new for i in range(3)) for x,y,z in path),
            'ground or air missing')
        req(all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and (x,min(y,b)+2,z) not in new
                and (a,min(y,b)+2,c) not in new for (x,y,z),(a,b,c) in zip(path,path[1:])),
            'step/jump geometry fails')
    prior=[walk(old,HOME,f) for f in (EAST,WEST)]
    req(all(walk(new,HOME,f)==old_path for f,old_path in zip((EAST,WEST),prior)),
        'old sanctuary approach changed')
    q=deque([A[::2]]);reachable=set(q)
    while q:
        x,z=q.popleft()
        for a,b in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if (a,b) not in cap or (a,b) in reachable or abs(cap[a,b]-cap[x,z])>1:continue
            y=cap[a,b]+1
            if any((a,y+h,b) in new for h in (0,1)):continue
            q.append((a,b));reachable.add((a,b))
    req(len(reachable)>12000 and (low|high)<=reachable,'contours lack a broad connected floor')
    return bits,paths,field,reachable,prior,weir,near_original


def export(host,mask,dest):
    pinned(host.read_bytes(),HOST)
    owner=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    with ZipFile(host) as z:raw=pinned(z.read(WORLD+'/'+REGION),REGION_SOURCE)
    r,old=read(raw)
    b,paths,field,reach,prior,weir,ties=terrain(old,owner)
    req(not old.keys()&b.keys(),'old voxel touched')
    out,changed=write_packets(raw,r,b)
    packets,new=read(out)
    stays=sum(packets[k]==v for k,v in r.items())
    req(new==old|b and out[SECTOR:2*SECTOR]==raw[SECTOR:2*SECTOR] and len(packets)-stays==changed,
        'post encode identity failed')
    proof={'schema':'origins/private-emberwell-overflow/1','name':'Cistern Outwash','landmark':'Split Weir',
           'region':REGION,'source':HOST,'sourceRegion':REGION_SOURCE,'candidateRegion':digest(out),
           'columnsAdded':len(field),'reachableFloorColumns':len(reach),'newBlocks':len(b),
           'existingColumnsChanged':0,'oldPacketsUnchanged':stays,'addedChunks':len(packets)-len(r),
           'originalFootContacts':[EAST,WEST],'originalWalkLengths':[len(a)-1 for a in prior],
           'trailLengths':[len(a)-1 for a in paths],'trails':paths,'weirMasonry':len(weir),
           'contactColumns':sorted(ties),'materials':dict(Counter(b.values())),
           'serverStarted':False,'wildTerrainOnly':True,'waterOrRuntimeChanged':False}
    dest.mkdir()
    with ZipFile(dest/'Cistern-Outwash-Private.zip','x') as z:
        zip_item(z,REGION,out)
        zip_item(z,'Cistern-Outwash-Proof.json',json.dumps(proof,indent=2).encode()+b'\n')
    with ZipFile(dest/'Cistern-Outwash-Anvil-Audit.zip','x') as z:
        report={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(packets),
                'dry_blocks':len(new),'regions':{REGION:{'chunks':len(packets),'dry_blocks':len(new),'sha256':digest(out)}}}
        zip_item(z,REGION,out);zip_item(z,'geometry-receipt.json',json.dumps(report).encode())
        zip_item(z,'README.txt',b'Private dry Moltres terrain. No save or runtime installer.')
    print(json.dumps({k:v for k,v in proof.items() if k!='trails'},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','mask','dest'):p.add_argument(n,type=Path)
    a=p.parse_args();export(a.host,a.mask,a.dest)
