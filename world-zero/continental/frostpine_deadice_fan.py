"""Articuno private terrain: the southern Frostpine outwash continues downstream."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from gzip import decompress
from hashlib import sha256
import json
from math import dist, exp, floor, hypot, sin
from pathlib import Path
import sys
from zipfile import ZipFile
import zlib

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform')]
from build_exploration_save import zip_item
from galespine_lee_spall import records, payload, chunk_key, HOSTED
from offline_anvil import chunk_nbt, parse_chunk, SECTOR
from sparse_world import parse_masks
from frostpine_woodland import trace

MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
WOOD='1c78599c0249f8d76fae315bb82053f6d9a7a07ed1f552cfb08e5cf2074eb4a3'
WORLD='ORIGINS-Private-Rehearsal'
REGION='region/r.-3.-1.mca'
PROFILE=[(-323,-1292,-1271),(-320,-1303,-1263),(-311,-1321,-1254),(-301,-1343,-1240),
         (-291,-1350,-1234),(-278,-1368,-1235),(-265,-1369,-1245),(-255,-1360,-1237),
         (-243,-1347,-1234),(-229,-1345,-1243),(-219,-1324,-1262),(-209,-1314,-1277),
         (-203,-1304,-1288),(-198,-1301,-1295)]
A=(-1292,96,-323)
B=(-1271,98,-323)
OBS=(-1326,106,-267)
OLD_OUTWASH=(-1285,97,-340)
WEST=[A,(-1292,96,-314),(-1300,97,-304),(-1313,99,-292),(-1323,102,-283),
      (-1328,104,-274),OBS]
EAST=[B,(-1271,98,-313),(-1272,96,-303),(-1274,94,-291),(-1278,93,-281),
      (-1287,92,-268),(-1294,93,-258),(-1304,94,-250),(-1318,97,-252),
      (-1325,100,-259),(-1326,102,-262),OBS]
# Groves by age and ground stability. The active wash and cliff face remain bare.
GROVES=(
 ('mature cold-bank',[(-1310,-311,10),(-1318,-304,14),(-1325,-298,11),(-1334,-294,15),
                      (-1330,-289,14),(-1342,-281,12),(-1349,-277,15),(-1344,-269,12),
                      (-1358,-269,10),(-1355,-260,14),(-1347,-257,12),(-1336,-249,12),
                      (-1335,-280,10),(-1356,-281,10),(-1330,-244,9)]),
 ('mixed sheltered toe',[(-1263,-306,9),(-1254,-299,13),(-1246,-291,10),(-1252,-283,12),
                         (-1261,-280,10),(-1251,-274,9),(-1265,-272,8),(-1264,-261,7),
                         (-1253,-259,11),(-1253,-248,8),(-1245,-246,10),(-1264,-243,10),
                         (-1261,-234,8),(-1274,-233,9),(-1284,-222,8),(-1279,-227,10)]),
 ('young outlet islands',[(-1324,-246,6),(-1318,-239,6),(-1327,-236,7),(-1317,-232,8),
                         (-1308,-230,6),(-1312,-219,6),(-1305,-215,5),(-1289,-214,5),
                         (-1286,-220,7),(-1291,-205,5),(-1300,-209,6),(-1308,-221,4)]),
)
FAN=[(-323,-1284),(-304,-1284),(-287,-1295),(-269,-1307),(-250,-1309),
     (-233,-1296),(-218,-1290),(-198,-1298)]


def need(ok,why):
    if not ok:raise ValueError(why)


def digest(b):return sha256(b).hexdigest()


def pinned(path,sha):
    b=path.read_bytes()
    need(digest(b)==sha,'source digest differs: '+path.name)
    return b


def profile(z,controls):
    for (a,*l),(b,*r) in zip(controls,controls[1:]):
        if a<=z<=b:
            return tuple(u+(v-u)*(z-a)/(b-a) for u,v in zip(l,r))
    raise ValueError(z)


def in_mask(mask,x,z):
    return bool(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)))


def read_region(raw,*,spruce=False):
    packets=records(raw)
    cells={}
    for key,packet in packets.items():
        cx,cz=-96+key%32,-32+key//32
        b=parse_chunk(payload(packet),cx,cz,persistent_spruce=spruce)
        for (x,y,z),m in b.items():
            cells[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,cells


def sculpture(old,mask):
    tops={}
    for x,y,z in old:tops[x,z]=max(y,tops.get((x,z),-64))
    entries=[trace(p) for p in (WEST,EAST)]
    route={}
    grading={}
    for path in entries:
        for x,z,h in path:
            need(route.setdefault((x,z),h)==h,'inconsistent authored trail merge')
            for a in range(-7,8):
                for b in range(-7,8):
                    d=hypot(a,b)
                    if d<=7:
                        grading[x+a,z+b]=min((d,h),grading.get((x+a,z+b),(999,0)))
    b={}; floor_y={}; wash={}
    for z in range(PROFILE[0][0],PROFILE[-1][0]+1):
        l,r=(round(n) for n in profile(z,PROFILE))
        axis=profile(z,FAN)[0]
        for x in range(l,r+1):
            if (x,z) in tops:continue
            need(in_mask(mask,x,z),'Articuno mask overflow')
            base=96.5-(z+323)*.135
            # One inherited asymmetric moraine. A second muted bank shelters
            # younger growth. Their inclinations run downstream, not in concentric rings.
            western=28*exp(-((x-(-1315-(z+323)*.24))/22)**2-((z+272)/44)**2)
            eastern=15*exp(-((x-(-1251-(z+280)*.31))/22)**2-((z+264)/51)**2)
            gutter=abs(x-axis)
            dry_wash=gutter<3.6+1.1*sin(z/9) and z>=-319
            land=base+western+eastern-4.7*exp(-(gutter/6.2)**2)+1.45*sin(x*.139+z*.051)
            if z<=-313:
                anchor=tops.get((min(-1269,max(-1292,x)),-323),96)+1
                t=min(1,(z+323)/10)
                land=anchor*(1-t)+land*t
            d,h=grading.get((x,z),(999,0))
            weights=max(0.,min(1.,(d-1.9)/5.1))
            land=round(land*weights+h*(1-weights))
            frost=land>=104 and x<-1324 and sin(.27*x+.068*z)>.34
            # Subtle material changes by depositional band, not random dots.
            silty=sin(.081*x+.163*z)>.22
            mat=('andesite' if d<1 else 'tuff') if d<2 else (
                ('calcite' if silty else 'polished_andesite') if dry_wash else
                'snow_block' if frost else 'tuff' if silty else 'andesite')
            floor_y[x,z]=land
            wash[x,z]=dry_wash
            thickness=6 if land>=104 else 4
            for y in range(land-thickness,land):
                b[x,y,z]=mat if y==land-1 else 'tuff' if y>=land-3 else 'stone'
    # A glacier-dropped calcite lens lies across the incline, not inside the trail.
    erratic={}
    for x,z,cap in [(-1321,-267,1),(-1320,-267,3),(-1319,-267,4),(-1318,-267,3),
                    (-1321,-268,2),(-1320,-268,4),(-1319,-268,5),(-1318,-268,3),
                    (-1320,-269,3),(-1319,-269,3),(-1318,-269,2),(-1318,-270,1)]:
        need(grading.get((x,z),(999,0))[0]>3,'erratic touches trail')
        y=floor_y[x,z]
        for j in range(cap):
            erratic[x,y+j,z]='calcite' if j>=cap-2 else 'andesite'
    b.update(erratic)
    stats=Counter()
    for cohort,trees in GROVES:
        for seq,(x,z,h) in enumerate(trees):
            if ((x,z) not in floor_y or grading.get((x,z),(999,0))[0]<=3.1
                    or wash[x,z] or any((x,i,z) in b for i in range(floor_y[x,z],floor_y[x,z]+h))):
                continue
            y=floor_y[x,z]
            stats[cohort]+=1
            for j in range(h):b[x,y+j,z]='spruce_log'
            for j in range(max(3,h//2),h+2):
                radius=(3 if h>=10 else 2) if j in (h//2,h//2+2,h-3) else 2 if j<h-1 else 1 if j<h+1 else 0
                for dx in range(-radius,radius+1):
                    for dz in range(-radius,radius+1):
                        u,v=x+dx,z+dz
                        if (u,v) not in floor_y or abs(dx)+abs(dz)>radius+1 or y+j<floor_y[u,v]+3:continue
                        if abs(dx)==radius and abs(dz) and (seq+dx+dz+j)%5==0:continue
                        b.setdefault((u,y+j,v),'spruce_leaves')
    return b, floor_y,route,entries,erratic,dict(stats)


def walk(blocks,start,scope):
    sols=defaultdict(set)
    for x,y,z in blocks:
        if (x,z) in scope and blocks[x,y,z]!='spruce_leaves' and all((x,y+k,z) not in blocks for k in (1,2)):
            sols[x,z].add(y+1)
    need(start[1] in sols[start[0],start[2]],'not a standable start')
    costs={start:0}
    q=deque([start])
    while q:
        x,y,z=p=q.popleft()
        for u,v in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            for h in sols[u,v]:
                k=u,h,v
                if k in costs or abs(h-y)>1:continue
                if h>y and (x,y+2,z) in blocks or h<y and (u,h+2,v) in blocks:continue
                costs[k]=costs[p]+1;q.append(k)
    return costs


def visual(blocks,erratic):
    eye=(OBS[0]+.5,OBS[1]+1.62,OBS[2]+.5)
    def first_hit(target):
        n=max(1,int(dist(eye,target)*40))
        for i in range(1,n+1):
            p=tuple(floor(a+(b-a)*i/n) for a,b in zip(eye,target))
            if p in blocks:return p
    for p,m in sorted(erratic.items(),key=lambda e:(abs(e[0][1]+.5-eye[1]),e[0])):
        target=tuple(u+.5 for u in p)
        h=first_hit(target)
        opposite=tuple(2*a-b for a,b in zip(eye,target))
        if m=='calcite' and h==p and first_hit(opposite)!=p:
            return {'eye':eye,'firstHit':p,'lookAwayRejected':True,'meters':round(dist(eye,target),2)}
    raise ValueError('No real first eye hit to the calcite erratic')


def write_packets(base,old_packets,new_cells):
    grouped=defaultdict(dict)
    for (x,y,z),m in new_cells.items():
        grouped[x//16,z//16][x%16,y,z%16]='minecraft:'+m
    packets=dict(old_packets)
    for (cx,cz),added in grouped.items():
        key=chunk_key(cx,cz)
        before=parse_chunk(payload(old_packets[key]),cx,cz) if key in old_packets else {}
        if key in old_packets:
            # Verify old packets used the ordinary exact writer, not a chunk
            # that silently loses state properties, entities or lighting.
            need(chunk_nbt(cx,cz,before)==payload(old_packets[key]),'unsupported old chunk metadata/state')
        need(not before.keys()&added.keys(),'original native voxel replaced')
        raw=chunk_nbt(cx,cz,before|added,persistent_spruce=True)
        data=zlib.compress(raw,9)
        blob=(len(data)+1).to_bytes(4,'big')+b'\x02'+data
        packets[key]=blob+bytes((-len(blob))%SECTOR)
    header=bytearray(SECTOR);sector=2;stream=[]
    for i,packet in sorted(packets.items()):
        n=len(packet)//SECTOR
        need(n<256,'oversized Anvil packet')
        header[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n])
        stream.append(packet);sector+=n
    return bytes(header)+base[SECTOR:2*SECTOR]+b''.join(stream),len(grouped)


def render(old,new,ground,polylines,look):
    # Exact top voxels; out-of-game plan, no simulated screenshot.
    pigment={'spruce_leaves':'#304839','spruce_log':'#635342','calcite':'#ddd9ce','tuff':'#777b6c',
             'stone':'#777c83','andesite':'#919796','polished_andesite':'#abb4bb',
             'snow_block':'#ebf6f7','stripped_spruce_log':'#8d7959','packed_ice':'#9dd3e7'}
    top={}
    for (x,y,z),m in (old|new).items():
        if not (-1380<=x<=-1205 and -370<=z<=-195):continue
        if y>top.get((x,z),(-65,''))[0]:top[x,z]=(y,m)
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="930" viewBox="0 0 176 186">',
         '<rect width="176" height="186" fill="#20262c"/>']
    for (x,z),(y,m) in sorted(top.items()):
        svg.append(f'<rect x="{x+1380}" y="{z+370}" width="1" height="1" fill="{pigment.get(m,"#504c48")}"/>')
    for path in polylines:
        pts=' '.join(f'{x+1380+.5},{z+370+.5}' for x,z,_ in path)
        svg.append(f'<polyline points="{pts}" fill="none" stroke="#e5a05d" stroke-width="0.38" opacity=".85"/>')
    x,_,z=OBS;u,_,v=look
    svg.append(f'<path d="M{x+1380+.5},{z+370+.5} L{u+1380+.5},{v+370+.5}" stroke="#ece6c3" stroke-width=".65"/>')
    svg.append('<text x="4" y="182" fill="#f5f0df" font-size="4">FROSTPINE OUTWASH FAN · VOXEL PLAN / OPTIONAL FOOT ROUTES</text></svg>')
    return ''.join(svg)


def build(hosted,mask_file,wood_proof,out):
    source=pinned(hosted,HOSTED)
    woods=json.loads(pinned(wood_proof,WOOD))
    need(tuple(woods['waypoints']['Outwash Shelf'])==OLD_OUTWASH,'old woodland waypoint mismatch')
    mask=parse_masks(json.loads(decompress(pinned(mask_file,MASK))))['articuno']
    with ZipFile(hosted) as z:base=z.read(WORLD+'/'+REGION)
    packets,old=read_region(base)
    new,ground,route,entries,erratic,groves=sculpture(old,mask)
    old_xz={(x,z) for x,y,z in old}
    need(not old_xz&ground.keys(),'canonical columns touched')
    need({(x,z) for x,y,z in new}==ground.keys(),'ornament escaped authored outline')
    need(len(new)<160000 and 7500<len(ground)<15000,'bounded irregular field exceeded the approved scale')
    need(all(groves.get(k,0)>=7 for k,_ in GROVES),'canopy cohort thinned below authoring intent')
    all_=old|new
    old_scope={(x,z) for x,z in old_xz if -1450<=x<=-1140 and -480<=z<=-323}
    old_walk=walk(old,OLD_OUTWASH,old_scope)
    walk_new=walk(all_,OLD_OUTWASH,old_scope|ground.keys())
    need(all(p in walk_new and walk_new[p]<=d for p,d in old_walk.items()),
         'pre-existing Frostpine stances and crossings not preserved')
    lengths=[]
    for path in entries:
        points=[(x,h,z) for x,z,h in path]
        need(points[0] in old_walk and all(p in walk_new for p in points),'new trail missed source or first-person stance')
        need(all(all_.get((x,h-1,z)) not in (None,'spruce_leaves') and all((x,h+k,z) not in all_ for k in range(3))
                 for x,h,z in points),'new route headroom obstructed')
        for p,q in zip(points,points[1:]):
            need(abs(p[0]-q[0])+abs(p[2]-q[2])==1 and abs(p[1]-q[1])<=1,'new route does not preserve walking geometry')
            need((q[0],min(p[1],q[1])+2,q[2]) not in all_ and
                 (p[0],min(p[1],q[1])+2,p[2]) not in all_,'new route step occluded')
        lengths.append(len(points)-1)
    sight=visual(all_,erratic)
    raw,touched=write_packets(base,packets,new)
    final_packets,roundtrip=read_region(raw,spruce=True)
    need(roundtrip==all_ and raw[SECTOR:2*SECTOR]==base[SECTOR:2*SECTOR],
         'changed or omitted exact Anvil state')
    untouched=sum(final_packets[k]==v for k,v in packets.items())
    need(len(final_packets)-untouched==touched,'Anvil packet locality failed')
    limits=(min(x for x,z in ground),min(z for x,z in ground),
            max(x for x,z in ground),max(z for x,z in ground))
    material=dict(Counter(new.values()))
    report={'schema':'origins/private-frostpine-deadice-fan/1','sourceHostedSha256':digest(source),
            'sourceRegionSha256':digest(base),'candidateRegionSha256':digest(raw),
            'region':REGION,'sourceWoodlandProofSha256':WOOD,'sourceArticunoMaskSha256':MASK,
            'nativeNbtReadback':True,'officialMinecraftReadback':False,'existingPacketsUnchanged':untouched,
            'newChunks':len(final_packets)-len(packets),'writtenChunks':touched,
            'totalRegionChunks':len(final_packets),'regionNonAir':len(roundtrip),
            'addedColumns':len(ground),'footprint':limits,'articunoHostedColumnsBefore':181993,
            'articunoColumnsWithCandidate':181993+len(ground),
            'addedBlocks':len(new),'materials':material,'removedOrReplacedBlocks':0,
            'newSquareKilometersIfOneBlockIsOneMeter':len(ground)/1_000_000,
            'newGroveCohorts':groves,'leafState':'persistent=true,waterlogged=false,distance=7',
            'oldSignedWaypoint':OLD_OUTWASH,'oldReachableStancesPreserved':len(old_walk),
            'sameHeightOldContacts':[A,B],'outlook':OBS,'chartedTrailLengthsToOutlook':lengths,
            'walkableInBothDirections':True,'eyeRay':sight,'sourceRuntimeChanged':False,
            'gameplayServerStarted':False,'spawnOrLootAdded':False}
    out.mkdir(exist_ok=False)
    with ZipFile(out/'Frostpine-Deadice-Fan-Private.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'Frostpine-Deadice-Fan-Verification.json',(json.dumps(report,indent=2)+'\n').encode())
    # The exact official validation tool can parse this local Anvil payload
    # later; this archive does not falsely mark the official audit completed.
    with ZipFile(out/'Frostpine-Deadice-Fan-Anvil-Audit-Input.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'README.txt',b'One complete region of the private Articuno candidate only.\n')
        audit={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(final_packets),
               'dry_blocks':len(roundtrip),'regions':{REGION:{'chunks':len(final_packets),
                   'dry_blocks':len(roundtrip),'sha256':digest(raw)}}}
        zip_item(z,'geometry-receipt.json',(json.dumps(audit,indent=2)+'\n').encode())
    (out/'Frostpine-Deadice-Fan-Plan.svg').write_text(render(old,new,ground,entries,sight['firstHit']))
    (out/'Frostpine-Deadice-Fan-Verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('hosted','mask','woodland_proof','output'):
        p.add_argument(k,type=Path)
    a=p.parse_args()
    build(a.hosted,a.mask,a.woodland_proof,a.output)
