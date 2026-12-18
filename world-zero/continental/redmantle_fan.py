"""Optional Moltres valley expansion on the exact twelve-field geometry."""
from argparse import ArgumentParser
from collections import Counter, deque
from gzip import decompress
from itertools import combinations
import json
from math import exp, hypot
from pathlib import Path
from zipfile import ZipFile

from driftbreak_cornice import TWELVE, first_hit, read
from galespine_lee_spall import walk
from offline_anvil import SECTOR
from rimefold_basin import MASK, digest, line, pinned, req, write_packets, zip_item
from slagveil_ravine import area
from sparse_world import parse_masks

REGION='region/r.-4.3.mca'
REGION_SHAPE=(-4,3)
ORIGINAL='1b568053526662505105c16072d03e0ae91d7f067c196aed263bab3a6c4e962f'
QUARRY='4995c6568b198049ee5f2a5fcdc0aab8a75cb41b9c850f383fb317edaa96dae8'
N=(-1631,101,1914); S=(-1627,104,1991)
ROAD_N=(-1644,92,1914); ROAD_S=(-1637,95,1991)
# Staggered cooled lobes across a dry fan, with a narrow notch at the abandoned
# intake and a broad terrace, not parallel routes over a uniform shape.
BANDS=((1887,-1598,-1561),(1896,-1613,-1546),(1908,-1619,-1542),
       (1922,-1613,-1538),(1938,-1598,-1537),(1955,-1599,-1539),
       (1971,-1606,-1537),(1986,-1618,-1538),(2001,-1609,-1543),
       (2014,-1608,-1545),(2027,-1599,-1550),(2040,-1586,-1554))
N_IN=(N,(-1618,101,1914),(-1604,100,1920))
S_IN=(S,(-1626,103,1991),(-1615,104,1991),(-1600,104,1987))
DRAW=(N_IN[-1],(-1596,96,1937),(-1586,94,1947),
      (-1582,93,1960),(-1584,95,1970),(-1594,100,1981),S_IN[-1])
RIB=(N_IN[-1],(-1584,103,1919),(-1568,109,1934),
     (-1560,112,1955),(-1558,111,1978),(-1570,108,1991),
     (-1583,105,1996),S_IN[-1])
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))
LEE=(-1582,93,1960)
UPPER=(-1560,112,1955)
CUES=((-1580,1956),(-1579,1957),(-1578,1959),
      (-1562,1955),(-1564,1956),(-1566,1956))


def relief(x,z):
    draw=-1585-11*exp(-((z-1925)/17)**2)-5*exp(-((z-1981)/15)**2)
    axis=-1553-13*exp(-((z-1914)/20)**2)+5*exp(-((z-1988)/17)**2)
    gutter=11*exp(-((x-draw)/12)**2-((z-1954)/40)**2)
    ribs=13*exp(-((x-axis)/13)**2-((z-1958)/47)**2)
    spur=4*exp(-((x+1580)/19)**2-((z-2004)/13)**2)
    datum=104+.025*(z-1960)
    ground='tuff' if gutter>6 else 'terracotta'
    if ribs>8:ground='basalt'
    elif ribs>5:ground='blackstone'
    elif gutter<4 and abs(z-(1945+.35*(x+1582)))<2:ground='andesite'
    return datum+ribs+spur-gutter, ground


def dry(blocks,p):
    x,y,z=p
    return (x,y-1,z) in blocks and all((x,y+i,z) not in blocks for i in range(3))


def field(old,reserve,route,*,refined=False):
    occupied={p[::2] for p in old}
    near=lambda a,b: any((a+u,b+v) in occupied for u,v in DIRECTIONS)
    in_world=lambda a,b: (a//512,b//512)==REGION_SHAPE and (
        reserve.get((a//16,b//16),(0,)*16)[b%16] & (1<<(a%16)))
    permitted_touch=lambda a,b: min(hypot(a-x,b-z) for x,_,z in (N,S))<2.01
    routes=[line(q) for q in (N_IN,S_IN,DRAW,RIB)]
    add_treads={}
    for path in routes:
        for x,y,z in path:
            if (x,y,z) not in (N,S):
                req(add_treads.setdefault((x,z),y)==y,'conflicting valley grades')
    req(all((a,b) not in occupied for a,b in add_treads),'tie overruns existing terrain')
    req(set(routes[2][1:-1]).isdisjoint(routes[3][1:-1]),'upper and lower marks cross')
    core={(a,b) for a,b in area(BANDS)|add_treads.keys() if (a,b) not in occupied
          and (not near(a,b) or permitted_touch(a,b)) and in_world(a,b)}
    req(add_treads.keys()<=core and 8000<=len(core)<=15000,'fan exceeds exact reserve or size')
    edges={(a+u,b+v) for a,b in core if near(a,b) for u,v in DIRECTIONS}&occupied
    exact_ties=sorted((x,y+1,z) for x,y,z in old if (x,z) in edges and dry(old,(x,y+1,z)))
    req(N in exact_ties and S in exact_ties and len(exact_ties)<=12,'ambiguous old edge contacts')
    blend={}
    for (x,z),h in add_treads.items():
        for a in range(-9,10):
            for b in range(-9,10):
                k=x+a,z+b;d=hypot(a,b)
                if d<=9 and k in core:blend[k]=min((d,h),blend.get(k,(10,0)))
    add={}; tops={}
    for x,z in sorted(core):
        h,m=relief(x,z);d,target=blend.get((x,z),(10,h))
        f=max(0,1-d/9)
        top=add_treads.get((x,z),round(h*(1-f)+target*f))-1
        if (x,z) in add_treads:
            m='tuff' if x<=-1578 else 'basalt'
        for y in range(min(87,top-8),top):
            band=y-94+.14*(z-1951)+.08*(x+1586)
            add[x,y,z]='andesite' if 1<band<3 else 'blackstone' if 8<band<9.5 else (
                'basalt' if y<top-3 else 'tuff' if m=='tuff' else 'terracotta')
        add[x,top,z]=m
        tops[x,z]=top
    # Exposed copper reference flecks on the faces surrounding existing benches;
    # no ore, source block, gameplay provider, interactive state or harvest rule.
    for x,z in CUES:
        req((x,z) in tops and (x,z) not in add_treads,'outcrop intersects signed feet')
        y=tops[x,z]
        add[x,y,z]='copper_block' if (x+z)%2==0 else 'andesite'
    built=[]
    dressed=[]
    if refined:
        # The installation is a shoulder-supported broken quench
        # deflector, not a freestanding ring or fence across the draw.
        wall={(-1578,1952):('andesite','tuff_bricks'),
              (-1577,1952):('andesite','andesite','tuff_bricks'),
              (-1576,1951):('andesite','tuff_bricks'),(-1575,1950):('andesite',)}
        # A coherent deck at one elevation, with an open front to the dry
        # walk. The stone footing is level with the old natural slope,
        # not a pair of isolated wood blocks stuck to separate risers.
        for x,z in ((-1581,1953),(-1580,1953),(-1581,1954),(-1580,1954),
                    (-1581,1955),(-1580,1955)):
            start=tops[x,z]
            req(92<=start<=93 and (x,z) not in add_treads and (x,z) not in CUES,
                'quench platform is no longer supported by the new bank')
            if start==93:
                # Reface draft tuff top blocks beneath the approach eye,
                # never an existing realm voxel. A raised edge looked like a
                # fence at actual 1.62-block eye height.
                add[x,93,z]='dark_oak_planks'
                dressed.append((x,93,z))
            else:
                wall[x,z]=('dark_oak_planks',)
        # Offset short quench ribs in the existing basin's west cut.
        # These splinter the silhouette without crossing old ground.
        strata={}
        for x,z in ((-1608,1974),(-1612,1978),(-1615,1982),(-1618,1986)):
            for i in range(4):
                q=(x+i,z+i//2)
                if q in tops and q not in add_treads and q not in CUES and q not in wall:
                    strata[q]=('blackstone',) if i%3==0 else ('basalt','andesite') if i==1 else ('basalt',)
        req(all(q in tops and q not in add_treads and q not in CUES for q in wall),
            'revetment intersects original geometry, cue, or signed path')
        for (x,z),materials in sorted((wall|strata).items()):
            h=tops[x,z]
            for i,material in enumerate(materials,1):
                add[x,h+i,z]=material
                built.append((x,h+i,z))
            tops[x,z]=h+len(materials)
    full=old|add
    req(all(dry(full,p) for leg in routes for p in leg),'effective route blocked')
    req(all(sum(abs(a[i]-b[i]) for i in (0,2))==1 and abs(a[1]-b[1])<=1
            for leg in routes for a,b in zip(leg,leg[1:])),'asymmetric travel step')
    # Any new shortcut would have to shorten a path between two original
    # dry contact feet. Test that boundary and the signed road independently.
    def maybe_distance(blocks,a,b):
        try:
            return len(walk(blocks,a,b))-1
        except ValueError as e:
            if str(e)!='Scout not reachable and reversible':raise
            return None
    old_pair_paths={(a,b):maybe_distance(old,a,b) for a,b in combinations(exact_ties,2)}
    for (a,b),d in old_pair_paths.items():
        after=maybe_distance(full,a,b)
        req(after==d,f'change to original walk {a}->{b}: {d} became {after}')
    old_road_d=len(walk(old,ROAD_N,ROAD_S))-1
    req(old_road_d==94 and len(walk(full,ROAD_N,ROAD_S))-1==old_road_d,
        'old survey road approach changed')
    req(ROAD_N in route and ROAD_S in route,'wrong exact survey treads')
    start=N_IN[-1][::2]; connected={start}; q=deque([start])
    while q:
        x,z=q.popleft()
        for a,b in DIRECTIONS:
            pt=x+a,z+b
            if pt in tops and pt not in connected and abs(tops[pt]-tops[x,z])<=1:
                connected.add(pt);q.append(pt)
    req(len(connected)>=.88*len(core) and all(p[::2] in connected for leg in routes for p in leg if p not in (N,S)),
        'cut leaves broad unreachable terraces')
    # Habitat evidence is exact dry 3x3 clearance, nearest route refuge and
    # bench optics; it is not a spawn declaration.
    habitat={}
    for label,p in (('Quench Draw',LEE),('Cinder Rib',UPPER)):
        x,y,z=p
        patch=[(a,tops[a,b]+1,b) for a in range(x-1,x+2) for b in range(z-1,z+2)]
        req(all(abs(h-y)<=1 and dry(full,(a,h,b)) for a,h,b in patch),'wet or steep observation stand')
        left,right=len(walk(full,p,N))-1,len(walk(full,p,S))-1
        target=min((c for c in CUES),key=lambda c:hypot(c[0]-x,c[1]-z))
        target_y=tops[target]+.75
        aim=(target[0]+.5,target_y,target[1]+.5)
        eye=(x+.5,y+1.62,z+.5)
        hit=first_hit(full,eye,aim)
        req(hit==(target[0],tops[target],target[1]),f'blocked hunt survey sightline {label}:{hit}')
        habitat[label]={'feet':p,'eyes':eye,'aim':aim,'firstHit':hit,'dryCells':patch,
                        'northSouthRetreatEdges':[left,right],'habitatOrNodeActive':False}
    return add,core,connected,habitat,exact_ties,[len(seg)-1 for seg in routes],built,dressed


def build(base,mask,quarry,output,*,refined=False):
    pinned(base.read_bytes(),TWELVE)
    reserve=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['moltres']
    route={tuple(p) for p in json.loads(pinned(quarry.read_bytes(),QUARRY))['main_route']}
    with ZipFile(base) as z:original=pinned(z.read(REGION),ORIGINAL)
    old_packets,old=read(original,REGION_SHAPE)
    add,core,connected,habitat,ties,lengths,built,dressed=field(old,reserve,route,refined=refined)
    raw,count=write_packets(original,old_packets,add)
    packets,cells=read(raw,REGION_SHAPE)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in add}
    req(cells==old|add and len(touched)==count and all(
        packets[k]==v for k,v in old_packets.items() if k not in touched)
        and raw[SECTOR:SECTOR*2]==original[SECTOR:SECTOR*2],'unapproved packet changes')
    # Existing, separate level-five Cyndaquil placement candidate, west of
    # the haul road. Keep its habitat and route/ray columns byte-neutral.
    ash_lee={(x,z) for x in range(-1652,-1637) for z in range(1885,1888)}
    req(ash_lee.isdisjoint(core) and (old[-1651,85,1886]=='tuff'),
        'independent Ash Lee hunt scope changed')
    xs,zs=zip(*core)
    report={'schema':'origins/private-redmantle-fan/1','sourceGeometry':TWELVE,
            'oldRegion':ORIGINAL,'candidateRegion':digest(raw),'region':REGION,
            'newColumns':len(core),'contiguousDryColumns':len(connected),
            'boundsXZ':[min(xs),min(zs),max(xs),max(zs)],'oldContacts':ties,
            'existingRoadEdges':94,'interiorSignedEdges':lengths,'newBlocks':len(add),
            'nativeFootAffordances':habitat,'materials':dict(sorted(Counter(add.values()).items())),
            'oldVoxelChanges':0,'protectedAshLeeColumns':len(ash_lee),
            'defaultActive':False,'nativePlayTested':False}
    if refined:
        report['privateVisualRefinement']={'preservedSignedRoutes':True,'newSculptedBlocks':built,
                                           'draftSurfaceReplaced':dressed,
                                           'extendsOriginalFootprint':False}
    output.mkdir()
    with ZipFile(output/'Redmantle-Fan-Private.zip','x') as dest:
        zip_item(dest,REGION,raw)
        zip_item(dest,'Redmantle-Fan-Proof.json',json.dumps(report,indent=2).encode()+b'\n')
    with ZipFile(output/'Redmantle-Fan-Anvil-Audit.zip','x') as dest:
        zip_item(dest,REGION,raw)
        zip_item(dest,'geometry-receipt.json',json.dumps({
            'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(packets),
            'dry_blocks':len(cells),'regions':{REGION:{'chunks':len(packets),'dry_blocks':len(cells),
            'sha256':digest(raw)}}}).encode()+b'\n')
        zip_item(dest,'README.txt',b'Exact geometry only; not a save or runtime.')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','mask','quarry','output'):p.add_argument(n,type=Path)
    p.add_argument('--refined',action='store_true',help='separate OFF quench-revetment study')
    a=p.parse_args();build(a.base,a.mask,a.quarry,a.output,refined=a.refined)
