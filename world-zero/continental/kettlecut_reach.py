"""Private midgame Articuno restoration landscape, inside the Hangingwater trail bend."""
import argparse
from collections import Counter, deque
from gzip import decompress
import json
from math import exp, hypot
from pathlib import Path
from zipfile import ZipFile

from galespine_lee_spall import records, payload, walk
from offline_anvil import parse_chunk, SECTOR
from rimefold_basin import HOST, MASK, WORLD, digest, line, pinned, req, write_packets, zip_item
from sparse_world import parse_masks

REGION='region/r.-4.-3.mca'
SOURCE='beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d'
SLATEWAKE_REGION='region/r.-4.-2.mca'
SLATEWAKE_NEW='30725f1241859007f5f146e886b9ed4cfa445a7d4c87bd04dd25440665c1d8ab'
N=(-1990,99,-1310)
S=(-1962,124,-1440)
OLD_N=(-2000,104,-1298)
OLD_S=(-1962,117,-1451)
A=(-1970,99,-1316)
B=(-1955,121,-1426)
CONTACTS=((N,(-1985,99,-1310),(-1979,98,-1311),A),(S,(-1962,124,-1436),(-1960,123,-1431),B))
LOW=(A,(-1958,97,-1331),(-1947,93,-1348),(-1930,92,-1369),(-1919,93,-1391),
     (-1936,99,-1405),(-1943,109,-1411),(-1938,114,-1425),(-1948,118,-1432),B)
HIGH=(A,(-1949,103,-1312),(-1926,110,-1320),(-1905,120,-1338),(-1892,124,-1363),
      (-1894,125,-1389),(-1912,125,-1417),(-1933,124,-1435),(-1949,124,-1440),B)
BANDS=((-1440,-1950,-1929),(-1428,-1960,-1905),(-1413,-1968,-1885),
       (-1390,-1988,-1868),(-1367,-1980,-1862),(-1346,-1971,-1876),
       (-1328,-1971,-1887),(-1314,-1974,-1913),(-1308,-1953,-1935))
GROVES=((-1968,-1340,7),(-1969,-1347,9),(-1962,-1351,6),(-1960,-1359,10),
        (-1957,-1362,7),(-1958,-1374,8),(-1951,-1370,5),(-1948,-1378,10),
        (-1910,-1390,7),(-1904,-1394,5),(-1909,-1403,8),(-1917,-1406,6),
        (-1944,-1392,6),(-1950,-1395,8),(-1953,-1388,9),(-1961,-1396,6),
        (-1939,-1326,5),(-1931,-1328,7))
ERRATICS=((-1936,-1341,3),(-1902,-1354,4),(-1905,-1356,2),(-1911,-1381,3),
          (-1964,-1381,5),(-1959,-1380,2),(-1924,-1409,3),(-1884,-1376,4))
GAUGE=(-1923,-1378)
INSPECTION=((-1926,92,-1378),(-1925,92,-1378),(-1924,93,-1378))
ADJ=((0,1),(0,-1),(1,0),(-1,0))


def read(raw):
    packets=records(raw);cells={}
    for i,p in packets.items():
        cx,cz=-128+i%32,-96+i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,persistent_spruce=True,extra_dry={'moss_block'}).items():
            cells[16*cx+x,y,16*cz+z]=m.removeprefix('minecraft:')
    return packets,cells


def design(old,mask):
    occupied={p[::2] for p in old}
    paths=[line(p) for p in (*CONTACTS,LOW,HIGH)]
    lower,upper=({p[::2] for p in leg[4:-4]} for leg in paths[2:])
    req(not lower&upper,'Lower channel and rim trails have an unintended crossing')
    route={}
    for leg in paths:
        for x,y,z in leg:req(route.setdefault((x,z),y)==y,'Route floors conflict')
    req(INSPECTION[0] in paths[2],'Inspection spur is not on low trail')
    for x,y,z in INSPECTION: req(route.setdefault((x,z),y)==y,'Inspection floor conflicts with route')
    for p in (N,S):route.pop(p[::2])
    core={(x,z) for (a,l,r),(b,k,s) in zip(BANDS,BANDS[1:]) for z in range(a,b+1)
          for x in range(round(l+(k-l)*(z-a)/(b-a)), round(r+(s-r)*(z-a)/(b-a))+1)}
    req(not (core|route.keys())&occupied, f'Design crossed older terrain {sorted((core|route.keys())&occupied)[:12]}')
    def older_near(p): return any((p[0]+a,p[1]+b) in occupied for a,b in ADJ)
    def near_contacts(p):return min(hypot(p[0]-x,p[1]-z) for x,_,z in (N,S))<4
    field=core|route.keys()
    field|={(x+a,z+b) for x,z in route.keys()-core for a,b in ADJ if (x+a,z+b) not in occupied and
            (not older_near((x+a,z+b)) or near_contacts((x+a,z+b)))}
    req(10000<=len(field)<=18000 and all((x//512,z//512)==(-4,-3) and
        mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in field),
        f'Footprint {len(field)} not wholly in target-sized bounded reserve')
    contact_points={p for p in field if older_near(p)}
    req(contact_points and all(near_contacts(p) for p in contact_points),
        f'Spurious contacts {sorted(p for p in contact_points if not near_contacts(p))[:12]}')
    grading={}
    for (x,z),y in route.items():
        for a in range(-8,9):
            for b in range(-8,9):
                p=(x+a,z+b);d=hypot(a,b)
                if p in field and d<=8:grading[p]=min((d,y),grading.get(p,(99,0)))

    def moraine(x,z):
        stream_x=-1945+27*exp(-((z+1391)/31)**2)-10*exp(-((z+1326)/19)**2)
        channel=11*exp(-((x-stream_x)/15)**2-((z+1378)/66)**2)
        wall_axis=-1908-11*exp(-((z+1427)/30)**2)+9*exp(-((z+1371)/32)**2)
        cirque=20*exp(-((x-wall_axis)/32)**2-((z+1383)/64)**2)
        till=5*exp(-((x+1966)/22)**2-((z+1382)/27)**2)
        y=102+(-z-1320)*.14+cirque-channel+till
        if abs(x-stream_x)<5:mat='polished_andesite'
        elif channel>5.5:mat='clay'
        elif channel>3.0:mat='tuff'
        elif cirque>7 and abs(x-wall_axis+6)<2.4:mat='calcite'
        elif cirque>12 and z<-1347:mat='snow_block'
        elif till>2.2:mat='moss_block'
        else:mat='andesite'
        return y,mat

    surface={};added={}
    for x,z in sorted(field):
        y,mat=moraine(x,z);d,h=grading.get((x,z),(99,0));blend=max(0,1-d/8)
        top=route[x,z]-1 if (x,z) in route else round((1-blend)*y+blend*h)-1
        if (x,z) in route:mat='tuff' if (x,z) not in upper else 'andesite'
        surface[x,z]=top
        for i in range(1,6):added[x,top-i,z]='tuff' if i==1 else 'stone'
        added[x,top,z]=mat
    for x,z,h in ERRATICS:
        for a,b,k in ((0,0,h),(0,1,h-1),(-1,0,h-2),(-1,1,1)):
            p=x+a,z+b
            req(p in core and grading.get(p,(99,0))[0]>2,f'Erratic on signed tread {p}')
            for i in range(1,k+1):added[p[0],surface[p]+i,p[1]]='andesite' if i==k else 'stone'
    for j,(x,z,h) in enumerate(GROVES):
        req((x,z) in core and grading.get((x,z),(99,0))[0]>3,f'Spruce on signed tread {(x,z)}')
        top=surface[x,z];lean=-1 if j%4 else 1
        for y in range(1,h+1):added[x,top+y,z]='spruce_log'
        for dy,w in ((h-3,2),(h-2,2),(h-1,1),(h,1),(h+1,0)):
            for a in range(-w,w+1):
                for b in range(-w,w+1):
                    p=x+a+lean*(dy>=h),z+b
                    if p in core and abs(a)+abs(b)<=w+1 and grading.get(p,(99,0))[0]>2 and top+dy>surface[p]:
                        added.setdefault((p[0],top+dy,p[1]),'spruce_leaves')
    # One low retaining sill with a graduated mineral face. Three dry slots
    # remained after glacial silt choked the channel; it isn't a door or a water simulation.
    gx,gz=GAUGE;datum=INSPECTION[-1][1]
    for dx,dz,h,mat in ((-2,0,1,'stone'),(-1,0,2,'andesite'),(0,0,4,'polished_andesite'),
                         (1,0,2,'polished_andesite'),(2,0,1,'tuff'),(2,1,1,'tuff'),(0,1,1,'tuff')):
        p=gx+dz,gz+dx
        req((p not in route) and p in core,f'Gauge on signed tread {p}')
        for yy in range(min(surface[p]+1,datum),datum+h):
            added[p[0],yy,p[1]]='calcite' if (dx,dz)==(0,0) and yy in (datum+1,datum+3) else mat
    out=old|added
    req(out.get((gx,datum+1,gz))=='calcite' and (gx-1,datum+1,gz) not in out,
        'Runoff Gauge needs visible calcite at the signed observation eye')
    old_paths=[walk(old,a,b) for a,b in ((OLD_N,N),(OLD_S,S))]
    req([len(q)-1 for q in old_paths]==[22,19],'Old signed connector reach changed')
    req(old_paths==[walk(out,a,b) for a,b in ((OLD_N,N),(OLD_S,S))],
        'Expansion retargeted an old approach')
    for leg in (*paths,INSPECTION):
        req(all((x,y-1,z) in out and all((x,y+i,z) not in out for i in range(3)) for x,y,z in leg),'Insufficient trail headroom')
        req(all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                all((u,min(y,b)+2,v) not in out for u,v in ((x,z),(a,c)))
                for (x,y,z),(a,b,c) in zip(leg,leg[1:])), 'A trail move needs nonstandard movement')
    seen={A[::2]};q=deque(seen)
    while q:
        x,z=q.popleft()
        for a,b in ADJ:
            p=x+a,z+b
            if p not in surface or p in seen or abs(surface[p]-surface[x,z])>1:continue
            if any((u,min(surface[p],surface[x,z])+h,v) in out for u,v in (p,(x,z)) for h in (2,3)):continue
            # Both individuals fit when entering either column.
            if any((p[0],surface[p]+i,p[1]) in out for i in (1,2)):continue
            seen.add(p);q.append(p)
    req(len(seen)>=.8*len(field) and (lower|upper|{p[::2] for p in INSPECTION})<=seen,f'Disconnected terrain, traversable {len(seen)}/{len(field)}')
    return added,paths,old_paths,len(field),len(seen),contact_points,datum,surface


def build(host,masks,dest):
    masks=parse_masks(json.loads(decompress(pinned(masks.read_bytes(),MASK))))['articuno']
    pinned(host.read_bytes(),HOST)
    with ZipFile(host) as z:old_region=pinned(z.read(WORLD+'/'+REGION),SOURCE)
    packets,old=read(old_region)
    add,paths,old_paths,columns,reachable,contact,datum,surface=design(old,masks)
    raw,hits=write_packets(old_region,packets,add)
    native,decoded=read(raw)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in add}
    req(decoded==old|add and all(native[k]==v for k,v in packets.items() if k not in touched)
        and raw[SECTOR:2*SECTOR]==old_region[SECTOR:2*SECTOR],'Native encoding changed unsigned terrain')
    req(len(native)==len(packets)+len(touched-packets.keys()) and hits==len(touched),'Unexpected native chunk footprint')
    report={'schema':'origins/private-kettlecut-reach/1','name':'Kettlecut Reach','realm':'Articuno',
            'campaign':'Hangingwater Shelves: Moraine Intake to Iceglass Relay','region':REGION,'host':HOST,
            'sourceRegion':SOURCE,'candidateRegion':digest(raw),'neverReplacesRegion':SLATEWAKE_REGION,
            'compatibleSeparateSlatewakeRegion':SLATEWAKE_NEW,'oldContactFeet':[N,S],'oldCampaignWitnesses':[OLD_N,OLD_S],
            'oldConnectorRoutes':old_paths,'explicitContacts':sorted(contact),'newColumns':columns,
            'connectedDryFloorColumns':reachable,'previousOccupiedColumnsChanged':0,
            'oldNativePacketsUnchanged':sum(native[k]==v for k,v in packets.items()),'newPackets':len(native)-len(packets),
            'trailSteps':[len(q)-1 for q in paths],'trails':paths,'spruceAuthored':len(GROVES),
            'restorationRelic':{'name':'Runoff Gauge','dryScaleFoot':[GAUGE[0],datum,GAUGE[1]],
                                'drySpurFromLowerTrail':INSPECTION,'exposedCalciteAtEye':(GAUGE[0],datum+1,GAUGE[1])},
            'oldProgressionPreserved':True,'hasMobsNodesPayoutsOrLiveFluids':False,'nativeWalked':False,
            'dryMaterials':dict(Counter(add.values()))}
    dest.mkdir()
    with ZipFile(dest/'Kettlecut-Reach-Private.zip','x') as z:
        zip_item(z,REGION,raw);zip_item(z,'Kettlecut-Reach-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(dest/'Kettlecut-Reach-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1',
            'terrain_chunks':len(native),'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(native),
            'dry_blocks':len(decoded),'sha256':digest(raw)}}}).encode())
        zip_item(z,'README.txt',b'Kettlecut Reach private terrain only, no gameplay/world metadata.')
    print(json.dumps({k:v for k,v in report.items() if k not in ('trails','oldConnectorRoutes')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','mask','dest'):p.add_argument(n,type=Path)
    a=p.parse_args()
    build(a.host,a.mask,a.dest)
