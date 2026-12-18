"""Private Emberwell dry spillway masonry against unchanged exact Cistern Outwash."""
import argparse
from collections import defaultdict, deque
import json
from pathlib import Path
from zipfile import ZipFile

from emberwell_court import PAD,WELL,ENTRY,SIDE,OLD
from emberwell_overflow import REGION,WEST,EAST,read
from galespine_lee_spall import first_hit,walk
from moltres.emberwell_firecrest import VIEWS,OBSERVERS
from offline_anvil import SECTOR
from rimefold_basin import pinned,req,write_packets,zip_item,digest

TEN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
SOURCE='7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'
# A tapering outboard cheek takes the brunt of overflow. The low lip forks
# away from the original western road; neither visual side is a new route.
PROFILE=(
 (-907,684,99,105),(-907,685,98,105),(-907,686,98,104),
 (-907,687,98,104),(-907,688,98,105),(-907,689,98,104),
 (-907,690,98,104),(-907,691,97,104),(-907,692,97,104),(-907,693,97,103),
 (-908,686,98,103),(-908,687,98,103),(-908,688,98,102),
 (-908,689,97,101),(-908,690,97,101),(-908,691,97,101),(-908,692,97,102),
 (-909,687,97,102),(-909,688,97,102),(-909,689,97,100),(-909,690,97,100),
 (-909,691,97,100),(-910,688,97,100),(-910,689,97,99),
)
TEETH={(-907,105,684),(-907,104,688),(-907,103,690),(-908,102,692)}
FACES={'copper inlet':(-907,105,684),'quarry check':(-907,105,688),'drain seam':(-907,103,690)}
CAMERAS=(
 ('arrival-firecrest',PAD,(-895.5,105.62,691.5)),
 ('cistern-west-turn',(-905,104,679),(-907.5,103.8,688.5)),
)
ADJ=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))


def exact_walk(blocks):
    floors=defaultdict(list)
    for x,y,z in blocks:
        if (x,y+1,z) not in blocks and (x,y+2,z) not in blocks:
            floors[x,z].append(y+1)
    dist={PAD:0};q=deque([PAD])
    while q:
        x,y,z=q.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in floors[u,v]:
                p=u,h,v
                if p in dist or abs(h-y)>1 or (h>y and (x,y+2,z) in blocks) or (h<y and (u,h+2,v) in blocks):continue
                dist[p]=dist[x,y,z]+1;q.append(p)
    return dist


def sculpt(old):
    add={}
    for x,z,root,cap in PROFILE:
        for y in range(root,cap+1):
            p=x,y,z
            if p in TEETH:mat='copper_block'
            elif y==cap:mat='polished_tuff' if z in (684,687,688,692) else 'smooth_basalt'
            elif y>=cap-2:mat='smooth_basalt' if (x+z)%3 else 'tuff'
            else:mat='basalt' if x>=-908 else 'terracotta'
            add[p]=mat
    req(not {p[::2] for p in add}&{p[::2] for p in old},'Spillway cannot occupy an old column')
    def faces(p):return [tuple(a+b for a,b in zip(p,d)) for d in ADJ]
    dock={p for p in add if any(n in old for n in faces(p))}
    reached=set(dock);q=deque(dock)
    while q:
        for n in faces(q.popleft()):
            if n in add and n not in reached:
                reached.add(n);q.append(n)
    req(len(dock)>=12 and len(reached)==len(add),'Spillway at its actual bank must be structurally contiguous')
    final=old|add
    stable=exact_walk(old);future=exact_walk(final)
    req(all(future.get(p)==d for p,d in stable.items()) and all(t in stable for t in (SIDE,EAST,WEST,ENTRY,WELL,OLD)),
        'Existing feet/route or court services changed')
    req(set(future)==set(stable),'An unsigned dry spillway accidentally became a player route')
    paths=[walk(old,PAD,site) for site in (WEST,EAST,WELL)]
    req(paths==[walk(final,PAD,site) for site in (WEST,EAST,WELL)],'A different old road was selected')
    for x in range(PAD[0]-2,PAD[0]+3):
        for z in range(PAD[2]-2,PAD[2]+3):
            req(final[x,103,z]=='polished_tuff' and all((x,y,z) not in final for y in range(104,108)),
                'Actual 5x5 birth pad or clearance changed')
    def eye(feet):return (feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    def see(blocks,feet,p):return first_hit(blocks,eye(feet),tuple(v+.5 for v in p))==p
    req(all(see(old,f,p) and see(final,f,p) for f in OBSERVERS for p in VIEWS.values()),
        'Existing Firecrest silhouette not readable')
    views={}
    for key,feet,look in CAMERAS:
        req(feet in stable and all((feet[0],feet[1]+n,feet[2]) not in final for n in range(3)),'Unauthored camera foot')
        views[key]={'feet':feet,'eye':eye(feet),'aim':look,'sceneWitnesses':{n:p for n,p in FACES.items() if see(final,feet,p)}}
    req('copper inlet' in views['cistern-west-turn']['sceneWitnesses'] and
        'quarry check' in views['cistern-west-turn']['sceneWitnesses'],'Turn lacks the real overflow landmark')
    req(all(p not in old and not see(old,CAMERAS[1][1],p) for p in FACES.values()),'Baseline already contained the marker')
    return add,views,len(dock),len(stable)


def export(host,out):
    pinned(host.read_bytes(),TEN)
    with ZipFile(host) as z:previous=pinned(z.read(REGION),SOURCE)
    packets,old=read(previous)
    add,views,contacts,walkable=sculpt(old)
    region,changed=write_packets(previous,packets,add)
    current,b=read(region)
    touched={(x//16)%32+32*((z//16)%32) for x,_,z in add}
    req(set(current)==set(packets) and b==old|add and changed==len(touched) and
        all(v==current[k] for k,v in packets.items() if k not in touched) and
        previous[SECTOR:2*SECTOR]==region[SECTOR:2*SECTOR],'Native region mutation exceeded sculpture')
    proof={'schema':'origins/private-emberwell-cistern-throat/1','source':TEN,'sourceRegion':SOURCE,'region':REGION,
           'candidateRegion':digest(region),'newVoxels':len(add),'newColumns':len(PROFILE),'realBankContacts':contacts,
           'unchangedChunkPackets':len(current)-changed,'oldBlocksChanged':0,'unchangedWalkableFeet':walkable,
           'protectedSpawnAndAltar':True,'camera':views,'nativeGameplayVerified':False,'installed':False}
    out.mkdir()
    with ZipFile(out/'Emberwell-Cistern-Throat-Private.zip','x') as z:
        zip_item(z,REGION,region)
        zip_item(z,'Emberwell-Cistern-Throat-Proof.json',json.dumps(proof,indent=2).encode()+b'\n')
    with ZipFile(out/'Emberwell-Cistern-Throat-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,region)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1',
           'terrain_chunks':len(current),'dry_blocks':len(b),'regions':{REGION:{'chunks':len(current),
           'dry_blocks':len(b),'sha256':digest(region)}}}).encode())
        zip_item(z,'README.txt',b'Private voluntary geometry, no server or world metadata.')
    print(json.dumps(proof,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','out'):p.add_argument(n,type=Path)
    a=p.parse_args();export(a.host,a.out)
