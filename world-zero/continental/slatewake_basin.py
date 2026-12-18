"""Private Articuno region candidate: hand-authored drift bands and a snow survey watch."""
import argparse
from collections import Counter, deque
from gzip import decompress
import json
from math import exp, hypot
from pathlib import Path
from zipfile import ZipFile

from rimefold_basin import MASK, REGION, digest, line, pinned, read, req, write_packets, zip_item
from galespine_lee_spall import walk
from offline_anvil import SECTOR
from sparse_world import parse_masks

RIMEFOLD_ZIP = '9c0edd0cc75534ac9d37682d8f50d740fb839939706a4e647f2f8fcf57800c8f'
SOURCE = '52f56e73a590b748e47e6d2ffea0ecf75d06aa603566d828cce7184efda616be'
NORTH = (-1969,102,-684)
SOUTH = (-1990,87,-978)
N = (-1943,102,-709)
S = (-1967,93,-957)
SHORE = (N,(-1927,99,-735),(-1932,97,-771),(-1917,95,-798),(-1919,91,-826),
         (-1902,91,-847),(-1913,89,-881),(-1923,90,-911),(-1937,92,-938),S)
WATCH = (N,(-1903,109,-723),(-1861,114,-741),(-1826,116,-765),(-1820,120,-799),
         (-1838,118,-824),(-1838,116,-833),(-1838,116,-855),(-1827,116,-871),(-1848,110,-896),
         (-1885,105,-914),(-1913,100,-940),S)
LEADS = ((NORTH,(-1955,101,-684),(-1949,101,-693),N),
         (SOUTH,(-1979,86,-978),(-1974,88,-970),S))
# Sections of the cirque read like two offset glacial lobes and an eroded toe, not a boxed valley.
CROSSINGS = ((-972,-1960,-1902),(-961,-1976,-1874),(-945,-1983,-1850),
             (-917,-1971,-1816),(-892,-1987,-1779),(-870,-1971,-1758),
             (-839,-1961,-1737),(-814,-1953,-1751),(-792,-1942,-1744),
             (-767,-1957,-1762),(-738,-1951,-1771),(-718,-1942,-1801),
             (-700,-1937,-1836),(-691,-1924,-1878))
# Unlike a generic carpet, each frost-bent tree is in one of five separate meltwater groves.
GROVES = ((-1946,-757,7),(-1940,-761,10),(-1939,-769,6),(-1948,-776,8),
          (-1885,-802,10),(-1881,-806,8),(-1873,-813,9),(-1880,-820,11),
          (-1874,-826,7),(-1867,-828,6),(-1944,-879,8),(-1937,-877,10),
          (-1933,-883,9),(-1934,-892,6),(-1932,-905,8),(-1927,-905,6),
          (-1860,-912,10),(-1867,-916,8),(-1862,-924,9),(-1854,-918,7),
          (-1767,-843,6),(-1773,-849,7),(-1778,-842,9))
WATCH_X,Z0,Z1,LEVEL = -1838,-849,-836,116


def body():
    return {(x,z) for (a,l,r),(b,l2,r2) in zip(CROSSINGS,CROSSINGS[1:])
            for z in range(a,b+1)
            for x in range(round(l+(l2-l)*(z-a)/(b-a)),round(r+(r2-r)*(z-a)/(b-a))+1)}


def sweep(old,mask):
    occupied={(x,z) for x,_,z in old}
    paths=[line(k) for k in (*LEADS,SHORE,WATCH)]
    req(not ({(x,z) for x,_,z in paths[2][7:-7]} & {(x,z) for x,_,z in paths[3][7:-7]}),
        'the cirque trails must diverge and stay apart')
    routing={}
    for p in paths:
        for x,y,z in p:
            req(routing.setdefault((x,z),y)==y, 'conflicting track floors')
    routing.pop((NORTH[0],NORTH[2]));routing.pop((SOUTH[0],SOUTH[2]))
    core=body()
    req(not (core|routing.keys())&occupied,'construction hits an older occupied column')
    entry={(x+a,z+b) for x,z in routing if (x,z) not in core for a,b in
           ((0,0),(0,1),(0,-1),(1,0),(-1,0)) if (x+a,z+b) not in occupied}
    field=core|entry
    req(39000<len(field)<54000 and all(
        (x//512,z//512)==(-4,-2) and mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16))
        for x,z in field),'field crossed its bounded Articuno reserve')
    # The two spurs meet the original road shoulder only; no arbitrary false crossings.
    touches={(x,z) for x,z in field if any((x+i,z+j) in occupied for i,j in ((1,0),(-1,0),(0,1),(0,-1)))}
    req(len(touches)<=12 and all(min(hypot(x-a,z-c) for a,_,c in (NORTH,SOUTH))<4 for x,z in touches),
        'unexpected seam outside the old roads')
    blend={}
    for (x,z),y in routing.items():
        for dx in range(-8,9):
            for dz in range(-8,9):
                at=x+dx,z+dz; d=hypot(dx,dz)
                if d<=8 and at in field:blend[at]=min((d,y),blend.get(at,(99,0)))
    def ground(x,z):
        # Ice pushed along the eastern rim; a smaller meltwater seam wanders below it.
        rim_x=-1800+17*exp(-((z+827)/73)**2)
        ridge=31*exp(-((x-rim_x)/39)**2-((z+827)/114)**2)
        spur=16*exp(-((x+1879)/34)**2-((z+760)/54)**2)
        run_x=-1914-15*exp(-((z+771)/58)**2)-17*exp(-((z+923)/49)**2)
        melt=11*exp(-((x-run_x)/17)**2-((z+843)/89)**2)
        bench=5*exp(-((x+1940)/42)**2-((z+933)/52)**2)
        y=98+(z+835)*.024+ridge+spur+bench-melt
        face=('calcite' if ridge>14 and abs(x-(rim_x-17))<4 else
              'snow_block' if ridge>9 or spur>8 else 'polished_andesite' if bench>3.8 else
              'tuff' if melt>4 else 'andesite')
        return y,face
    low={(x,z) for x,_,z in paths[2]}
    add={};tops={}
    station={(x,z) for x in range(WATCH_X-7,WATCH_X+8) for z in range(Z0-3,Z1+4)}
    req(station <= core,'watch placement outside field')
    for x,z in sorted(field):
        y,face=ground(x,z); d,h=blend.get((x,z),(99,0))
        w=max(0,1-d/8);top=round(y*(1-w)+h*w)-1
        if (x,z) in routing:
            top=routing[x,z]-1
            face='tuff' if (x,z) in low else 'polished_andesite'
        if (x,z) in station:
            req((x,z) not in routing or top==LEVEL-1,'watch landing disagrees with path level')
            top=LEVEL-1
            if abs(x-WATCH_X)<=3: face='stone_bricks'
        tops[x,z]=top
        for yy in range(top-(9 if (x,z) in routing or (x,z) in station else 5),top):
            add[x,yy,z]='stone' if yy<top-1 else 'tuff'
        add[x,top,z]=face
    for i,(x,z,h) in enumerate(GROVES):
        for dx,dz in ((0,0),(-2,0),(0,-2),(2,0),(0,2)):
            req((x+dx,z+dz) in core and blend.get((x+dx,z+dz),(99,0))[0]>2.2
                and (x+dx,z+dz) not in station,'grove intrudes on walking clearance')
        base=tops[x,z]
        for y in range(base+1,base+h+1):add[x,y,z]='spruce_log'
        lean=(-1 if i%3 else 1)
        for height,width in ((h-4,2),(h-3,2),(h-2,1),(h-1,2),(h,1),(h+1,0)):
            for dx in range(-width,width+1):
                for dz in range(-width,width+1):
                    a,c=x+dx+(lean if height>=h else 0),z+dz
                    if abs(dx)+abs(dz)>width+1 or (a,c) not in core:continue
                    add.setdefault((a,base+height,c),'spruce_leaves')
    watch={}
    def unit(x,y,z,material):
        req((x,z) in station and LEVEL<=y<=LEVEL+10,'unsafe masonry dimension')
        watch[x,y,z]=material
    # Thick dry-stone walls, deep weather-side slits, open walk-through. A shattered north eave
    # and a lower east records recess distinguish it from an entrance to a symmetric dungeon.
    for z in range(Z0,Z1+1):
        for dx in (-6,-5,5,6):
            for h in range(0,6-(z>Z1-3 and dx>0)):
                if h in (2,3) and (dx<0 and z in (Z0+3,Z0+7) or dx>0 and z in (Z0+5,Z0+6)):continue
                unit(WATCH_X+dx,LEVEL+h,z,'polished_andesite' if h==5 or (h==1 and z%5==0) else 'stone_bricks')
    for z in (Z0,Z1):
        for dx in range(-5,6):
            for h in range(0,8):
                if abs(dx)<=2 and h<=4-abs(dx)//2:continue
                if h>7-abs(dx)//2 or (z==Z1 and dx<=-1 and h>=5):continue
                unit(WATCH_X+dx,LEVEL+h,z,'polished_andesite' if h>=4 else 'stone_bricks')
    for z in range(Z0+1,Z1):
        for dx in range(-6,7):
            h=8-abs(dx)//2
            if (z>Z1-5 and dx<-1) or (z in (Z0+3,Z0+4) and dx==0):continue
            unit(WATCH_X+dx,LEVEL+h,z,'stripped_spruce_log' if z in (Z0+1,Z0+7,Z1-2) else 'spruce_planks')
    for z in (Z0+2,Z0+3,Z0+9):
        for dx in (3,4):unit(WATCH_X+dx,LEVEL,z,'polished_tuff')
    for z in (Z0+1,Z0+10):
        for dx in (-4,4):unit(WATCH_X+dx,LEVEL+4,z,'copper_block')
    add.update(watch)
    new=old|add
    for p in paths:
        req(all((x,y-1,z) in new and all((x,y+h,z) not in new for h in range(3)) for x,y,z in p),
            'unsafe solid/air route supports')
        req(all(abs(x-a)+abs(z-c)==1 and abs(y-b)<=1 and
                (x,min(y,b)+2,z) not in new and (a,min(y,b)+2,c) not in new
                for (x,y,z),(a,b,c) in zip(p,p[1:])), 'unsafe physical corner or elevation')
    anchors=(((-1984,95,-678),NORTH),((-2007,98,-981),SOUTH))
    old_witness=[]
    for a,b in anchors:
        old_walk=walk(old,a,b)
        req(old_walk==walk(new,a,b),'existing approach walk shifted')
        old_witness.append(len(old_walk)-1)
    # Measure graph reachability at the new open floor; roof tops are not counted as exploration.
    route_pos={(x,z) for x,_,z in paths[2]+paths[3]}
    q=deque([next(iter(route_pos))]);seen=set(q)
    while q:
        x,z=q.popleft()
        for a,c in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if (a,c) not in tops or (a,c) in seen or abs(tops[x,z]-tops[a,c])>1:continue
            y=tops[a,c]+1
            if any((a,y+h,c) in new for h in (0,1)):continue
            seen.add((a,c));q.append((a,c))
    req(route_pos<=seen and len(seen)>26000,'cirque separates marked trails or lacks a broad connected floor')
    return old,add,paths,field,station,watch,seen,old_witness


def build(rimefold,mask,dest):
    with ZipFile(rimefold) as z:
        pinned(rimefold.read_bytes(),RIMEFOLD_ZIP)
        packet=pinned(z.read(REGION),SOURCE)
    owners=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['articuno']
    packets,base=read(packet,True)
    old,add,paths,field,station,watch,reachable,old_witness=sweep(base,owners)
    req(not old.keys()&add.keys(),'existing block replacement')
    out,touched=write_packets(packet,packets,add)
    new,blocks=read(out,True)
    unchanged=sum(new[i]==v for i,v in packets.items())
    req(blocks==old|add and out[SECTOR:2*SECTOR]==packet[SECTOR:2*SECTOR] and len(new)-unchanged==touched,
        'post encoder differential is not exact')
    report={'schema':'origins/private-slatewake-basin/1','sourceZip':RIMEFOLD_ZIP,'sourceRegion':SOURCE,
            'region':REGION,'category':'terrain-only candidate','candidateRegion':digest(out),
            'newColumns':len(field),'newBlocks':len(add),'oldColumnsChanged':0,'unchangedOldPackets':unchanged,
            'connectedFloor':len(reachable),'pathLengths':[len(p)-1 for p in paths],'paths':paths,
            'existingRoadAccess':old_witness,'surveyWatch':{'name':'Driftglass Watch','masonryBlocks':len(watch),
            'footprintColumns':len(station),'doorways':[[WATCH_X,LEVEL,Z0],[WATCH_X,LEVEL,Z1]]},
            'materials':dict(Counter(add.values())),'serverStarted':False,'runtimeChanged':False}
    dest.mkdir()
    with ZipFile(dest/'Slatewake-Basin-Region.zip','x') as z:
        zip_item(z,REGION,out);zip_item(z,'Slatewake-Basin-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(dest/'Slatewake-Basin-Anvil-Audit.zip','x') as z:
        receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(new),
                 'dry_blocks':len(blocks),'regions':{REGION:{'chunks':len(new),'dry_blocks':len(blocks),'sha256':digest(out)}}}
        zip_item(z,REGION,out);zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode())
        zip_item(z,'README.txt',b'Private Slatewake geometry only. No EULA, deploy, or game data.\n')
    short={k:v for k,v in report.items() if k!='paths'}
    print(json.dumps(short,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('rimefold','mask','dest'):p.add_argument(name,type=Path)
    a=p.parse_args(); build(a.rimefold,a.mask,a.dest)
