"""Stillwing Rimevault: Articuno's open procession and sheltered south gallery."""
from argparse import ArgumentParser
from collections import Counter,deque
from pathlib import Path
from zipfile import ZipFile
import json

from articuno_moraine_ecology import OLD,digest,OPTS
from zapdos_ecological_surface import need,records,payload,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from stillwing_thaw_ledger import graph, BIRD, OBS
from stillwing_court import PAD,LOOK,CROWN,PORTAL,OLD as OLD_WEST,LIP
from galespine_lee_spall import first_hit

PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
ORIGINAL='38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40'
REGION='region/r.-3.-1.mca'
WINDOW=(-1238,-536,-1129,-465)
EAST_EDGE=(-1159,116,-502)
ADJ=((1,0,0),(-1,0,0),(0,-1,0),(0,1,0),(0,0,-1),(0,0,1))
# Whole grounded snow mass north of the public court; behind relief the
# two shoulders leave separated true east procession open to daylight.
# (start X, end X, start Z, end Z, lower toe Y, local crown Y)
SHOULDERS=((-1179,-1175,-524,-514,113,121),(-1174,-1170,-525,-513,113,123),
 (-1169,-1165,-526,-513,114,125),(-1164,-1160,-527,-512,115,127),
 (-1159,-1155,-527,-513,114,127),(-1154,-1150,-525,-512,113,124),
 (-1149,-1145,-523,-512,112,121),(-1174,-1170,-491,-485,112,118),
 (-1169,-1166,-490,-483,113,121),(-1165,-1162,-490,-481,114,124),
 (-1161,-1158,-492,-480,115,126),(-1157,-1152,-491,-481,114,124),
 (-1151,-1147,-490,-483,113,120),(-1146,-1143,-489,-486,112,117))
# Rear crest of the existing Articuno, open below canopy normal. The five
# offsets are hand chosen to hold pale wings against deeper rose-blue
# cold stone which reads as frozen masonry, not an isolated mosaic.
COLD_HEADER=((-510,123),(-509,124),(-508,126),(-507,127),(-506,128),(-505,129),
  (-504,130),(-503,130),(-502,131),(-501,131),(-500,129),(-499,128),
  (-498,127),(-497,126),(-496,124),(-495,123),(-494,121))
# South deck with two full crossed rafters and a slight ridge/cold drip.
# X, northern lip z, southern lip z, ridge y, ridge z. The original deck
# and view remain open below a true overhang and out the low timber side.
GALLERY=((-1197,-500,-487,123,-493),(-1196,-499,-485,124,-493),
 (-1195,-499,-483,125,-492),(-1194,-499,-483,125,-492),
 (-1193,-499,-482,125,-492),(-1192,-499,-482,126,-492),
 (-1191,-499,-482,126,-492),(-1190,-499,-481,126,-491),
 (-1189,-499,-481,126,-491),(-1188,-498,-482,125,-491),
 (-1187,-498,-483,125,-492),(-1186,-497,-483,125,-491),
 (-1185,-497,-484,124,-491),(-1184,-496,-485,123,-491))

def xy(i):return -96+i%32,-32+i//32
def decode(i,p):return parse_chunk(payload(p),*xy(i),**OPTS)

def read(chunks,window=WINDOW):
    A,B,C,D=window;vox={}
    for i,p in chunks.items():
        cx,cz=xy(i)
        if 16*cx>C or 16*cx+15<A or 16*cz>D or 16*cz+15<B:continue
        for (x,y,z),m in decode(i,p).items():
            X,Z=16*cx+x,16*cz+z
            if A<=X<=C and B<=Z<=D:vox[X,y,Z]=m
    return vox

def sculpture(old,full=None,protected=None):
    points={};types={}
    full=old if full is None else full
    protected=graph(full) if protected is None else protected
    headroom={(x,y+o,z) for x,y,z in protected for o in (0,1,2)}
    def put(x,y,z,b,kind):
        p=x,y,z
        if p in old or p in headroom:return
        need(-1536<=x<-1024 and -512<=z<0,"Candidate crosses original native region")
        # Existing east alley remains free and traversable under the
        # rime-cut crest. No new protected wall or clearance conflict.
        if -1180<=x<=-1129 and -505<=z<=-499 and y<=122:return
        points[p]='minecraft:'+b;types[p]=kind
    for a,b,n,s,toe,crest in SHOULDERS:
        n=max(-512,n);s=max(-509,s)
        for x in range(a,b+1):
            p=n+(x-a)//3;q=s-(b-x)//3
            for z in range(p,q+1):
                h=toe+min(crest-toe,max(0,2*min(z-p,q-z)))
                # Distinct exposed faces; narrow snow drifts above old
                # glacial rock join through their actual slopes.
                for y in range(106,h+1):
                    if y==h:m='snow_block' if (x*3+z)%10>3 else 'calcite'
                    elif y>=h-4 and (x*2-z)%13<4:m='packed_ice' if y%3 else 'blue_ice'
                    else:m='tuff' if y>=h-5 else 'stone'
                    put(x,y,z,m,'frozen natural flanks')
    for z,crest in COLD_HEADER:
        for x in (-1161,-1160,-1159):
            top=crest-(x+1161)//2
            floor=123 if -508<=z<=-496 else 119
            for y in range(floor,top+1):
                m='snow_block' if y==top else ('tuff' if y==floor or x==-1159 else
                                                ('packed_ice' if y<top-3 or z%4==0 else 'blue_ice'))
                put(x,y,z,m,'framed ice rimevault')
    # Heavy jointed eave pockets attach to the existing side support
    # ledge; outer stone toes carry the south-facing wind-break.
    for x,z,h in ((-1196,-487,122),(-1195,-484,122),(-1191,-483,124),(-1188,-484,124),(-1185,-486,122),
                  (-1195,-500,121),(-1193,-500,123),(-1187,-499,122)):
        for a,b in ((0,0),(-1,0),(0,1)):
            for y in range(111,h+1):
                # Inner gallery supports only join above old circulation.
                if z<=-499 and y<121 and (x+a,-500+b) in {(p[0],p[2]) for p in old}:continue
                mat='andesite' if y<116 else ('dark_oak_planks' if y<123 else 'stripped_spruce_log')
                put(x+a,y,z+b,mat,'braced stone gallery foot')
    for x,z0,z1,ridge,r in GALLERY:
        for z in range(z0,z1+1):
            h=ridge-abs(z-r)//3
            m=('dark_oak_planks' if z in (z0,z1) or x in (-1197,-1193,-1189,-1185) else 'spruce_planks')
            put(x,h,z,m,'real two-pitch gallery roof')
            if x in (-1195,-1190,-1186) or z==r:
                put(x,h-1,z,'stripped_spruce_log','structural roof beam')
            if z in (z0+1,z1-1) and x%3!=0:
                put(x,h+1,z,'snow_block','southerly wind-packed snow')
            if z==z1 and x%4!=0:
                put(x,h-1,z,'dark_oak_planks' if x%4==1 else 'yellow_terracotta','sheltered timber fascia')
    # Long shallow heel at the downwind edge, not repeated furniture.
    for a,b,z,H in ((-1195,-1192,-483,119),(-1191,-1188,-482,120),(-1187,-1185,-483,118)):
        n=max(-512,n);s=max(-509,s)
        for x in range(a,b+1):
            for dz in (0,1,2):
                for y in range(109,H+1-dz):
                    put(x,y,z+dz,'tuff_bricks' if y>=116 else 'tuff','snow shelf gallery return')
    # The glacier frame and braced deck are not a mountaineering route.
    # If any new top would bridge directly from an old reachable stance,
    # plane that exposed lip below the original single-step clearance.
    # This affects only the added blocks at exact old/new seams.
    for _ in range(9):
        reachable=graph(full|points)
        extras=reachable.keys()-protected.keys()
        if not extras:break
        entries=set()
        for x,y,z in extras:
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                for dy in (-1,0,1):
                    if (x+dx,y+dy,z+dz) in protected and (x,y-1,z) in points:
                        entries.add((x,y-1,z))
        need(entries,'Unexplained accessible geometry beyond the sanctuary')
        for p in entries:
            del points[p];del types[p]
    need(graph(full|points)==protected,'Original protected dry graph not retained')
    roots={p for p in points if any((p[0]+a,p[1]+b,p[2]+c) in old for a,b,c in ADJ)}
    queue=deque(roots);seen=set(roots)
    while queue:
        x,y,z=queue.popleft()
        for a,b,c in ADJ:
            p=x+a,y+b,z+c
            if p not in seen and p in points:seen.add(p);queue.append(p)
    need(len(points.keys()-seen)<190,'Some roof and snow masses float')
    for p in points.keys()-seen:del points[p];del types[p]
    return points,dict(Counter(types.values())),len(roots)

def build(original,parent,out):
    need(tuple(digest(p.read_bytes()) for p in (original,parent))==(OLD,PARENT),'Wrong exact Stillwing court sources')
    with ZipFile(original) as o,ZipFile(parent) as a:
        raw=a.read(REGION);need(raw==o.read(REGION) and digest(raw)==ORIGINAL,'Canonical Stillwing native field differs')
        f=records(raw);world=read(f);limits=(-1536,-512,-1025,-1)
        old_local=read(f,limits);old_graph=graph(old_local);delta,families,roots=sculpture(world,old_local,old_graph)
        edits={}
        for (x,y,z),m in delta.items():edits.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]=m
        g=dict(f)
        for i,new in sorted(edits.items()):
            old=decode(i,f[i]) if i in f else {}
            need(old.keys().isdisjoint(new),'Earlier court voxel replaced')
            data=chunk_nbt(*xy(i),old|new,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(data,*xy(i),**OPTS)==old|new,'Native Stillwing readback changed')
            g[i]=encode(data)
        native=rebuild_region(raw,g)
        need(records(native)==g and read(g)==world|delta,'Exact native architecture readback changed')
        D,E=old_graph,graph(read(g,limits))
        need(D==E,'Original Stillwing reachable stances and distances changed')
        for x in range(-1178,-1173):
            for z in range(-504,-499):
                need(world[x,115,z]=='minecraft:polished_andesite' and all((x,y,z) not in world|delta for y in range(116,120)),
                     'Original Stillwing arrival reserve altered')
        for p,t in [(PAD,p) for p in BIRD]+[(feet,t) for feet,marks in OBS for t in marks]:
            eye=(p[0]+.5,p[1]+1.62,p[2]+.5)
            aim=tuple(q+.5 for q in t)
            need(first_hit(world,eye,aim)==first_hit(world|delta,eye,aim)==t,'Protected Articuno relief or windlip ray changed')
        r=json.loads(a.read('geometry-receipt.json'));mapping=r['regions']
        mapping[REGION]['sha256']=digest(native);mapping[REGION]['dry_blocks']+=len(delta);r['dry_blocks']+=len(delta)
        mapping[REGION]['chunks']+=len(g)-len(f);r['terrain_chunks']+=len(g)-len(f)
        proof={'parent':PARENT,'region':REGION,'oldNativeRegion':ORIGINAL,
              'nativeVoxelsAdded':len(delta),'rootedContacts':roots,'newAndChangedNativeChunks':len(edits),'newChunks':len(g)-len(f),
              'sameOldReachableFeetAndDistances':len(D),'groundedFamilies':families,
              'oldDryRoutes':{str(p):D[p] for p in (LOOK,CROWN,EAST_EDGE,PORTAL,LIP,OLD_WEST)},
              'canonicalSpawn':PAD,'yawDegrees':-90,'nativeClient':False,'runtimeEnabled':False,'visualApproval':False}
        r['composition']['stillwingRimevault']=proof
        with ZipFile(out,'x') as z:
            for n,v in sorted(mapping.items()):
                blob=native if n==REGION else a.read(n)
                need(digest(blob)==v['sha256'],'Other original regions changed')
                zip_item(z,n,blob)
            zip_item(z,'geometry-receipt.json',json.dumps(r,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Stillwing Rimevault native geometry-only candidate. Not a save or runtime build.\n')
    return {**proof,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
