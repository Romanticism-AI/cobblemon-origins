"""Private Stillwing lookout ice-depth witness, not a new route or an active feature."""
import argparse
from collections import defaultdict,deque
import json
from pathlib import Path
from zipfile import ZipFile

from articuno.stillwing_windlip import BIRD, OBS
from galespine_lee_spall import first_hit, records, payload
from offline_anvil import parse_chunk, SECTOR
from rimefold_basin import digest, pinned, req, write_packets, zip_item
from stillwing_court import CROWN,LIP,LOOK,OLD,PAD,PORTAL

TEN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
REGION='region/r.-3.-1.mca'
SOURCE='54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71'
# East of the original sheltered observation deck. Each irregular cap
# shadows two visible strata; a high return rub rail evades the path.
PROFILE=(
 (-1185,-486,110,119),(-1185,-485,110,120),(-1185,-484,110,119),
 (-1184,-486,110,119),(-1184,-485,110,120),(-1184,-484,110,119),
 (-1183,-486,110,118),(-1183,-485,110,119),(-1183,-484,110,118),
 (-1182,-485,110,118),(-1182,-484,110,117),
 (-1184,-483,110,118),(-1183,-483,110,118),
)
LOW=(-1185,116,-485)
HIGH=(-1185,118,-485)
CAMERAS=(
 ('arrival-articuno',PAD,(-1161.5,117.62,-501.5)),
 ('south-lookout',LOOK,(-1183.5,117.75,-483.9)),
)
ADJ=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))

def read(raw):
    native=records(raw);b={}
    for k,p in native.items():
        cx,cz=-96+k%32,-32+k//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,persistent_spruce=True).items():
            b[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return native,b


def graph(blocks):
    floor=defaultdict(list)
    for x,y,z in blocks:
        if (x,y+1,z) not in blocks and (x,y+2,z) not in blocks:floor[x,z].append(y+1)
    d={PAD:0};q=deque([PAD])
    while q:
        x,y,z=q.popleft()
        for a,c in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for b in floor[a,c]:
                p=a,b,c
                if p in d or abs(b-y)>1 or (b>y and (x,y+2,z) in blocks) or (b<y and (a,b+2,c) in blocks):continue
                d[p]=d[x,y,z]+1;q.append(p)
    return d


def sculpt(old):
    add={}
    for x,z,b,t in PROFILE:
        for y in range(b,t+1):
            p=x,y,z
            if y==t:mat='snow_block'
            elif y==117 and z<=-485:mat='calcite'
            elif y==118 and (z<=-485 or x==-1184):mat='blue_ice'
            elif y==116 and (z>=-485 or x==-1184):mat='packed_ice'
            else:mat='tuff' if y>=114 else 'stone'
            add[p]=mat
    req(not {p[::2] for p in old}&{p[::2] for p in add},'Ice-depth witness overlaps an older court column')
    def sides(p):return [tuple(a+b for a,b in zip(p,d)) for d in ADJ]
    dock={p for p in add if any(n in old for n in sides(p))}
    reached=set(dock);todo=deque(dock)
    while todo:
        for n in sides(todo.popleft()):
            if n in add and n not in reached:reached.add(n);todo.append(n)
    req(len(dock)>=12 and len(reached)==len(add),'Ice-depth gauge not physically anchored to original lookout bank')
    final=old|add
    base=graph(old)
    req(base==graph(final) and all(p in base for p in (PAD,LOOK,CROWN,PORTAL,OLD,LIP)),
        'Changed original walkable feet, route distances, or dry field access')
    for x in range(-1178,-1173):
        for z in range(-504,-499):
            req(final[x,115,z]=='polished_andesite' and all((x,y,z) not in final for y in range(116,120)),
                'Stillwing pad or headroom changed')
    def eye(p):return (p[0]+.5,p[1]+1.62,p[2]+.5)
    def look(b,p,t):return first_hit(b,eye(p),tuple(v+.5 for v in t))
    expected=[(PAD,t) for t in BIRD]+[(f,t) for f,ts in OBS for t in ts]
    req(all(look(old,f,t)==t and look(final,f,t)==t for f,t in expected),'Original Articuno altar or Windlip ray blocked')
    views={}
    markers={key:p for key,p in (('upper blue ice',HIGH),('lower packed ice',LOW))}
    for name,p,aim in CAMERAS:
        req(p in base and all((p[0],p[1]+n,p[2]) not in final for n in range(3)),'Camera outside signed geometry')
        views[name]={'feet':p,'eye':eye(p),'aim':aim,'readable':{n:v for n,v in markers.items() if look(final,p,v)==v}}
    req(set(views['south-lookout']['readable'])==set(markers) and not views['arrival-articuno']['readable'],
        f'Lookout must show both layers without pulling attention off original arrival: {views}')
    req(all(look(old,LOOK,t)!=t for t in markers.values()),'The exact old lookout already has the ice bands')
    return add,views,len(dock),len(base)


def build(host,out):
    pinned(host.read_bytes(),TEN)
    with ZipFile(host) as z:original=pinned(z.read(REGION),SOURCE)
    old_packets,old=read(original)
    add,eyes,contacts,feet=sculpt(old)
    packed,changes=write_packets(original,old_packets,add)
    new_packets,world=read(packed)
    touched={((x//16)%32)+32*((z//16)%32) for x,_,z in add}
    req(set(new_packets)==set(old_packets) and world==old|add and len(touched)==changes and
        original[SECTOR:2*SECTOR]==packed[SECTOR:2*SECTOR] and
        all(v==new_packets[k] for k,v in old_packets.items() if k not in touched),'Unsigned native geometry changed')
    proof={'schema':'origins/private-stillwing-thaw-ledger/1','source':TEN,'sourceRegion':SOURCE,'candidateRegion':digest(packed),
           'region':REGION,'newColumns':len(PROFILE),'newVoxels':len(add),'bankContacts':contacts,
           'allOldFeetAndDistancesUnchanged':feet,'oldChunksUnmodified':len(old_packets)-changes,'camera':eyes,
           'originalArticunoAndWindlipPreserved':True,'mobsResourcesOrProgression':False,'active':False,'nativeGameplayVerified':False}
    out.mkdir()
    with ZipFile(out/'Stillwing-Thaw-Ledger-Private.zip','x') as z:
        zip_item(z,REGION,packed);zip_item(z,'Stillwing-Thaw-Ledger-Proof.json',json.dumps(proof,indent=2).encode()+b'\n')
    with ZipFile(out/'Stillwing-Thaw-Ledger-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,packed);zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1',
           'terrain_chunks':len(new_packets),'dry_blocks':len(world),'regions':{REGION:{'chunks':len(new_packets),
            'dry_blocks':len(world),'sha256':digest(packed)}}}).encode())
        zip_item(z,'README.txt',b'Private dry ice-depth lookout mark only. No world metadata or runtime.')
    print(json.dumps(proof,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('host','out'):p.add_argument(arg,type=Path)
    a=p.parse_args();build(a.host,a.out)
