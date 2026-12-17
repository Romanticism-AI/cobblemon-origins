"""Authored dry Emberwell–Cinderline corridor; imports, but never replaces, Redwash."""
from __future__ import annotations

import argparse
from collections import defaultdict, deque
from hashlib import sha256
import json
from math import hypot, sin
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sparse_world as sparse

START=(-896,102,605)
END=(-1792,89,1254)
RED_ENTRY=(-1202,103,554)
RED_EXIT=(-1397,120,640)
ENTRY=(
    START,(-918,102,604),(-942,101,596),(-970,99,582),(-997,97,590),(-1021,95,586),
    (-1048,94,567),(-1068,94,553),(-1086,95,545),(-1116,97,539),(-1143,99,547),
    (-1165,102,538),(-1179,104,540),(-1187,106,548),(-1195,107,554),
)
OUTWASH=(
    (-1405,117,640),(-1442,115,642),(-1471,113,658),(-1499,111,678),(-1523,108,694),
    (-1541,104,719),(-1540,101,755),(-1532,100,785),(-1543,98,814),(-1555,98,839),
    (-1576,96,858),(-1594,95,885),(-1590,93,910),(-1578,92,933),(-1568,91,941),
    (-1602,88,973),(-1636,85,987),(-1683,82,994),(-1710,81,1015),(-1754,82,1018),
    (-1791,84,1032),(-1838,89,1046),(-1884,91,1049),(-1904,92,1053),(-1917,94,1078),
    (-1919,95,1105),(-1911,94,1129),(-1896,93,1140),(-1864,91,1138),
    (-1836,89,1155),(-1820,87,1180),(-1823,87,1198),(-1810,88,1230),END,
)
# One optional survey loop, rejoining the main path, and an observation turnout.
COUNTERSHELF=((-1683,82,994),(-1700,87,973),(-1728,90,976),(-1754,92,981),
              (-1777,89,992),(-1791,84,1032))
LOOKOUT=((-1884,91,1049),(-1890,94,1037),(-1904,98,1026),(-1911,99,1024))
BANDS=(
    ('ashford_gate',-896,605),('slag_fan',-1048,567),('redwash_gate',-1179,540),
    ('strata_cut',-1450,642),('dove_gully',-1532,785),('channel_knee',-1576,885),
    ('vent_bench',-1602,972),('survey_shelf',-1720,995),('saddle_works',-1825,1042),
    ('wind_cut',-1908,1086),('cinderline_lanes',-1825,1168),('quarry_apron',-1792,1254),
)
REDWASH_SHA='c0e36d7fb0f100521eb0e0478a011631943aff75dc7f48f58e3937d3f7b102ae'
REDWASH_PROOF_SHA='64d9a3adef97cc48cd37ec83c345bfac8e7051369135a7c8599078ccfd82f708'


def ease(x):
    t=max(0,min(1,x));return t*t*(3-2*t)


def interpolate(knots):
    """Deterministic four-neighbour stone walk, never diagonal or greater than one rise."""
    out=[knots[0]]
    for (x,y,z),(u,h,v) in zip(knots,knots[1:]):
        distance=abs(x-u)+abs(z-v)
        if not distance or abs(y-h)>distance:raise ValueError('Impossible control grade')
        x0,z0=x,z;step=0
        while (x,z)!=(u,v):
            choices=[]
            if x!=u:choices.append((x+(1 if x<u else -1),z))
            if z!=v:choices.append((x,z+(1 if z<v else -1)))
            x,z=min(choices,key=lambda q:(abs((u-x0)*(q[1]-z0)-(v-z0)*(q[0]-x0)),q))
            step+=1
            out.append((x,round(y+(h-y)*step/distance),z))
    return out


def approved_redwash(job, mask_sha, masks, proof, source_sha):
    if source_sha!=REDWASH_SHA or proof.get('entry')!=list(RED_ENTRY) or proof.get('exit')!=list(RED_EXIT):
        raise ValueError('Expected exact reviewed Redwash inputs')
    _,chunks=sparse.parse_job(job, mask_sha, masks)
    stable={(c.cx*16+x,y,c.cz*16+z):m for c in chunks for (x,y,z),m in c.cells.items()}
    topo={}
    for x,y,z in stable:topo[x,z]=max(topo.get((x,z),-64),y)
    red=[tuple(p) for p in proof['route']]
    chain(stable,red,'Redwash source')
    if not red or red[0]!=RED_ENTRY or red[-1]!=RED_EXIT:raise ValueError('Wrong Redwash route')
    return stable,topo,red


def exposed_join(topo,source,start):
    # The exit step can touch only existing verified surfaces. It chooses the
    # nearest exposed correct-height edge to the exact new step, not a jump.
    ends=[]
    x,y,z=start
    for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
        if (u,v) in topo and abs(topo[u,v]+1-y)<=1:
            ends.append((u,topo[u,v]+1,v))
    if not ends:raise ValueError(f'No adjacent existing surface at {start}')
    todo=deque([source]);prev={source:None}
    target=None
    while todo:
        p=todo.popleft()
        if p in ends:target=p;break
        u,h,v=p
        for a,b in ((u-1,v),(u+1,v),(u,v-1),(u,v+1)):
            if (a,b) not in topo or abs(topo[a,b]+1-h)>1:continue
            n=(a,topo[a,b]+1,b)
            if n not in prev:prev[n]=p;todo.append(n)
    if target is None:raise ValueError(f'No walk from Redwash to {start}')
    result=[]
    while target is not None:
        result.append(target);target=prev[target]
    return list(reversed(result))


def chain(blocks,walk,name):
    for i,(x,y,z) in enumerate(walk):
        if (x,y-1,z) not in blocks or (x,y,z) in blocks or (x,y+1,z) in blocks:
            raise ValueError(f'{name}: floor or headroom failed at {(x,y,z)}')
        if i:
            u,h,v=walk[i-1]
            if abs(x-u)+abs(z-v)!=1 or abs(y-h)>1:
                raise ValueError(f'{name}: discontinuity {(u,h,v)} to {(x,y,z)}')


def independent_walk(blocks, start, goal, targets):
    """Search every actual standable voxel, not the authored route or height controls."""
    floors=defaultdict(list)
    for x,y,z in blocks:
        if (x,y+1,z) not in blocks and (x,y+2,z) not in blocks:
            floors[x,z].append(y+1)
    if start[1] not in floors[start[0],start[2]]:
        raise ValueError('Entry is not a standable voxel')
    queue=deque([start]);distance={start:0}
    while queue:
        x,y,z=queue.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in floors[u,v]:
                q=(u,h,v)
                if q in distance or abs(y-h)>1:continue
                if h>y and (x,y+2,z) in blocks:continue
                if h<y and (u,h+2,v) in blocks:continue
                distance[q]=distance[x,y,z]+1;queue.append(q)
    if goal not in distance or any(t not in distance for t in targets):
        raise ValueError('Independent voxel traversal did not reach all decisions')
    return {'shortest_four_neighbour_steps':distance[goal],'reachable_foot_cells':len(distance),
            'checked_decision_sites':[{'feet':site,'approach_steps':distance[site]} for site in targets]}


def strata(x,z,top,h,pt,side):
    # All proposals stay dry. Rock shelves are terracotta/cooled basalt strata,
    # with pale calcite bands marking the gully incision rather than Articuno snow.
    if h==top:
        if pt<1.5:return 'polished_tuff' if 723<z<986 else 'andesite'
        if z>=1100:return 'tuff' if side>0 else 'blackstone'
        if 760<z<1004:return 'calcite' if side<-.5 and sin(x*.19-z*.08)>.1 else 'terracotta'
        return 'smooth_basalt' if side>0 else 'terracotta'
    layer=(h+int(x*.065)+int(z*.045))%9
    return ('basalt','basalt','tuff','tuff','calcite','terracotta','terracotta','blackstone','basalt')[layer]


def construct(stable,tops,red):
    approach=interpolate(ENTRY);tail=interpolate(OUTWASH)
    optional=interpolate(COUNTERSHELF);look=interpolate(LOOKOUT)
    right=exposed_join(tops,RED_ENTRY,approach[-1])
    left=exposed_join(tops,RED_EXIT,tail[0])
    main=approach+right[::-1]+red[1:]+left[1:]+tail
    designed={}
    for name,route in (('main',approach+tail),('optional',optional),('lookout',look)):
        for x,y,z in route:
            key=(x,z)
            if key in tops:raise ValueError(f'New {name} route crosses existing Redwash column')
            if key in designed and designed[key]!=y:raise ValueError('Designed walk heights disagree')
            designed[key]=y
    candidate={}
    # Neighbourhood ranking avoids global rectangles and preserves asymmetry.
    for (x,z),height in designed.items():
        width=12+3*sin(x*.131-z*.09)+2*sin(z*.145)
        for u in range(x-17,x+18):
            for v in range(z-17,z+18):
                if (u,v) in tops:continue
                dist=hypot(u-x,v-z)
                if dist>width:continue
                k=dist,x,z,height
                if (u,v) not in candidate or k<candidate[u,v]:candidate[u,v]=k
    new={};tops_new={}
    for (x,z),(dist,u,v,height) in candidate.items():
        side=(x-u)*.68+(z-v)*.36
        if z<700:rise=11 if side<0 else -7
        elif z<980:rise=10 if side>0 else -11
        elif z<1130:rise=12 if side<0 else -8
        else:rise=9 if side>0 else -5
        bluff=ease((dist-2)/10)*(rise+2.1*sin(x*.21+z*.115))
        top=designed.get((x,z),round(height+bluff))-1
        tops_new[x,z]=top
        for h in range(top-6,top+1):
            new[x,h,z]=strata(x,z,top,h,dist,side)
    # Quarry ribs sit away from the path. At the neck, a remnant bridge spans
    # just the trail and is walkable below, never a full-width enclosing tunnel.
    for x,z in ((-1515,698),(-1566,866),(-1600,970),(-1791,1040),(-1887,1055),(-1812,1231)):
        if (x,z) not in tops_new or (x,z) in designed:continue
        for y in range(tops_new[x,z]+1,tops_new[x,z]+4):new[x,y,z]='blackstone'
    notch=next((x,y,z) for x,y,z in tail if z==1103)
    a,h,b=notch
    for off in range(-3,4):
        p=(a+off,b)
        if p not in tops_new or (p in designed and h+3<=designed[p]+1):continue
        new[p[0],h+3,p[1]]='basalt'
        if abs(off)==3 and p not in designed:
            for y in range(tops_new[p]+1,h+3):new[p[0],y,p[1]]='basalt'
    if { (x,z) for x,y,z in new } & set(tops):raise ValueError('Would rewrite an existing Redwash column')
    all_blocks=stable|new
    for route,name in ((main,'main'),(optional,'countershelf'),(look,'lookout')):
        chain(all_blocks,route,name)
    return new,main,optional,look,[right[-1],left[-1]],notch


def build_jobs(new,mask_sha,masks):
    jobs=defaultdict(dict)
    for (x,y,z),material in new.items():
        j=min(range(len(BANDS)),key=lambda i:(x-BANDS[i][1])**2+(z-BANDS[i][2])**2)
        key=x//16,z//16
        columns=jobs[j].setdefault(key,defaultdict(list))
        columns[x%16,z%16].append((y,material))
    out=[]
    for i,by_chunk in sorted(jobs.items()):
        job={'schema':sparse.JOB_SCHEMA,'private_test':True,'job_id':BANDS[i][0],'mask_sha256':mask_sha,'chunks':[]}
        for (cx,cz),cols in sorted(by_chunk.items()):
            chunk={'realm':'moltres','cx':cx,'cz':cz,'columns':[]}
            for (x,z),rows in sorted(cols.items()):
                start=end=None;mat=None
                for y,v in sorted(rows):
                    if end is not None and (y!=end+1 or mat!=v):
                        chunk['columns'].append([x,z,start,end,mat]);start=None
                    if start is None:start=y;mat=v
                    end=y
                chunk['columns'].append([x,z,start,end,mat])
            job['chunks'].append(chunk)
        _,checked=sparse.parse_job(job,mask_sha,masks)
        out.append((job,len(checked),sum(len(ch.cells) for ch in checked)))
    return out


def run(mask,redwash,proof,outdir):
    mr=sparse.bounded_read(mask);mask_sha=sha256(mr).hexdigest()
    masks=sparse.parse_masks(sparse.strict(mr));raw=sparse.bounded_read(redwash)
    source_sha=sha256(raw).hexdigest()
    proof_raw=sparse.bounded_read(proof)
    if sha256(proof_raw).hexdigest()!=REDWASH_PROOF_SHA:raise ValueError('Wrong Redwash walk proof SHA256')
    stable,tops,red=approved_redwash(sparse.strict(raw),mask_sha,masks,sparse.strict(proof_raw),source_sha)
    new,main,optional,look,joins,notch=construct(stable,tops,red)
    path_check=independent_walk(stable|new,START,END,[*joins, optional[0],optional[-1],look[-1],notch])
    reverse_check=independent_walk(stable|new,END,START,[*joins, optional[0],optional[-1],look[-1],notch])
    jobs=build_jobs(new,mask_sha,masks)
    outdir.mkdir(parents=True,exist_ok=False)
    for job,_,_ in jobs:
        (outdir/(job['job_id']+'.json')).write_text(json.dumps(job,separators=(',',':'))+'\n')
    allx=[x for x,_,_ in new];ally=[y for _,y,_ in new];allz=[z for _,_,z in new]
    out={'schema':'origins.world-zero.ashford-corridor.v1','status':'authored_private_geometry_not_installed',
         'mask_sha256':mask_sha,'redwash_source_sha256':source_sha,'redwash_preserved':True,'start':START,'end':END,
         'new_blocks':len(new),'new_columns':len({(x,z) for x,_,z in new}),'bounds_xyzxyz':(min(allx),min(ally),min(allz),max(allx),max(ally),max(allz)),
         'main_steps':len(main)-1,'optional_loop_steps':len(optional)-1,'lookout_spur_steps':len(look)-1,
         'verified_integer_motion':True,'independent_voxel_walk':path_check,'independent_reverse_walk':reverse_check,'lookout_end':look[-1],'exact_redwash_joins':joins,'notch':notch,
         'jobs':[{'id':j['job_id'],'chunks':c,'blocks':n} for j,c,n in jobs],
         'server_verified':False,'client_verified':False,'realms_activated':[],
         'main_route':main,'optional_route':optional,'lookout_route':look}
    (outdir/'ashford-corridor-proof.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    return {k:v for k,v in out.items() if not k.endswith('_route')}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for opt in ('mask','redwash','proof','output-dir'):p.add_argument('--'+opt,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.mask,a.redwash,a.proof,a.output_dir),indent=2))
