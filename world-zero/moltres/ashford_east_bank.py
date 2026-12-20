"""Larger and independently held replacement study for the Ashford east flank."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from math import exp, pi, radians, sin
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from ashford_east_shoulder import BASE, CARDINAL, SCENE_REGIONS
from ashford_channel import OUTWASH, ease, interpolate
from dove_gully_native_join import audit, need, parse_chunk, payload, records, stance_graph, walk
from dove_gully_west_bank import connected_columns, tops, trace
from freight_and_outwash import job_for, mask_lookup
from offline_anvil import export
from sparse_world import bounded_read, strict

REVIEW='544b21b4fc5a2bc3e91dd6a29cb5463b528b1507a72cf03fe111306f8f991fd5'
REVIEW_ROOT='ORIGINS - Terrain Review/'
PINNED_REGIONS={
 (-4,1):'37dcc78dbad22e8ee34700a9a878968706077bc3e2885a3f5f97fcfa481aab9b',
 (-3,1):'9f96e560253455413421900a386f12af0e0182fb084a0aa2dd9a8f974ab3607f',
}
WINDOW=(-1690,-1420,889,1008)
LIMITS=(897,985)
CHECK_Z=(892,900,914,929,940,953,970,987,998)
ID='ashford_east_v2'


def read(path):
    need(path.is_file() and not path.is_symlink(),'Supply a regular reviewed terrain archive')
    checksum=sha256(path.read_bytes()).hexdigest()
    need(checksum in (BASE,REVIEW),'Unreviewed canonical Ashford archive')
    prefix='' if checksum==BASE else REVIEW_ROOT
    x0,x1,z0,z1=WINDOW
    cells={}
    with ZipFile(path) as src:
        for rx,rz in SCENE_REGIONS:
            name=prefix+f'region/r.{rx}.{rz}.mca'
            data=src.read(name)
            need(sha256(data).hexdigest()==PINNED_REGIONS[rx,rz],'Canonical native region bytes differ')
            for i,packet in records(data).items():
                cx,cz=rx*32+i%32,rz*32+i//32
                if not x0//16<=cx<=x1//16 or not z0//16<=cz<=z1//16: continue
                for (x,y,z),m in parse_chunk(payload(packet),cx,cz).items():
                    p=(16*cx+x,y,16*cz+z)
                    if x0<=p[0]<=x1 and z0<=p[2]<=z1:
                        cells[p]=m.removeprefix('minecraft:')
    return cells,checksum


def rooted(candidate,old):
    roots={p for p in candidate if any((p[0]+a,p[1],p[2]+b) in old for a,b in CARDINAL)}
    reached=set(roots);q=deque(roots)
    while q:
        x,y,z=q.popleft()
        for p in ((x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1),(x,y-1,z),(x,y+1,z)):
            if p in candidate and p not in reached:
                reached.add(p);q.append(p)
    need(reached==candidate.keys() and len(roots)>300,'Disconnected ground or floating material')
    return len(roots)


RIDGE=((897,-1519,13),(907,-1516,24),(916,-1505,25),(925,-1506,30),
       (935,-1509,32),(942,-1501,30),(948,-1497,22),(953,-1497,26),
       (960,-1505,23),(969,-1511,19),(975,-1510,16),(984,-1518,7))


def profile(z):
    for (a,x,y),(b,u,v) in zip(RIDGE,RIDGE[1:]):
        if a<=z<=b:
            f=(z-a)/(b-a)
            return x+(u-x)*f,y+(v-y)*f
    raise ValueError('Unexpected ridge row')


def make(old,mask):
    old_top=tops(old)
    path=[p for p in interpolate(OUTWASH) if CHECK_Z[0]<=p[2]<=CHECK_Z[-1]]
    route={}
    for p in path:route.setdefault(p[2],p)
    rim={}
    for z in range(LIMITS[0]-3,LIMITS[1]+4):
        x=route[z][0]
        need((x,z) in old_top,'Existing road has no rim reference')
        while (x+1,z) in old_top:x+=1
        rim[z]=(x,old_top[x,z])
    candidate={}
    heights={}
    for z in range(*LIMITS):
        x,h=rim[z]
        smooth=sorted(rim[i][1] for i in range(z-2,z+3))[2]
        envelope=sin(pi*(z-LIMITS[0]+1)/(LIMITS[1]-LIMITS[0]+1))
        outer=round((90+11*sin((z-911)/13))*envelope**.69)
        for d in range(1,outer+1):
            u=x+d
            if (u,z) in old_top: break   # leave older distal remnants in their own columns
            rows=mask.get((u//16,z//16))
            if not rows or not rows[z%16]&(1<<(u%16)):break
            need(WINDOW[0]<=u<=WINDOW[1],'New bank exceeds the proof window')
            # One oblique resistant bed, with uneven rubble against an
            # ash apron; offset stepped control sections prevent equal
            # mounds and do not copy the shape of the nearer rim.
            runoff=6.4*exp(-((u+1545+.66*(z-937))/11)**2)
            ridge=profile(z)
            rel=u-ridge[0]+2*sin(z/7)+1.35*sin((u+z)/7.6)
            left_span=19+4*sin(z/8.7)
            right_span=33+5*sin((z+6)/9.5)
            gain=ridge[1]*(ease((rel+left_span+10)/(left_span+1)) if rel<0
                             else 1-ease((rel-6)/right_span))
            scarp=2.3*sin(z*.42-u*.23)*ease((gain-8)/17)
            detail=2.1*sin((u+2*z)/13)+.82*sin((u-z)/7.7)+.53*sin((2*u+z)/7.4)
            background=77.3+2.4*sin((z-924)/21)+detail-runoff+gain+scarp
            # A long low scree shoulder at the south junction provides
            # native step-up access to the ridge's far side without another
            # marker or engineered cut.
            saddle=ease((10-abs(z-966))/7)
            walkable=78+.43*min(u+1559, -u-1455)
            background=background*(1-saddle)+walkable*saddle
            surface=round((h+(smooth-h)*ease(d/9)-1)*(1-ease(d/25))+background*ease(d/25))
            heights[u,z]=surface
            patch=.8*sin(u/9+z/15)+.66*sin(u/16-z/9)+.37*sin((u-z)/5)
            ash=runoff>2.6 and gain<12
            stone=gain>11.6+patch*4
            cap='andesite' if ash else 'basalt' if stone else 'tuff'
            if stone and gain>22 and patch>.48:cap='blackstone'
            if stone and gain>27 and patch<-.38:cap='tuff'
            oxidized=sin((u-.58*z+surface*1.9)/2.7+.48*sin(z/9))
            if not ash and not stone and patch>.55 and oxidized>.73:cap='terracotta'
            for y in range(surface-12,surface+1):
                candidate[u,y,z]=(cap if y>=surface-1 else
                                   'stone' if y<surface-8 else
                                   'basalt' if stone and y<surface-4 else 'tuff')
    columns=set(heights)
    need(3900<=len(columns)<=9000 and connected_columns(columns),'Outer bank not a continuous authored landform')
    need(not (old_top.keys()&columns),'Existing columns must not change')
    roots=rooted(candidate,old)
    merged=old|candidate
    a,b=stance_graph(old),stance_graph(merged)
    need(all(p[1] in a.get(p[::2],()) and p[1] in b.get(p[::2],()) for p in path),
         'The signed quarry road lost a dry stance')
    checkpoints=[route[z] for z in CHECK_Z]
    for p in checkpoints:
        _,u=walk(old,a,p);_,v=walk(merged,b,p)
        need(all(t in u and u[t]==v.get(t) for t in path),
             f'New shoulder modifies quarry road distances from {p}')
    _,prior=walk(old,a,checkpoints[0]);_,new=walk(merged,b,checkpoints[0])
    reached=len({p[::2] for p in new if p[::2] in columns})
    need(reached>=.85*len(columns),'Larger contour stands outside the usable dry slope')
    eyes=[]
    after=tops(merged)
    for z in (911,925,939,953,967):
        x,h=rim[z]
        possible=[p for p in ((x,h+1,z),(x-1,old_top.get((x-1,z),0)+1,z),
                               (x-2,old_top.get((x-2,z),0)+1,z)) if p in prior]
        if not possible:continue
        feet=possible[0]
        origin=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
        for pitch in (-8,-15,-25,-35):
            pre,_,gap=trace(old,old_top,origin,0,radians(pitch),100)
            post,_,new_gap=trace(merged,after,origin,0,radians(pitch),100)
            eyes.append(dict(feet=feet,pitch=pitch,before=pre,after=post,
                             beforeGap=gap,afterGap=new_gap,newHit=post in candidate))
    hit_count=sum(e["before"] is None and e["beforeGap"] > 0 and e["newHit"] and not e["afterGap"] for e in eyes)
    need(hit_count>=12,'Candidate still exposes the reviewed east eyes to missing terrain')
    return candidate,dict(segment='Ashford Channel',realm='moltres',visualStatus='HOLD pending offline and client review',
                oldColumnsModified=0,newColumns=len(columns),newReachableColumns=reached,
                newDryBlocks=len(candidate),rootedOldSeamVoxels=roots,signedDryStances=len(path),
                preservedOldRoadDistances=len(checkpoints)*len(path),continuousAuthoredRows=LIMITS[1]-LIMITS[0],
                cleanNewEyeRays=hit_count,totalEyeRays=len(eyes),eyes=eyes,
                serverStarted=False,clientVerified=False,activated=False,compatibleWithV1=False)


def build(bundle,mask,out,java,jar):
    need(not out.exists() and not out.is_symlink(),'Choose an absent output path')
    raw=bounded_read(mask)
    before,checksum=read(bundle)
    addition,receipt=make(before,mask_lookup(strict(raw),'moltres'))
    with TemporaryDirectory(dir=out.parent,prefix='.ashford-east-bank-') as tmp:
        staged=Path(tmp)/'offline'
        staged.mkdir()
        parts=[]
        for name,job,blocks in (('Ashford-East-Bank',ID,addition),
                                ('Ashford-Baseline-Window','ashford_v2_old',before)):
            src=staged/f'{name}-Sparse-Job.json'
            src.write_text(json.dumps(job_for('moltres',job,blocks,raw),separators=(',',':'))+'\n')
            parts.append(src)
        geo=staged/'Ashford-East-Bank-Local-OFF.zip'
        audited=export(mask,parts,geo)
        audit(geo,java,jar)
        receipt.update(sourceSHA256=checksum,sourceRegionSHA256={f'r.{x}.{z}.mca':s for (x,z),s in PINNED_REGIONS.items()},
                       candidateSHA256=sha256(geo.read_bytes()).hexdigest(),nativeMojangOfflineRead=True,
                       sparseSHA256=sha256(parts[0].read_bytes()).hexdigest(),reviewedWindowRegions=len(audited['regions']),
                       reviewedWindowChunks=audited['terrain_chunks'],reviewedWindowDryBlocks=audited['dry_blocks'])
        (staged/'Ashford-East-Bank-Proof.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
        need(not out.exists() and not out.is_symlink(),'Output appeared during audit')
        staged.rename(out)
    return receipt


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('bundle','mask','out','server-jar'):
        p.add_argument('--'+name,required=True,type=Path)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(build(a.bundle,a.mask,a.out,a.java,a.server_jar),indent=2))
