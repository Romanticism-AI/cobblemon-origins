"""Optional Reedglass waterworks fragment, kept outside the gate and exact Flood Datum."""
import argparse
from collections import defaultdict,deque
import json
from pathlib import Path
from zipfile import ZipFile

from galespine_lee_spall import first_hit,records,payload
from offline_anvil import parse_chunk,SECTOR
from reedglass_sluice_l3 import CONTACT,CUES,DATUM_LAMP,JOIN,LOWER,PORTAL,ROAD,ROOMS,RETURN_LINE,SILL
from moraine_seam import cross
from rimefold_basin import digest,pinned,req,write_packets,zip_item

TEN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
REGION='region/r.3.1.mca'
WEST='region/r.2.1.mca'
SOURCE='188f4098da64e4dc6a454bcba74eafb11843b7b2124c96d6ea1fa84f88c2287a'
WEST_SHA='4a8fa305426aff7f5f7580cbfe37c52429b77a8163e1a7a29ee72446e782176f'
# Downstream heel follows the dry hollow. Its damaged cut and offset step
# are parallel to, rather than across, the original approach foundation.
SHOES=((1553,678,63,72),(1553,679,63,74),(1553,680,63,74),(1553,681,62,73),
       (1553,682,62,72),(1553,683,62,71),(1553,684,62,71),
       (1554,680,63,72),(1554,681,62,71),(1554,682,62,71),
       (1554,683,62,70),(1555,682,62,70),(1555,683,62,70))
TIMBER={(1553,74,679):'dark_oak_planks',(1553,74,680):'copper_block',
        (1553,73,681):'dark_oak_planks',(1554,72,680):'dark_oak_planks',
        (1554,71,681):'dark_oak_planks',(1554,70,682):'clay',
        (1554,70,683):'clay'}
CLEAT=(1553,74,680)
SHOE_CAP=(1554,72,680)
CASES=(
 ('freight-road',ROAD,(1541.5,66.62,672.5)),
 ('approach-slope',(1561,67,672),(1549.5,70.9,677.5)),
)
ADJ=((0,-1,0),(0,1,0),(-1,0,0),(1,0,0),(0,0,-1),(0,0,1))


def read(raw,rx):
    packets=records(raw);blocks={}
    for i,p in packets.items():
        cx,cz=rx*32+i%32,32+i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz).items():
            blocks[cx*16+x,y,16*cz+z]=m.removeprefix('minecraft:')
    return packets,blocks


def graph(b,start):
    floors=defaultdict(list)
    for x,y,z in b:
        if (x,y+1,z) not in b and (x,y+2,z) not in b:floors[x,z].append(y+1)
    seen={start:0};q=deque([start])
    while q:
        x,y,z=q.popleft()
        for a,c in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in floors[a,c]:
                p=a,h,c
                if p in seen or abs(h-y)>1 or (h>y and (x,y+2,z) in b) or (h<y and (a,h+2,c) in b):
                    continue
                seen[p]=seen[x,y,z]+1;q.append(p)
    return seen


def design(old):
    add={}
    for x,z,base,cap in SHOES:
        for y in range(base,cap+1):
            p=x,y,z
            mat='tuff' if y<69 else 'deepslate_bricks'
            if y==cap:mat='polished_tuff' if z<=681 else 'smooth_basalt'
            elif y==cap-2 and x>1553:mat='clay'
            add[p]=TIMBER.get(p,mat)
    req(TIMBER.keys()<=add.keys() and not {p[::2] for p in old}&{p[::2] for p in add} and
         all(x//512==3 and z//512==1 for x,_,z in add),'Scour Shoe crosses old columns or region line')
    def neighbors(p):return [tuple(a+b for a,b in zip(p,d)) for d in ADJ]
    bolts={p for p in add if any(n in old for n in neighbors(p))}
    seen=set(bolts);q=deque(bolts)
    while q:
        for n in neighbors(q.popleft()):
            if n in add and n not in seen:seen.add(n);q.append(n)
    req(seen==add.keys() and len(bolts)>=12,'Scour Shoe does not attach to surviving wall')
    b=old|add
    route={(x,y,z) for d in (SILL,LOWER) for (x,z),y in cross(d).items()}|set(RETURN_LINE)|{ROAD,CONTACT,JOIN,PORTAL}
    req(all((x,y-1,z) in b and (x,y,z) not in b and (x,y+1,z) not in b and b.get((x,y+2,z))==old.get((x,y+2,z))
            for x,y,z in route),'Existing dungeon tread, aperture or headroom changed')
    base=graph(old,ROAD)
    req(base==graph(b,ROAD) and route<=base.keys() and all(row['stand'] in base for row in ROOMS.values()),
        'Exact original approach, rooms, or return reachability changed')
    hit=lambda blocks,e,p:first_hit(blocks,e,tuple(v+.5 for v in p))
    eye=lambda p:(p[0]+.5,p[1]+1.62,p[2]+.5)
    datum_target=(1551.5,72.8,670.5)
    req(old[DATUM_LAMP]==b[DATUM_LAMP]=='sea_lantern'
        and all(first_hit(old,eye(f),datum_target)==first_hit(b,eye(f),datum_target)==DATUM_LAMP for f in (ROAD,CONTACT)),
        'Solved Flood Datum sightline changed')
    req(hit(old,eye(ROAD),DATUM_LAMP)==hit(b,eye(ROAD),DATUM_LAMP)==(1552,71,670),
        'Baseline occlusion on the low road must not be silently removed')
    req(all(hit(old,e,t)==hit(b,e,t)==t and b[t]=='sea_lantern' for _,e,t in CUES),'Old internal route wayfinding changed')
    views={}
    for name,feet,aim in CASES:
        req(feet in base and all((feet[0],feet[1]+i,feet[2]) not in b for i in range(3)),'Unsigned eye position')
        e=eye(feet)
        visible={label:p for label,p in (('copper shoe',CLEAT),('timber cradle',SHOE_CAP)) if hit(b,e,p)==p}
        views[name]={'feet':feet,'eyes':e,'aim':aim,'datumFirstHit':DATUM_LAMP,'datumAim':datum_target,'newWitnesses':visible}
    req({'copper shoe','timber cradle'}<=views['approach-slope']['newWitnesses'].keys(),f'Scour Shoe not readable from near contact: {views}')
    req(all(hit(old,eye(f),p)!=p for _,f,_ in CASES for p in (CLEAT,SHOE_CAP)),'Candidate exists in baseline')
    return add,views,len(base),len(route),len(bolts)


def build(host,out):
    pinned(host.read_bytes(),TEN)
    with ZipFile(host) as z:
        src=pinned(z.read(REGION),SOURCE);west=pinned(z.read(WEST),WEST_SHA)
    packets,east=read(src,3);_,interior=read(west,2)
    add,eyes,reachable,route,docks=design(east|interior)
    raw,ch=write_packets(src,packets,add)
    encoded,decoded=read(raw,3)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in add}
    req(encoded.keys()==packets.keys() and ch==len(touched) and decoded==east|add and
        raw[SECTOR:2*SECTOR]==src[SECTOR:2*SECTOR] and
        all(v==encoded[k] for k,v in packets.items() if k not in touched),'Unsigned Anvil data changed')
    proof={'schema':'origins/private-reedglass-scour-shoe/1','source':TEN,'sourceRegion':SOURCE,'candidateRegion':digest(raw),
       'region':REGION,'pristineAdjoiningRegion':{WEST:WEST_SHA},'newBlocks':len(add),'newColumns':len(SHOES),
       'oldPacketsByteIdentical':len(packets)-ch,'bankContacts':docks,'unchangedWalkDistances':reachable,
       'signedExistingTreadCells':route,'oldVoxelsChanged':0,'actualEyes':eyes,
       'nativeGameVerified':False,'controlsOrFlowAdded':False,'deployed':False}
    out.mkdir()
    with ZipFile(out/'Reedglass-Scour-Shoe-Private.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'Reedglass-Scour-Shoe-Proof.json',json.dumps(proof,indent=2).encode()+b'\n')
    with ZipFile(out/'Reedglass-Scour-Shoe-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1',
           'terrain_chunks':len(encoded),'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(encoded),
           'dry_blocks':len(decoded),'sha256':digest(raw)}}}).encode())
        zip_item(z,'README.txt',b'Candidate exterior terrain-only, no runtime authority or water.')
    print(json.dumps(proof,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('host','out'):p.add_argument(arg,type=Path)
    a=p.parse_args();build(a.host,a.out)
