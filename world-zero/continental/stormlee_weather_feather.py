"""An opt-in Stormlee arrival relief on exact ten-field terrain; no runtime or spawn edits."""
import argparse
from collections import defaultdict, deque
import json
from pathlib import Path
from zipfile import ZipFile

from leegrass_common import REGION, read
from rimefold_basin import digest, pinned, req, write_packets, zip_item
from offline_anvil import SECTOR
from galespine_lee_spall import first_hit
from moltres.ashford_channel import independent_walk
from stormlee_first_hunt import HOME, TRAIL

TEN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
SOURCE='6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9'
SERVICES=((666,79,290),(677,79,289),TRAIL[0][1],TRAIL[1][1])
OBS=(
 ('arrival-first-view',HOME,(672.5,80.62,279.5)),
 ('rain-gauge-side-approach',(668,79,291),(672.75,83.7,281.5)),
)
ALTAR=((672,80,278),(671,84,278),(672,84,278),(674,82,278))
EXIT=(((672,78,312),(675,78,316)),((672,76,320),(675,77,320)))
# Face poles: rear and front are stepped in depth; yellow terracotta insets
# are tints fired into the copper silhouette, not glitter or emissive ore.
FEATHERS=(
 (666,283,'C',86),(667,283,'YC',85),(668,283,'CYC',84),
 (669,283,'CB',85),(670,283,'YC',85),(671,283,'BC',84),
 (672,283,'YCB',84),
 (673,283,'YCC',84),(674,283,'CC',85),(675,283,'YC',85),
 (676,283,'Y',86),(677,283,'CB',85),(678,284,'C',86),
)
LAYER={'B':'smooth_basalt','C':'copper_block','Y':'yellow_terracotta'}
DETAIL={
 (673,83,283):'yellow_terracotta',(672,85,284):'copper_block',
 (670,85,284):'blackstone',(669,86,284):'copper_block',(668,86,284):'blackstone',
 (675,86,284):'copper_block',(676,86,284):'blackstone',
}
FOCAL={'beak':(673,83,283),'windward':(677,85,283),'lee':(667,85,283)}
ADJ=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))


def exact_walk(blocks):
    """Track actual feet addresses and distances, not merely reachable counts."""
    floor=defaultdict(list)
    for x,y,z in blocks:
        if (x,y+1,z) not in blocks and (x,y+2,z) not in blocks:
            floor[x,z].append(y+1)
    distance={HOME:0}; todo=deque([HOME])
    while todo:
        x,y,z=todo.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in floor[u,v]:
                leg=u,h,v
                if leg in distance or abs(h-y)>1:continue
                if h>y and (x,y+2,z) in blocks:continue
                if h<y and (u,h+2,v) in blocks:continue
                distance[leg]=distance[x,y,z]+1
                todo.append(leg)
    return distance


def delta(old):
    new={(x,y+i,z):LAYER[mat] for x,z,stack,y in FEATHERS for i,mat in enumerate(stack)}
    req(not new.keys()&DETAIL.keys(),'duplicate authored vertex')
    new.update(DETAIL)
    req(not new.keys()&old.keys(),f'Relief cannot overwrite {new.keys()&old.keys()}')
    req(all(666<=x<=678 and 83<=y<=87 and 282<=z<=285 for x,y,z in new),'Unexpected expanded scope')
    def faces(p):return [tuple(a+b for a,b in zip(p,d)) for d in ADJ]
    anchored={p for p in new if any(n in old for n in faces(p))}
    attached=set(anchored);q=deque(anchored)
    while q:
        for a in faces(q.popleft()):
            if a in new and a not in attached:
                attached.add(a);q.append(a)
    req(len(attached)==len(new) and len(anchored)>=3,'Relief must belong to existing altar support')
    joined=old|new
    before=independent_walk(old,HOME,TRAIL[2][1],list(SERVICES))
    after=independent_walk(joined,HOME,TRAIL[2][1],list(SERVICES))
    req(before==after and exact_walk(old)==exact_walk(joined),'Reachable old court graph or named services changed')
    for x in range(670,675):
        for z in range(288,293):
            req(old[x,78,z]==joined[x,78,z] and all((x,y,z) not in joined for y in range(79,83)),'Spawn pad/clearance changed')
    def aim(feet,target):
        x,y,z=feet
        return first_hit(joined,(x+.5,y+1.62,z+.5),tuple(v+.5 for v in target))
    req(all(aim(HOME,t)==t for t in ALTAR) and all(aim(f,t)==t for f,t in EXIT),'Old cyan/copper altar and Rainshoe exit sightlines must survive')
    obs={}
    for name,(x,y,z),look in OBS:
        req((x,y-1,z) in old and all((x,y+i,z) not in joined for i in range(3)),'Old eye camera not truly supported')
        obs[name]={'feet':[x,y,z],'eye':[x+.5,y+1.62,z+.5],'aim':look,
                   'visibleNewWitnesses':{k:list(p) for k,p in FOCAL.items() if aim((x,y,z),p)==p}}
    req({'beak','windward','lee'}<=obs[OBS[0][0]]['visibleNewWitnesses'].keys()
        and {'beak','windward'}<=obs[OBS[1][0]]['visibleNewWitnesses'].keys(),f'First arrival silhouette has occluded features: {obs}')
    return new,obs,before,len(anchored)


def export(host,dest):
    pinned(host.read_bytes(),TEN)
    with ZipFile(host) as z:previous=pinned(z.read(REGION),SOURCE)
    packets,old=read(previous)
    add,eyes,graph,anchors=delta(old)
    raw,hits=write_packets(previous,packets,add)
    out,decoded=read(raw)
    touched={((x//16)%32)+32*((z//16)%32) for x,_,z in add}
    req(set(out)==set(packets) and decoded==old|add and hits==len(touched)
        and all(p==out[k] for k,p in packets.items() if k not in touched)
        and raw[SECTOR:2*SECTOR]==previous[SECTOR:2*SECTOR],
        'Native encoding moved unsigned or Leegrass terrain')
    req(all(k//32<=17 for k in touched),'Leegrass chunks must remain byte-identical')
    record={'schema':'origins/private-stormlee-weather-feather/1','source':TEN,'sourceRegion':SOURCE,
            'region':REGION,'candidateRegion':digest(raw),'newVoxels':len(add),'supportContacts':anchors,
            'untouchedRegionChunkPackets':len(out)-hits,'leegrassStaysExact':True,'oldBlocksUnchanged':True,
            'sameCourtReachability':graph,'protected5x5SpawnFourAir':True,'oldAltarAndGateRaysUnchanged':True,
            'viewerStances':eyes,'vanillaGameplayVerified':False,'changesRuntime':False,'activated':False,
            'blocks':[*[(*p,m) for p,m in sorted(add.items())]]}
    dest.mkdir()
    with ZipFile(dest/'Stormlee-Weather-Feather-Private.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'Stormlee-Weather-Feather-Proof.json',json.dumps(record,indent=2).encode()+b'\n')
    with ZipFile(dest/'Stormlee-Weather-Feather-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,raw)
        zip_item(z,'geometry-receipt.json',json.dumps({'schema':'origins.world-zero.offline-anvil-receipt.v1',
          'terrain_chunks':len(out),'dry_blocks':len(decoded),'regions':{REGION:{'chunks':len(out),
          'dry_blocks':len(decoded),'sha256':digest(raw)}}}).encode())
        zip_item(z,'README.txt',b'Private Stormlee altar silhouette only. No runtime or spawn changes.')
    print(json.dumps({k:v for k,v in record.items() if k!='blocks'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('host','dest'):p.add_argument(n,type=Path)
    a=p.parse_args();export(a.host,a.dest)
