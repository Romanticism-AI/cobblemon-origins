"""Continuous east-bank terrain extension to the existing Ashford Channel."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from math import pi, radians, sin, exp
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from dove_gully_native_join import (audit, need, parse_chunk, payload, records,
                                   stance_graph, walk)
from dove_gully_west_bank import tops, trace, connected_columns
from ashford_channel import OUTWASH, interpolate
from freight_and_outwash import job_for
from offline_anvil import export
from sparse_world import bounded_read

BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
WINDOW=(-1680,-1509,895,994)
LIMITS=(904,982)
CHECK_Z=(900,914,929,940,953,970,987)
SCENE_REGIONS=((-4,1),(-3,1))
CARDINAL=((1,0),(-1,0),(0,1),(0,-1))


def read(bundle):
    need(bundle.is_file() and not bundle.is_symlink(),'Supply the reviewed geometry archive')
    need(sha256(bundle.read_bytes()).hexdigest()==BASE,'Expected unchanged baseline terrain')
    x0,x1,z0,z1=WINDOW
    cells={}
    with ZipFile(bundle) as src:
        for rx,rz in SCENE_REGIONS:
            for i,packet in records(src.read(f'region/r.{rx}.{rz}.mca')).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not x0//16<=cx<=x1//16 or not z0//16<=cz<=z1//16: continue
                cells.update({(16*cx+x,y,16*cz+z):m.removeprefix('minecraft:')
                    for (x,y,z),m in parse_chunk(payload(packet),cx,cz).items()
                    if x0<=16*cx+x<=x1 and z0<=16*cz+z<=z1})
    return cells


def make(old):
    prior=tops(old)
    trace_path=[p for p in interpolate(OUTWASH) if CHECK_Z[0]<=p[2]<=CHECK_Z[-1]]
    route={}
    for p in trace_path:
        route.setdefault(p[2],p)
    rim={}
    for z in range(LIMITS[0]-3,LIMITS[1]+4):
        x=route[z][0]
        need((x,z) in prior,'Authored Ashford travel spine is missing')
        while (x+1,z) in prior:x+=1
        rim[z]=(x,prior[x,z])
    add={}
    rocks={}
    for z in range(*LIMITS):
        x,h=rim[z]
        smoothed=sorted(rim[i][1] for i in range(z-2,z+3))[2]
        envelope=sin(pi*(z-LIMITS[0]+1)/(LIMITS[1]-LIMITS[0]+1))
        width=round((30+3.6*sin((z-927)/8.8))*envelope**.7)
        for d in range(1,width+1):
            u=x+d
            need((u,z) not in prior and WINDOW[0]<=u<=WINDOW[1],
                 'Ashford east shoulder would replace previously authored ground')
            # Tuff and basalt follow the fall line. A broad slanted ash run
            # descends between weathered resistant tongues, not a repeated
            # fence or a new platform at the original road elevation.
            toe=7*exp(-((z-941-.72*d)/16)**2)
            rib=3.2*exp(-((z-920-.44*d)/9)**2)+3.8*exp(-((z-960+.22*d)/10)**2)
            detail=(.85*sin((u+2*z)/11)+.42*sin((u-z)/4.8))*min(d/7,1)
            surface=round(h+(.7*(smoothed-h)-1.8)*min(d/5,1)-.34*d
                          +(rib-toe)*min(d/12,1)+detail)
            rocks[u,z]=surface
            for y in range(surface-10,surface+1):
                plane=y+.31*d+.12*z
                band=sin(plane*.48+sin(z/13))
                if y<surface-7:material='stone'
                elif band>.49:material='basalt'
                elif band<-.73:material='blackstone'
                else:material='tuff'
                if y==surface and toe>3.6 and d>7:material='andesite'
                add[u,y,z]=material
    columns=set(rocks)
    need(1400<=len(columns)<=3000 and connected_columns(columns),'Broken or implausible seam footprint')
    roots={p for p in add if any((p[0]+a,p[1],p[2]+b) in old for a,b in CARDINAL)}
    reached=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for p in ((x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1),(x,y-1,z),(x,y+1,z)):
            if p in add and p not in reached:
                reached.add(p);q.append(p)
    need(reached==add.keys() and len(roots)>=200,'Disconnected voxels or unsupported flank')
    merged=old|add
    a,b=stance_graph(old),stance_graph(merged)
    need(all(p[1] in a.get(p[::2],()) and p[1] in b.get(p[::2],()) for p in trace_path),
         'Original dry road lost a signed stance')
    checkpoint=[route[z] for z in CHECK_Z]
    for p in checkpoint:
        _,u=walk(old,a,p);_,v=walk(merged,b,p)
        need(all(t in u and u[t]==v.get(t) for t in checkpoint),'Ashford travel shortcut or blocked route')
    _,before=walk(old,a,checkpoint[0]);_,after=walk(merged,b,checkpoint[0])
    accessible=len({p[::2] for p in after if p[::2] in columns})
    need(accessible>=900,'New shoulder is detached from the dry grade')
    view=[]
    new_top=tops(merged)
    for z in (911,925,939,953,967):
        x,h=rim[z]
        options=[p for p in ((x,h+1,z),(x-1,prior.get((x-1,z),0)+1,z),
                              (x-2,prior.get((x-2,z),0)+1,z)) if p in before]
        if not options:continue
        p=options[0]
        eye=(p[0]+.5,p[1]+1.62,p[2]+.5)
        for pitch in (-15,-25,-35):
            pre,_,gap=trace(old,prior,eye,0,radians(pitch),55)
            post,_,new_gap=trace(merged,new_top,eye,0,radians(pitch),55)
            view.append(dict(feet=p,pitch=pitch,before=pre,after=post,
                             beforeGap=gap,afterGap=new_gap,addedHit=post in add))
    need(sum(row['addedHit'] and not row['afterGap'] for row in view)>=8,
         'The new bank is visually speculative from the previous walkable flank')
    return add,dict(realm='moltres',segment='Ashford Channel',originalRows=[LIMITS[0],LIMITS[1]-1],
                    oldColumnsModified=0,unchangedCheckpointPairs=len(checkpoint)**2,
                    signedDryStances=len(trace_path),newDryBlocks=len(add),newColumns=len(columns),
                    reachableCandidateColumns=accessible,rootedOldSeamVoxels=len(roots),eyes=view,
                    serverStarted=False,clientVerified=False,activated=False)


def build(bundle,mask,out,java,server_jar):
    need(not out.exists() and not out.is_symlink(),'Choose a new output path')
    old=read(bundle)
    candidate,proof=make(old)
    raw=bounded_read(mask)
    sparse=job_for('moltres','ashford_east',candidate,raw)
    old_job=job_for('moltres','ashford_window',old,raw)
    with TemporaryDirectory(dir=out.parent,prefix=".ashford-east-") as temp:
        stage=Path(temp)/"approved-offline"
        stage.mkdir()
        paths=[]
        for name,job in (('Ashford-East-Shoulder',sparse),('Ashford-Reviewed-Window',old_job)):
            p=stage/f'{name}-Sparse-Job.json'
            p.write_text(json.dumps(job,separators=(',',':'))+'\n')
            paths.append(p)
        geo=stage/'Ashford-East-Shoulder-Local-OFF.zip'
        rc=export(mask,paths,geo)
        audit(geo,java,server_jar)
        proof.update(sourceSHA256=BASE,nativeMojangOfflineRead=True,
                     candidateSHA256=sha256(geo.read_bytes()).hexdigest(),
                     sparseSHA256=sha256(paths[0].read_bytes()).hexdigest(),
                     reviewedWindowRegions=len(rc['regions']),reviewedWindowChunks=rc['terrain_chunks'],
                     reviewedWindowDryBlocks=rc['dry_blocks'])
        (stage/'Ashford-East-Shoulder-Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
        need(not out.exists() and not out.is_symlink(),"Output appeared during audit")
        stage.rename(out)
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('bundle','mask','out','server-jar'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(build(a.bundle,a.mask,a.out,a.java,a.server_jar),indent=2))
