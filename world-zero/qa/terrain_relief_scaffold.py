"""Geographic authoring scaffold across irregular realm masks, anchored to current native terrain.

Emits a coarse guide to construct broad sectors. It does not create blocks or
open a playable world, and is not suitable as a heightmap import verbatim.
"""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import partial
from hashlib import sha256
from pathlib import Path
from statistics import median
from zipfile import ZipFile
import gzip,json,sys

import realm_footprint as foot
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'continental'))
from continental import natural

PLAN_SHA='8431ba4681405153aa53a88a42746153b91dc8ae460fe1b1f6491af3386d6f69'
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1))
SMOOTH_PASSES=24
DECAY=0.84

def anchor_corrections(base,anchors):
    """Diffusion blends broad authored elevations into the planned relief.

    The actual voxel mesh is still the authority where it exists. A cell
    correction is only its representative coarse height, never replacement.
    """
    if not set(anchors)<=base.keys():raise ValueError('anchor outside geographic reserve')
    fixed={cell:level-base[cell][0] for cell,level in anchors.items()}
    delta={cell:fixed.get(cell,0.) for cell in base}
    for _ in range(SMOOTH_PASSES):
        following={}
        for cx,cz in base:
            cell=cx,cz
            if cell in fixed:following[cell]=fixed[cell];continue
            adjacent=[delta[n] for dx,dz in DIRECTIONS if (n:=(cx+dx,cz+dz)) in base]
            following[cell]=DECAY*sum(adjacent)/len(adjacent) if adjacent else 0.
        delta=following
    return delta

def audit(archive,mask,plan):
    exact,_=foot.source_identity(archive,False,True)
    p=plan.read_bytes()
    if sha256(p).hexdigest()!=PLAN_SHA:raise ValueError('unreviewed continental design')
    layout=json.loads(p)
    masks,totals=foot.owners(foot.bounded_read(mask))
    base={r:{} for r in foot.REALMS}
    for (cx,cz),rs in masks.items():
        for realm,rows in rs.items():
            # Sample a cell center inside the irregular reserve, not an
            # artificial rectangular corner outside it.
            cells=[(x,z) for z,row in enumerate(rows) for x in range(16) if row&(1<<x)]
            a,b=min(cells,key=lambda pos:(pos[0]-7.5)**2+(pos[1]-7.5)**2)
            h,wet,material=natural(layout,realm,16*cx+a,16*cz+b)
            base[realm][cx,cz]=(h,wet,material,len(cells))
    heights={r:defaultdict(list) for r in foot.REALMS}
    decoder=partial(foot.parse_chunk,persistent_spruce=True,extra_dry={'moss_block'})
    with ZipFile(archive) as world:
        for name in world.namelist():
            matched=foot.GEOMETRY_REGION.fullmatch(name)
            if not matched:continue
            for cx,cz,data in foot.region_chunks(world.read(name),*map(int,matched.groups()),decoder=decoder):
                used,_=foot.chunk_measures(data,masks.get((cx,cz),{}))
                tops={}
                for (x,y,z),block in data.items():
                    if block in (foot.AIR,'minecraft:cave_air','minecraft:void_air'):continue
                    if (x,z) not in tops or y>tops[x,z][0]:tops[x,z]=(y,block)
                for col,realm in used.items():
                    if realm in heights and tops[col][1] in foot.FLOORS:
                        heights[realm][cx,cz].append(tops[col][0])
    output={};metrics={}
    for realm,cells in base.items():
        # Avoid isolated authored blocks (tree posts, ore markers). A minimum
        # of 16 exposed full solid surfaces gives a meaningful median sample.
        anchors={k:median(y) for k,y in heights[realm].items() if len(y)>=16}
        delta=anchor_corrections(cells,anchors);result=[]
        for (cx,cz),(h,wet,material,count) in sorted(cells.items()):
            planned=round(h+delta[(cx,cz)])
            if not -32<=planned<=255:raise ValueError('height guide outside planned vertical space')
            result.append([cx,cz,planned,material,wet,count,(cx,cz) in anchors])
        if sum(x[5] for x in result)!=totals[realm]:raise ValueError('coarse scaffold lost an irregular cell')
        if any(abs((cells[k][0]+delta[k])-v)>1e-7 for k,v in anchors.items()):
            raise ValueError('coarse native anchor changed')
        metrics[realm]={'reserveCells':totals[realm],'coarseChunks':len(cells),'heightAnchors':len(anchors),
            'minGuideY':min(x[2] for x in result),'maxGuideY':max(x[2] for x in result),
            'plannedWetCoarseChunks':sum(x[4] for x in result)}
        output[realm]=result
    if exact!=foot.source_identity(archive,False,True)[0]:raise ValueError('geometry changed while reading')
    return {'schema':'origins/terrain-relief-authoring-scaffold/1','exactSource':exact,'layoutSha256':PLAN_SHA,
            'cellSize':16,'guideColumns':['chunkX','chunkZ','coarseY','ecologicalMaterial','plannedWet','reservedBlockCells','nativeMedianAnchored'],
            'metrics':metrics,'fields':output,'nativeBlocksCreated':False,'waterActivated':False,'visualApproval':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('mask',type=Path);p.add_argument('layout',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args()
    payload=json.dumps(audit(a.archive,a.mask,a.layout),separators=(',',':'),sort_keys=True).encode()
    with a.out.open('xb') as f:f.write(gzip.compress(payload,mtime=0))
