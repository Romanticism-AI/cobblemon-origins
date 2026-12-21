"""Read-only evidence: historical Leegrass Pidgey terrain is not in the composed map."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from math import hypot
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(W/p) for p in ('','wildlife','continental','platform','qa','moltres')]
from audit_counterpart_habitats import chunk_payload,parse_chunk
from ashford_lower_wash import walk,reconstruct
from sparse_world import DRY
PINNED={
 '860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06':'4928e0b6f9a634801cab2c0c3ed9c6e614710404893bc575a7a812b16fa0a6a1',
 'c53ef707f93c69e7185ab0488cc176d77491b340c5d82151f0e8b4d143a62543':'5a98f600642ea85c3fd18ad2444a6d7c8131c23763b1ece7ae5491a68b4a095f'}
HOME=(672,79,290);BED=(755,72,405);STAND=(761,71,405)
RETREAT=tuple(zip(range(755,769),(72,72,72,71,71,71,71,72,72,72,72,72,72,72),[405]*14,strict=True))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def audit(archive):
    digest=sha256(archive.read_bytes()).hexdigest()
    need(digest in PINNED,'wrong exact composed review archive')
    with ZipFile(archive) as z:raw=z.read('region/r.1.0.mca')
    region=sha256(raw).hexdigest();need(region==PINNED[digest],'wrong exact local native region')
    def has(cx,cz):
        i=4*((cx%32)+32*(cz%32))
        return bool(int.from_bytes(raw[i:i+3],'big'))
    missing=sorted({(x//16,z//16) for x,_,z in RETREAT if not has(x//16,z//16)})
    need((47,25) in missing and (48,25) in missing,'old habitat needs renewed positive audit')
    b={}
    for cx in range(32,64):
        for cz in range(32):
            if not has(cx,cz):continue
            for (x,y,z),m in parse_chunk(chunk_payload(raw,cx,cz),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True).items():
                b[(16*cx+x,y,16*cz+z)]=m.removeprefix('minecraft:')
    graph=defaultdict(set)
    # Passable grass may be traversed but cannot count as resource/support or strict bed.
    q={p:m for p,m in b.items() if m not in ('fern','short_grass')}
    for (x,y,z),m in q.items():
        if m in DRY|{'moss_block'} and all((x,y+i,z) not in q for i in (1,2,3)):
            graph[x,z].add(y+1)
    p,d=walk(q,graph,HOME)
    close=min(d,key=lambda t:(hypot(t[0]-BED[0],t[2]-BED[2]),d[t],t))
    close_stand=min(d,key=lambda t:(hypot(t[0]-STAND[0],t[2]-STAND[2]),d[t],t))
    candidates=[t for t in d if 390<=t[2]<=420 and 720<=t[0]<=755]
    # Rooted edge points near the absent habitat, not chosen spawn or habitat.
    def edge(t):
        x,y,z=t
        return any(not any((x+dx,h,z+dz) in b for h in range(-64,320)) for dx,dz in ((1,0),(0,1),(0,-1)))
    edges=[t for t in candidates if edge(t)]
    north=[t for t in edges if t[2]<=402];south=[t for t in edges if t[2]>=408]
    def select(rows):
        if not rows:return None
        t=min(rows,key=lambda t:(hypot(t[0]-BED[0],t[2]-BED[2]),d[t],t))
        return dict(feet=t,stepsFromHome=d[t],horizontalGapToOldBed=round(hypot(t[0]-BED[0],t[2]-BED[2]),3),
                    support=b[(t[0],t[1]-1,t[2])],approachLastEight=reconstruct(p,t)[-8:])
    return dict(archive=digest,region=region,oldArchive='1223536f3ff033cbe6f3b4cd509b615680cd8ab7242bc5a68aa87c132e668a38',
        oldRegion='6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9',
        bed=BED,stand=STAND,missingChunkAddresses=missing,bedPresent=False,standPresent=False,oldRetreatUsable=False,
        closestReachableOldBed=dict(feet=close,stepsFromHome=d[close],horizontalGap=round(hypot(close[0]-BED[0],close[2]-BED[2]),3)),
        closestReachableOldStand=dict(feet=close_stand,stepsFromHome=d[close_stand],horizontalGap=round(hypot(close_stand[0]-STAND[0],close_stand[2]-STAND[2]),3)),
        northConnectionSurvey=select(north),southConnectionSurvey=select(south),strictReachableStances=len(d),spawnOrBehaviorApproved=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True)
    print(json.dumps(audit(p.parse_args().archive),indent=2))
