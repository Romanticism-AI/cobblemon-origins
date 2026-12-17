"""Dry, low-level Ember Scrape footprint beside the reviewed Ashford Channel."""
from __future__ import annotations

import argparse
from collections import defaultdict,deque
from hashlib import sha256
import json
from math import hypot, sin
from pathlib import Path

if __package__:
    from . import ashford_channel as ash
else:
    import ashford_channel as ash
if __package__:
    from . import quarry_drifts as quarry
else:
    import quarry_drifts as quarry
import sparse_world as sparse

ROAD_E=(-997,97,590)
ROAD_W=(-1021,95,586)
EAST=(-991,90,599)
WEST=(-1024,86,601)
FIELD=(-1009,87,614)
SHELTER=(-1017,86,627)
CANDIDATES=((-1004,87,619),(-1012,86,623))
EAST_LINE=(FIELD,(-1005,87,612),(-1001,88,609),(-995,89,607),(-991,90,604),EAST)
WEST_LINE=(FIELD,(-1014,87,617),(-1019,86,616),(-1024,85,612),(-1025,85,607),WEST)
LOOK_LINE=(FIELD,(-1013,87,620),(-1017,86,623),SHELTER)
JOB_ID='ember_scrape'


def distance2(p,q):
    return (p[0]-q[0])**2+(p[2]-q[2])**2


def axis_side(x,z):
    # One broken southern rim, not a circular combat arena.
    return ((x+1008)-(z-620)*.25)


def floor_plan(ashtops):
    lines=[ash.interpolate(p) for p in (EAST_LINE,WEST_LINE,LOOK_LINE)]
    reserved={}
    for line in lines:
        for x,y,z in line:
            if (x,z) in ashtops:raise ValueError('A new retreat line crosses old route columns')
            if (x,z) in reserved and reserved[x,z]!=y:raise ValueError('Retreat control height conflict')
            reserved[x,z]=y
    # Dry habitat pads remain ordinary stone. No entity/trigger is emitted.
    for x,y,z in (FIELD,SHELTER,*CANDIDATES):
        for a in range(x-1,x+2):
            for b in range(z-1,z+2):
                if (a,b) in ashtops or ((a,b) in reserved and reserved[a,b]!=y):
                    raise ValueError('Habitat pad would alter a route or prior source')
                reserved[a,b]=y
    nearest={}
    for (x,z),y in reserved.items():
        radius=6 if z<608 else 11
        for a in range(x-radius,x+radius+1):
            for b in range(z-radius,z+radius+1):
                if (a,b) in ashtops:continue
                d=hypot(a-x,b-z)
                if d>radius+sin(a*.23-b*.11)*1.25:continue
                k=d,x,z,y
                if (a,b) not in nearest or nearest[a,b]>k:nearest[a,b]=k
    top={}
    for (x,z),(d,a,b,y) in nearest.items():
        # Dark windbreak rises only at the remote south; terracotta runnel falls
        # toward the two road paths; no water, lava, campfire or narrow tunnel.
        ripple=sin(x*.21-z*.105)*1.55
        if z>=625:rim=6 if axis_side(x,z)<-5 else 3
        elif z<606:rim=0
        else:rim=-4 if axis_side(x,z)>8 else 2
        level=y-1+round((rim+ripple)*ash.ease((d-2.1)/6.5))
        top[x,z]=reserved[x,z]-1 if (x,z) in reserved else level
    cells={}
    for (x,z),h in top.items():
        side=axis_side(x,z)
        track=(x,z) in reserved
        for y in range(h-5,h+1):
            if y==h:
                if track:mat='polished_tuff' if z<614 else 'tuff'
                elif z>=627:mat='basalt' if side<-4 else 'blackstone'
                elif side>=3:mat='terracotta'
                else:mat='tuff' if sin(x*.42-z*.103)>.1 else 'basalt'
            elif y>=h-1 and z<624:mat='terracotta'
            elif y==h-3 and side<0:mat='calcite'
            else:mat='basalt' if y%3 else 'blackstone'
            cells[x,y,z]=mat
    # Sheltered wall fragments on the outside of the southern path. A broken
    # cantilever does not span either escape route or claim safe mob immunity.
    for x,z in ((-1023,627),(-1022,629),(-1020,630),(-1017,631),(-1016,631),
                (-1012,630),(-1007,629),(-1006,627),(-1003,625)):
        if (x,z) in top and (x,z) not in reserved:
            h=top[x,z]
            for y in range(h+1,h+1+(2 if x%3==0 else 3)):
                cells[x,y,z]='basalt' if y<h+3 else 'blackstone'
    return cells,lines,reserved


def navigate(blocks,source,target,forbid=frozenset()):
    floor=defaultdict(list)
    for x,y,z in blocks:
        if (x,y+1,z) not in blocks and (x,y+2,z) not in blocks:
            floor[x,z].append(y+1)
    if source[1] not in floor[source[0],source[2]]:raise ValueError('Blocked escape origin')
    q=deque([source]);seen={source:None}
    while q and target not in seen:
        x,y,z=q.popleft()
        for a,b in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in floor[a,b]:
                p=a,h,b
                if p in seen or (a,b) in forbid or abs(h-y)>1:continue
                if h>y and (x,y+2,z) in blocks:continue
                if h<y and (a,h+2,b) in blocks:continue
                seen[p]=(x,y,z);q.append(p)
    if target not in seen:raise ValueError(f'Escape target {target} is inaccessible')
    walk=[];p=target
    while p is not None:walk.append(p);p=seen[p]
    return list(reversed(walk))


def open_pad(blocks,site):
    x,y,z=site
    for a in range(x-1,x+2):
        for b in range(z-1,z+2):
            if (a,y-1,b) not in blocks or any((a,y+j,b) in blocks for j in range(3)):
                raise ValueError('3×3 pad fails dry clearance')
    return True


def build_routes(old,oldtop):
    fresh,lanes,_=floor_plan(oldtop)
    if {(x,z) for x,_,z in fresh}&oldtop.keys():raise ValueError('Starter pocket overwrites source')
    e0=ash.exposed_join(oldtop,ROAD_E,EAST);w0=ash.exposed_join(oldtop,ROAD_W,WEST)
    all_blocks=old|fresh
    east=lanes[0]+e0[::-1]
    west=lanes[1]+w0[::-1]
    for r,label in ((east,'east'),(west,'west'),(lanes[2],'shelter')):
        ash.chain(all_blocks,r,label)
    # Independent return proof under the loss of either physical throat. Use
    # opposing lane block, leave shared habitat decision pad free.
    def cross_samples(line):
        pts=[p for p in line if distance2(p,FIELD)>50 and distance2(p,FIELD)<230]
        r=set()
        for x,y,z in pts:
            r.update((x+a,z+b) for a in range(-1,2) for b in range(-1,2))
        return r
    east_alone=navigate(all_blocks,FIELD,ROAD_E,cross_samples(lanes[1]))
    west_alone=navigate(all_blocks,FIELD,ROAD_W,cross_samples(lanes[0]))
    east_reverse=navigate(all_blocks,ROAD_E,FIELD,cross_samples(lanes[1]))
    west_reverse=navigate(all_blocks,ROAD_W,FIELD,cross_samples(lanes[0]))
    for point in (FIELD,SHELTER,*CANDIDATES):open_pad(all_blocks,point)
    for p in CANDIDATES:
        for road,other in ((ROAD_E,lanes[1]),(ROAD_W,lanes[0])):
            navigate(all_blocks,p,road,cross_samples(other))
    return fresh,east,west,lanes[2],{
        'dry_pad_size':3,'vertical_headroom':3,
        'source_join_feet':[e0[-1],w0[-1]],'retreat_steps_with_other_lane_blocked':[len(east_alone)-1,len(west_alone)-1],
        'return_steps_with_other_lane_blocked':[len(east_reverse)-1,len(west_reverse)-1],
        'route_cells_shared_after_decision':len({(x,z) for x,_,z in lanes[0][1:]} & {(x,z) for x,_,z in lanes[1][1:]}),
        'both_suggested_habitat_pads_can_reach_both_road_exits':True,
    }


def sparse_job(geometry,realm_sha,masks):
    grouped=defaultdict(lambda:defaultdict(list))
    for (x,y,z),m in geometry.items():
        grouped[x//16,z//16][x%16,z%16].append((y,m))
    job={'schema':sparse.JOB_SCHEMA,'private_test':True,'job_id':JOB_ID,'mask_sha256':realm_sha,'chunks':[]}
    for (cx,cz),cols in sorted(grouped.items()):
        rows=[]
        for (x,z),v in sorted(cols.items()):
            begin=previous=material=None
            for y,m in sorted(v):
                if previous is not None and (y!=previous+1 or m!=material):
                    rows.append([x,z,begin,previous,material]);begin=None
                if begin is None:begin=y;material=m
                previous=y
            rows.append([x,z,begin,previous,material])
        job['chunks'].append({'realm':'moltres','cx':cx,'cz':cz,'columns':rows})
    sparse.parse_job(job,realm_sha,masks)
    return job


def run(mask,ashford,destination):
    raw=sparse.bounded_read(mask);sha=sha256(raw).hexdigest();masks=sparse.parse_masks(sparse.strict(raw))
    old,tops=quarry.source_ashford(ashford,sha,masks)
    geometry,east,west,shelter,check=build_routes(old,tops)
    job=sparse_job(geometry,sha,masks)
    destination.mkdir(parents=True,exist_ok=False)
    (destination/'Ashford-Ember-Scrape-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    report={'schema':'origins.world-zero.moltres-starter-pocket.v1','name':'Ember Scrape','realm':'moltres',
            'status':'authored_dry_geometry_only_not_installed','level_band_candidate':'1–2',
            'mask_sha256':sha,'prior_ashford_jobs_sha256':quarry.ASHFORD_BANDS_SHA,
            'blocks':len(geometry),'columns':len({(x,z) for x,_,z in geometry}),'chunks':len(job['chunks']),
            'field':FIELD,'bypass_stays_on_existing_ashford_road':True,'quiet_ledge':SHELTER,
            'habitat_candidate_cells':CANDIDATES,'spawn_state':'not_wired','retreat_check':check,
            'east_outbound':east,'west_outbound':west,'shelter_spur':shelter,
            'entities':0,'fluids':0,'rewards':0,'realm_active':False,'server_verified':False,'client_verified':False}
    (destination/'Ashford-Ember-Scrape-Proof.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    return {k:v for k,v in report.items() if k not in ('east_outbound','west_outbound','shelter_spur')}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('mask','ashford','output-dir'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.mask,a.ashford,a.output_dir),indent=2))
