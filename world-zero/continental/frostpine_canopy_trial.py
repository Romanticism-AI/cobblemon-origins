"""Private five-tree foliage trial on pinned Frostpine Anvil; no terrain edits."""
from argparse import ArgumentParser
from collections import defaultdict,deque
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
import zlib

SHA='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
LEAF='spruce_leaves'
# center X/Z and original trunk height; rows are (local Y, offset X/Z,
# half-width X/Z, corner chamfer). These are authored strata, not random noise.
PROFILES=(
 ('W1',(-1349,-277,15),'Exposed upper frost bank: west pruned, longer lower lee boughs and east-hooked tip.',[
   (7,1,0,3,2,1),(8,1,0,3,2,1),(9,1,0,2,2,1),(10,1,0,2,1,1),
   (11,1,0,2,1,1),(12,1,-1,2,1,1),(13,1,-1,1,1,1),(14,1,-1,1,1,1),
   (15,1,-1,1,0,0),(16,2,-1,0,0,0)]),
 ('W2',(-1355,-260,14),'Outer shoulder: exposed old leader, lower crown surviving down the slope.',[
   (7,-1,1,3,3,2),(8,-1,1,3,2,2),(9,-1,1,2,2,1),(10,-1,0,2,1,1),
   (11,-1,0,1,1,1),(12,-1,0,0,1,0)]),
 ('E1',(-1254,-299,13),'Recessed eastern toe: calm, narrow high crown over splayed low skirt.',[
   (6,0,0,3,2,1),(7,0,0,3,2,2),(8,0,0,2,2,1),(9,0,0,1,1,1),
   (10,0,0,1,1,1),(11,0,0,1,1,1),(12,0,0,1,0,0),(13,0,0,0,0,0),
   (14,0,0,0,0,0)]),
 ('E2',(-1246,-291,10),'Raised eastern lip: long downfan skirt, shortened windward boughs.',[
   (5,0,2,2,2,1),(6,0,1,2,2,1),(7,0,1,1,2,1),(8,0,1,1,1,0),
   (9,0,1,1,1,1),(10,0,1,0,1,0),(11,0,2,0,0,0)]),
 ('E3',(-1264,-243,10),'Lower deposited toe: compact uneven two-lobe crown with open northern notch.',[
   (5,0,1,3,2,2),(6,-1,1,2,2,1),(7,-1,1,2,1,1),(8,0,1,1,1,1),
   (9,0,0,1,1,1),(9,2,1,1,0,0),(10,0,0,0,1,0),(10,2,1,0,0,0),
   (11,0,0,0,0,0)]),
)
NEAR=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))


def require(condition,message):
    if not condition:
        raise ValueError(message)


def adjoining(p):
    return [tuple(a+b for a,b in zip(p,q)) for q in NEAR]


def apply_crowns(blocks,trail):
    trees=defaultdict(list)
    ground={}
    for (x,y,z),m in blocks.items():
        if m=='spruce_log':
            trees[x,z].append(y)
        if m not in (LEAF,'spruce_log','stripped_spruce_log'):
            ground[x,z]=max(y,ground.get((x,z),-65))
    trial=dict(blocks)
    claimed=set()
    report=[]
    for tag,(x,z,h),reason,profile in PROFILES:
        trunk=sorted(trees[x,z])
        require(len(trunk)==h and trunk==list(range(trunk[0],trunk[0]+h)),
                'Original trunk changed: '+tag)
        y=trunk[0]
        owned={p for p,m in blocks.items() if m==LEAF and
               abs(p[0]-x)<=3 and abs(p[2]-z)<=3 and y+max(3,h//2)<=p[1]<=y+h+1}
        require(bool(owned) and not owned&claimed,'Overlap between authored crown footprints')
        claimed.update(owned)
        for p in owned:
            del trial[p]
        new=set()
        for j,dx,dz,rx,rz,chamfer in profile:
            for u in range(-rx,rx+1):
                for v in range(-rz,rz+1):
                    if abs(u)+abs(v)>rx+rz-chamfer:
                        continue
                    p=(x+dx+u,y+j,z+dz+v)
                    g=ground.get((p[0],p[2]))
                    if (p in trial or g is None or p[1]<=g+4 or
                            (p[0],p[2]) in trail):
                        continue
                    new.add(p)
        live={p for p in new if any(trial.get(q)=='spruce_log' for q in adjoining(p))}
        q=deque(sorted(live))
        while q:
            for n in adjoining(q.popleft()):
                if n in new and n not in live:
                    live.add(n);q.append(n)
        require(len(live)>=20 and live!=owned and not (live-owned)&claimed,'Invalid crown connectivity '+tag)
        trial.update(dict.fromkeys(live,LEAF))
        claimed.update(live)
        report.append(dict(tag=tag,originalTrunk=[x,y,z,h],reason=reason,
                           oldLeaves=len(owned),newLeaves=len(live),
                           removed=len(owned-live),added=len(live-owned)))
    changed={k for k in blocks.keys()|trial.keys() if blocks.get(k)!=trial.get(k)}
    require(all(blocks.get(p) in (None,LEAF) and trial.get(p) in (None,LEAF) for p in changed),
            'Trial edited original non-foliage')
    require(all((x,z) in ground and y>=ground[x,z]+4 and (x,z) not in trail for x,y,z in changed),
            'Trial altered authored floor, ground clearance or plotted trail columns')
    return trial,changed,report


def check_routes(original,trial,fan):
    waypoints=set()
    for shape,length in ((fan.WEST,94),(fan.EAST,145)):
        route=[(x,y,z) for x,z,y in fan.trace(shape)]
        require(len(route)==length+1,'Unexpected plotted trail')
        waypoints.update(route)
        for a,b in zip(route,route[1:]):
            require(abs(a[0]-b[0])+abs(a[2]-b[2])==1 and abs(a[1]-b[1])<=1,'Trail changed geometry')
            for x,y,z in (a,b):
                for p in [(x,min(a[1],b[1])+2,z),(x,y,z),(x,y+1,z),(x,y+2,z)]:
                    require(p not in original and p not in trial,'Trail step headroom changed')
                require(original[x,y-1,z]==trial[x,y-1,z],'Trail lost exact support')
    waypoints.add(fan.OLD_OUTWASH)
    for x,y,z in waypoints:
        require(original[x,y-1,z]==trial[x,y-1,z] and all((x,y+i,z) not in trial for i in (0,1)),
                'Plotted waypoint blocked')
    erratic={p:m for p,m in original.items() if m=='calcite' and
             -1321<=p[0]<=-1318 and -270<=p[2]<=-267}
    ray=fan.visual(original,erratic)
    require(fan.visual(trial,erratic)==ray,'Calcite first-hit witness changed')
    return ray


def pack_region(raw,packets,trial,changed,fan):
    by_chunk=defaultdict(list)
    for x,y,z in changed:
        by_chunk[x//16,z//16].append((x,y,z))
    rebuilt=dict(packets)
    for (cx,cz),positions in by_chunk.items():
        key=fan.chunk_key(cx,cz)
        prior=fan.payload(packets[key])
        cells=fan.parse_chunk(prior,cx,cz,persistent_spruce=True)
        require(fan.chunk_nbt(cx,cz,cells,persistent_spruce=True)==prior,
                'Source packet has native fields writer would lose')
        for x,y,z in positions:
            local=x%16,y,z%16
            if (x,y,z) in trial:
                cells[local]='minecraft:'+LEAF
            else:
                require(cells.pop(local)=='minecraft:'+LEAF,'Deleted a non-leaf block')
        nbt=fan.chunk_nbt(cx,cz,cells,persistent_spruce=True)
        payload=zlib.compress(nbt,9)
        packet=(len(payload)+1).to_bytes(4,'big')+b'\x02'+payload
        rebuilt[key]=packet+bytes((-len(packet))%fan.SECTOR)
    header=bytearray(fan.SECTOR);sector=2
    for key,packet in sorted(rebuilt.items()):
        n=len(packet)//fan.SECTOR
        header[4*key:4*key+4]=sector.to_bytes(3,'big')+bytes([n])
        sector+=n
    after=bytes(header)+raw[fan.SECTOR:2*fan.SECTOR]+b''.join(v for _,v in sorted(rebuilt.items()))
    verify,readback=fan.read_region(after,spruce=True)
    require(readback==trial and set(verify)==set(packets),'Native readback or chunk footprint mismatch')
    require(sum(verify[k]!=packets[k] for k in verify)==len(by_chunk),'Untargeted chunk packets changed')
    return after,len(by_chunk)


def build(world,source,out,audit_out=None):
    sys.path.insert(0,str(world.resolve()/'continental'))
    import frostpine_deadice_fan as fan
    require(sha256(source.read_bytes()).hexdigest()==SHA,'Exact Reviewed Six archive required')
    with ZipFile(source) as z:
        raw=z.read(fan.REGION)
    packets,old=fan.read_region(raw,spruce=True)
    trail={(x,z) for shape in (fan.WEST,fan.EAST) for x,z,y in fan.trace(shape)}
    trail.add((fan.OLD_OUTWASH[0],fan.OLD_OUTWASH[2]))
    trial,changed,trees=apply_crowns(old,trail)
    ray=check_routes(old,trial,fan)
    after,changes=pack_region(raw,packets,trial,changed,fan)
    if audit_out is not None:
        receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1',
                 'terrain_chunks':len(packets),'dry_blocks':len(trial),
                 'regions':{fan.REGION:{'chunks':len(packets),'dry_blocks':len(trial),
                                        'sha256':sha256(after).hexdigest()}}}
        with ZipFile(audit_out,'x') as z:
            for name,data in ((fan.REGION,after),
                ('README.txt',b'Exact changed Frostpine region for offline decoder audit only. No world metadata or installation.\n'),
                ('geometry-receipt.json',(json.dumps(receipt,indent=2)+'\n').encode())):
                z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,compress_type=ZIP_DEFLATED,compresslevel=9)
    proof={'sourceGeometrySha256':SHA,'region':fan.REGION,'beforeRegionSha256':sha256(raw).hexdigest(),
           'afterRegionSha256':sha256(after).hexdigest(),'untouchedChunkPackets':len(packets)-changes,
           'changedChunkPackets':changes,'trees':trees,'allChangedVoxels':len(changed),
           'leafOnly':True,'groundFootprintUnchanged':True,'originalTrunksUnchanged':True,
           'routeSteps':[94,145],'originalRay':ray,'gameServerOrJvmUsed':False}
    with ZipFile(out,'x') as z:
        for name,data in ((fan.REGION,after),('Canopy-Trial-Proof.json',(json.dumps(proof,indent=2)+'\n').encode())):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data,compress_type=ZIP_DEFLATED,compresslevel=9)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--world-zero',type=Path,required=True)
    p.add_argument('--geometry',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--audit-out',type=Path,help='New, optional geometry-only offline decoder input ZIP')
    a=p.parse_args()
    paths=[q.resolve() for q in (a.out,a.audit_out) if q is not None]
    require(len(paths)==len(set(paths)) and not any(q.exists() for q in paths),'Outputs must be distinct new paths')
    print(json.dumps(build(a.world_zero,a.geometry,a.out,a.audit_out),indent=2))
