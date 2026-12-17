"""Blackglass Hoist: dry L6 chamber terrain on the canonical Moltres corridor."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path

import ashford_channel as ash
import ashford_ember_scrape as terrain
import kilnward_switchbacks as kiln
import sparse_world as sparse

MILESTONE=kiln.START
ENTRY=(-1204,102,2075)
RETURN=(-1175,101,2071)
ROOMS=(
    ('anchor_gallery',(-1208,101,2053),8,7,5),
    ('counterweight',(-1223,96,2024),10,9,8),
    ('hoist_cradle',(-1198,92,1991),12,10,7),
)
MAIN=(ENTRY,(-1204,102,2071),(-1208,101,2067),ROOMS[0][1],
      (-1215,101,2048),(-1219,101,2044),(-1221,99,2039),(-1221,97,2035),(-1223,96,2033),ROOMS[1][1],
      (-1223,96,2015),(-1221,96,2012),(-1219,95,2008),(-1214,94,2003),
      (-1210,92,2000),(-1207,92,1999),ROOMS[2][1])
STAIR=(RETURN,(-1173,101,2068),(-1175,101,2063),(-1179,100,2056),(-1183,99,2047),
       (-1181,98,2036),(-1183,97,2025),(-1179,96,2013),(-1178,95,2002),
       (-1180,94,1992),(-1183,93,1988))
SPURS=(
    (ROOMS[0][1],(-1200,101,2053),(-1195,101,2053),(-1188,100,2054),(-1179,100,2056)),
    (ROOMS[1][1],(-1213,96,2024),(-1209,96,2025),(-1198,97,2023),(-1183,97,2025)),
    (ROOMS[2][1],(-1186,92,1991),(-1185,92,1990),(-1183,93,1988)),
)
ANCHORS={'entry':ENTRY,'prepare':ROOMS[0][1],'test':ROOMS[1][1],'combine':ROOMS[2][1],
         'guardian':(-1195,92,1990),'return':RETURN}
KILNWARD_SHA='75a0b8eb5864ec39e6d0c4eb4ab296909cb89886cda7eddc1c1e4f26076f00b5'
EDGES=((-1,0),(1,0),(0,-1),(0,1))


def load_kiln(folder,sha,masks):
    files=[p for p in sorted(folder.glob('*.json')) if p.name!='kilnward-proof.json']
    manifest=[(f.name,sha256(f.read_bytes()).hexdigest()) for f in files]
    if sha256(json.dumps(manifest,separators=(',',':')).encode()).hexdigest()!=KILNWARD_SHA:
        raise ValueError('Expected all 18 unchanged Kilnward jobs')
    out={}
    for f in files:
        _,parts=sparse.parse_job(sparse.strict(sparse.bounded_read(f)),sha,masks)
        for c in parts:
            for (x,y,z),m in c.cells.items():
                p=c.cx*16+x,y,c.cz*16+z
                if p in out:raise ValueError('Existing Kilnward cell overlap')
                out[p]=m
    top={}
    for x,y,z in out:top[x,z]=max(top.get((x,z),-64),y)
    return out,top


def shape(i,room):
    _,(x,y,z),a,b,_=room
    pts={}
    for u in range(-a,a+1):
        for v in range(-b,b+1):
            if i==0:
                # Two nested stair-cut bench corners.
                include=abs(u)+abs(v)<=a+b-3 and (u<=3 or v>=-2)
            elif i==1:
                # Offset set of vaulted counterweight boxes with cross space.
                include=abs(u)+abs(v)<=a+b-4 and not (-8<=u<=-5 and 1<=v<=4)
            else:
                # Broad rounded cradle with paired wall abutments.
                include=abs(u)+abs(v)<=a+b-5 and not (u<-7 and -2<=v<=1)
            if include:pts[x+u,z+v]=y
    return pts


def compiled(prior):
    floor={};zone={};rooms={}
    for i,room in enumerate(ROOMS):
        name=room[0];cells=shape(i,room)
        if set(cells)&(floor.keys()|prior.keys()):raise ValueError('Room overlaps existing or adjacent footprint')
        floor.update(cells);zone.update((k,name) for k in cells);rooms[name]=set(cells)
    lanes=[ash.interpolate(s) for s in (MAIN,STAIR,*SPURS)]
    centers={}
    for lane in lanes:
        for x,y,z in lane:
            p=x,z
            if p in prior:raise ValueError(f'New foot route crosses the previous spine at {p}')
            if (p in floor and floor[p]!=y) or (p in centers and centers[p]!=y):
                raise ValueError(f'Grade conflict {p} ({y}, existing {floor.get(p)}, center {centers.get(p)})')
            centers[p]=y
    for k,y in centers.items():
        if k not in floor:floor[k]=y;zone[k]='gallery'
    # Room chambers stay wide; the return floor has a continuous three-wide step.
    for lane in lanes:
        for x,y,z in lane:
            for a,b in EDGES:
                p=(x+a,z+b)
                if p not in floor and p not in prior:floor[p]=y;zone[p]='gallery'
    roofs={c[0]:c[-1] for c in ROOMS}
    sky={(x,z) for x,z in floor if z>=2068}
    shafts={(-1210,2050),(-1210,2051),(-1226,2019),(-1225,2019),(-1201,1987),(-1200,1987)}
    solids={}
    for (x,z),feet in floor.items():
        name=zone[x,z];rh=roofs.get(name,4)
        for y in range(feet-7,feet):
            if y==feet-1:
                if name=='anchor_gallery':mat='andesite' if z%5 else 'calcite'
                elif name=='counterweight':mat='polished_tuff' if x%6 else 'blackstone'
                elif name=='hoist_cradle':mat='blackstone' if (x+z)%11 else 'obsidian'
                else:mat='tuff' if z%5 else 'smooth_basalt'
            else:
                mat=('basalt','tuff','blackstone','stone','terracotta','basalt','tuff')[(y+x//4+z//4)%7]
            solids[x,y,z]=mat
        if (x,z) in sky:continue
        if (x,z) not in shafts:
            for y in range(feet+rh,feet+rh+2):
                solids[x,y,z]='obsidian' if name=='hoist_cradle' and x%4==0 else 'basalt'
        for a,b in EDGES:
            p=(x+a,z+b)
            if p in floor or p in prior:continue
            for y in range(feet-5,feet+rh+2):
                mat='blackstone' if name=='hoist_cradle' else ('polished_tuff' if y>=feet and y%3==0 else 'basalt')
                solids[p[0],y,p[1]]=mat
    if {(x,z) for x,_,z in solids}&prior.keys():raise ValueError('Preserved source column written')
    return solids,lanes,rooms,floor,shafts


def audit(old,tops):
    new,lanes,rooms,floor,shafts=compiled(tops)
    left=ash.exposed_join(tops,MILESTONE,ENTRY)
    right=ash.exposed_join(tops,MILESTONE,RETURN)
    grid={(x,y,z):v for (x,y,z),v in old.items() if -1249<=x<=-1157 and 1974<=z<=2110}
    grid.update(new)
    main=left+lanes[0];egress=lanes[1][::-1]+right[::-1]
    for route,label in ((main,'normal entry'),(egress,'return'),*((r,'emergency stair link') for r in lanes[2:])):
        ash.chain(grid,route,label)
    # Distinct main stair failures near the outdoor mouth and deep lift approach.
    chokes={(x,z) for x,z in floor if (x<=-1202 and 2062<=z<=2066)
             or (x<=-1216 and 2036<=z<=2041) or (x<=-1212 and 2007<=z<=2012)}
    mouth=RETURN[0],RETURN[2]
    interior={(x,z) for x,_,z in new}
    indoors_only=set(tops)|chokes
    outdoors_only=interior-{mouth}
    out=terrain.navigate(grid,RETURN,MILESTONE,outdoors_only)
    back=terrain.navigate(grid,MILESTONE,RETURN,outdoors_only)
    summary=[]
    for room,pt,a,b,roof in ROOMS:
        t=rooms[room];x,y,z=pt
        if (x,y+roof,z) not in new:raise ValueError('Room is not roofed over its center')
        covered=sum(any((u,floor[u,v]+k,v) in new for k in range(4,10)) for u,v in t)
        if covered*100<len(t)*90:raise ValueError('Insufficient actual chamber cover')
        terrain.open_pad(grid,pt)
        outward=terrain.navigate(grid,pt,RETURN,indoors_only)
        inward=terrain.navigate(grid,RETURN,pt,indoors_only)
        summary.append({'id':room,'feet':pt,'interior_floor_cells':len(t),'roofed_columns':covered,
                        'roof_height_above_feet':roof,'retreat_steps_when_main_blocked':len(outward)+len(out)-2,
                        'reverse_steps_when_main_blocked':len(inward)+len(back)-2})
    if len(set(ANCHORS.values()))!=6:raise ValueError('Connected role positions must be independent')
    for role,pt in ANCHORS.items():
        ash.chain(grid,[pt],role)
        terrain.navigate(grid,pt,MILESTONE)
    terrain.open_pad(grid,ANCHORS['guardian'])
    return new,summary,main,egress,lanes[2:],[left[-1],right[-1]],len(shafts)


def run(mask,quarry_jobs,kiln_jobs,output):
    raw=sparse.bounded_read(mask);sha=sha256(raw).hexdigest();masks=sparse.parse_masks(sparse.strict(raw))
    old_a,top_a=kiln.load_quarry(quarry_jobs,sha,masks)
    old_b,top_b=load_kiln(kiln_jobs,sha,masks)
    if top_a.keys()&top_b.keys():raise ValueError('Previous corridor source files overlap')
    new,rooms,main,exit_path,links,joins,vents=audit(old_a|old_b,top_a|top_b)
    job=terrain.sparse_job(new,sha,masks);job['job_id']='blackglass_l6'
    sparse.parse_job(job,sha,masks)
    output.mkdir(parents=True,exist_ok=False)
    (output/'Blackglass-Hoist-L6-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    info={'schema':'origins.world-zero.blackglass-physical-interior.v1','status':'verified_dry_voxels_not_installed',
          'realm':'moltres','level_candidate':6,'mask_sha256':sha,
          'prior_source_manifest_shas':[kiln.QUARRY_JOB_SHA,KILNWARD_SHA],
          'protected_existing_columns':len(top_a)+len(top_b),
          'continental_milestone':MILESTONE,'entry':ENTRY,'return_mouth':RETURN,'source_road_joins':joins,
          'anchors':ANCHORS,'anchor_test':'six exact feet with connected clearance; guardian has 3x3x3 pad',
          'chambers':rooms,'main_route':main,'return_route':exit_path,'room_return_spurs':links,'roof_vent_cells':vents,
          'blocks':len(new),'columns':len({(x,z) for x,_,z in new}),'chunks':len(job['chunks']),
          'fluids':0,'entities':0,'live_runtime':False,'client_verified':False,'realm_activated':False}
    (output/'Blackglass-Hoist-L6-Proof.json').write_text(json.dumps(info,separators=(',',':'))+'\n')
    return {k:v for k,v in info.items() if not k.endswith(('_route','_spurs'))}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for a in ('mask','quarry','kilnward','output'):p.add_argument('--'+a,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.mask,a.quarry,a.kilnward,a.output),indent=2))
