"""An authored dry field apron, not a path ribbon, beside Ashford and Ember Scrape."""
from __future__ import annotations

import argparse
from collections import deque
from hashlib import sha256
import json
from math import exp, hypot, sin
from pathlib import Path

import ashford_channel as ash
import ashford_ember_scrape as ember
import quarry_drifts as quarry
import sparse_world as sparse

EMBER_JOB_SHA='ee53d7f726ab8585664bbbf2daf9912f6958889a354bd6f93ebc2bf0f9d42a0d'
ASH_SOURCE=(-1048,94,567)
ASH_GATE=(-1042,106,592)
EMBER_GATE=(-1015,93,638)
CORE=(-1040,94,661)
SHELF=(-1077,99,663)
FAN=(-970,91,675)
RIB=(-1034,94,716)
RING=(-1002,92,703)
POLYGON=((-1087,624),(-1058,609),(-1034,619),(-1025,631),(-1000,628),
         (-978,631),(-947,649),(-938,679),(-950,715),(-975,741),
         (-1005,751),(-1046,746),(-1074,733),(-1097,710),(-1112,682),(-1104,645))
TRACKS=(
    (ASH_GATE,(-1048,103,600),(-1055,100,610),(-1060,98,622),(-1059,95,633),
     (-1050,94,647),CORE),
    (EMBER_GATE,(-1015,93,645),(-1024,93,657),CORE),
    (CORE,(-1052,95,658),(-1066,96,658),SHELF),
    (CORE,(-1021,93,666),(-998,92,669),(-983,91,679),FAN),
    (CORE,(-1044,94,679),(-1044,93,697),RIB),
    (RIB,(-1019,93,709),RING,(-988,92,694),(-981,91,688),FAN),
)
NEIGHBOURS=((-1,0),(1,0),(0,-1),(0,1))
MATERIALS={'basalt':'#424049','blackstone':'#28282d','terracotta':'#987055',
           'tuff':'#6e6559','calcite':'#b3aa8e','clay':'#8b8175',
           'polished_tuff':'#85776c','stone':'#50474b','andesite':'#73706a'}


def inside(x,z,poly=POLYGON):
    x+=.5;z+=.5
    crossing=False
    for (a,b),(u,v) in zip(poly,poly[1:]+poly[:1]):
        if ((b<=z<v) or (v<=z<b)) and x<a+(u-a)*(z-b)/(v-b):
            crossing=not crossing
    return crossing


def hatch(x,z):
    """Dry outwash drain meanders without a submerged cell."""
    return abs(z-(685+9*sin((x+1060)*.047)+5*sin((x+1030)*.084)))


def natural(x,z):
    basin=3.6*exp(-((x+975)**2/1200+(z-686)**2/2200))
    folded=7.6*exp(-((x+1087)**2/750+(z-659)**2/2700))
    south=4.3*exp(-((x+1050)**2/2000+(z-728)**2/680))
    runs=1.9*exp(-hatch(x,z)**2/16)
    waves=1.3*sin(x*.093-z*.102)+1.4*sin(z*.116+x*.052)
    return 92+folded+south-basin-runs+waves


def old_pocket(path,realm_sha,masks):
    raw=sparse.bounded_read(path)
    if sha256(raw).hexdigest()!=EMBER_JOB_SHA:raise ValueError('Expected exact reviewed Ember Scrape geometry')
    _,entries=sparse.parse_job(sparse.strict(raw),realm_sha,masks)
    cells={(c.cx*16+x,y,c.cz*16+z):m for c in entries for (x,y,z),m in c.cells.items()}
    heights={}
    for x,y,z in cells:heights[x,z]=max(y,heights.get((x,z),-64))
    return cells,heights


def build(prior):
    paths=[ash.interpolate(knots) for knots in TRACKS]
    spine={}
    for line in paths:
        for x,y,z in line:
            p=x,z
            if p in prior:raise ValueError(f'Connector would alter a prior surface {p}')
            if p in spine and spine[p]!=y:raise ValueError(f'Conflicting relief controls {p}')
            spine[p]=y
    # Authored surface extends across full polygon, including off-route ground.
    footprint={(x,z) for x in range(-1112,-937) for z in range(609,752) if inside(x,z)}
    profile={}
    for (x,z),y in spine.items():
        for u in range(x-9,x+10):
            for v in range(z-9,z+10):
                d=hypot(u-x,v-z);key=u,v
                if d<=3.6:footprint.add(key)
                if d>9:continue
                candidate=d,x,z,y
                if key not in profile or profile[key]>candidate:profile[key]=candidate
    footprint-=prior.keys()
    feet={}
    for x,z in footprint:
        p=x,z;h=natural(x,z)
        if p in profile:
            d,_,_,y=profile[p]
            h=y+(h-y)*ash.ease((d-1.7)/6.6)
        feet[p]=spine.get(p,round(h))
    raw_edge={p for p in footprint if any((p[0]+a,p[1]+b) not in footprint and (p[0]+a,p[1]+b) not in prior
                                          for a,b in NEIGHBOURS)}
    allowed_aprons={p for p in raw_edge if any(hypot(p[0]-s[0],p[1]-s[2])<=4 for s in (ASH_GATE,EMBER_GATE))}
    # Ravine fingers and natural broken basalt lips project along the unbuilt
    # exterior. No writer can connect or leave the reviewed territorial claims.
    rim=raw_edge-allowed_aprons
    if rim&spine.keys():raise ValueError('A stated foot route touches an uncontrolled exterior edge')
    feet_without_rim=feet.copy()
    interior=footprint-rim
    for x,z in rim:
        nearby=[feet_without_rim[(x+a,z+b)] for a,b in NEIGHBOURS if (x+a,z+b) in interior]
        if nearby:feet[x,z]=max([feet[x,z],*nearby])+4+int((x*31+z*17)%9>=6)
    voxels={}
    for (x,z),h in feet.items():
        dry=hatch(x,z)<2.4
        distance=profile.get((x,z),(99,))[0]
        for y in range(h-7,h):
            if y==h-1:
                if (x,z) in rim:material='basalt' if (x+z)%4 else 'blackstone'
                elif dry and distance>2:material='clay' if (x+z)%4 else 'tuff'
                elif abs(x-(-1035+(z-705)*.7))<1.7 and z>690:material='calcite'
                elif distance<=1.5:material='polished_tuff'
                elif x<-1049 and sin(x*.3+z*.09)>.05:material='basalt'
                elif x>-1000:material='terracotta' if sin(x*.155-z*.178)>.07 else 'tuff'
                else:material='tuff'
            elif y==h-2:
                material='terracotta' if dry or x>-1010 else 'andesite'
            else:
                material=('basalt','blackstone','tuff','terracotta','stone','basalt')[(y+x//5+z//6)%6]
            voxels[x,y,z]=material
    if {(x,z) for x,_,z in voxels}&prior.keys():raise ValueError('Foothills copied a prior owned column')
    return voxels,feet,paths,rim,allowed_aprons


def flood(feet,start):
    k=start[0],start[2]
    if feet.get(k)!=start[1]:raise ValueError('Unknown field foothold')
    seen={k};q=deque([k])
    while q:
        c=q.popleft();h=feet[c]
        for a,b in NEIGHBOURS:
            p=c[0]+a,c[1]+b
            if p in feet and p not in seen and abs(feet[p]-h)<=1:
                seen.add(p);q.append(p)
    return seen


def audit(prior,oldtop):
    blocks,feet,paths,rim,aprons=build(oldtop)
    source_ash=ash.exposed_join(oldtop,ASH_SOURCE,ASH_GATE)
    source_ember=ash.exposed_join(oldtop,ember.SHELTER,EMBER_GATE)
    local={(x,y,z):m for (x,y,z),m in prior.items() if -1117<=x<=-927 and 550<=z<=755}
    local.update(blocks)
    for line,label in ((source_ash+paths[0],'Ashford gate'),(source_ember+paths[1],'Ember gate'),
                       *((p,'field branch') for p in paths[2:])):
        ash.chain(local,line,label)
    points=(CORE,SHELF,FAN,RIB,RING)
    # Measure between mouths on new authored voxels only, so the older
    # highway cannot accidentally satisfy the field-crossing proof.
    across=ember.navigate(blocks,ASH_GATE,EMBER_GATE)
    across_back=ember.navigate(blocks,EMBER_GATE,ASH_GATE)
    edge_steps=len(source_ash)+len(source_ember)
    for p in points:
        ember.navigate(blocks,ASH_GATE,p)
        ember.navigate(blocks,p,EMBER_GATE)
    reachable=flood(feet,CORE)
    leaks=reachable&rim
    if leaks or any((p[0],p[2]) not in reachable for p in (ASH_GATE,EMBER_GATE)):
        raise ValueError(f'Uncontrolled exterior edge or blocked gate: {len(leaks)}')
    walkable_interior=len(set(feet)-rim)
    if len(reachable)<walkable_interior*.84:raise ValueError('Too much reviewed interior became visual-only')
    broad=[]
    for z in range(min(b for a,b in reachable),max(b for a,b in reachable)+1):
        xs=sorted(x for x,v in reachable if v==z)
        if not xs:continue
        longest=current=1
        for a,b in zip(xs,xs[1:]):
            current=current+1 if b==a+1 else 1;longest=max(longest,current)
        broad.append(longest)
    rows=sum(n>=64 for n in broad)
    if rows<28:raise ValueError('Insufficient broad walkable field area')
    proof={'field_cells_reachable':len(reachable),'exterior_rim_cells':len(rim),
           'non_gate_exterior_cells_reached':len(leaks),'gate_apron_exterior_cells':len(aprons),'accessible_gate_apron_exterior_cells':len(reachable&aprons),
           'walkable_interior_ratio':round(len(reachable)/walkable_interior,4),
           'max_contiguous_field_width':max(broad),'rows_with_64_plus_contiguous_feet':rows,
           'road_to_old_pocket_via_new_field_steps':edge_steps+len(across)-1,'old_pocket_to_road_via_new_field_steps':edge_steps+len(across_back)-1,
           'new_gate_joins':[source_ash[-1],source_ember[-1]],
           'sector_waypoints':{'Ash Bowl':CORE,'Basalt Shoulder':SHELF,'Dry Fan':FAN,'Calcite Rib':RIB,'Scoria Swale':RING}}
    return blocks,feet,paths,proof


def render(feet,blocks,points):
    x0=min(x for x,z in feet)-9;z0=min(z for x,z in feet)-8
    w=max(x for x,z in feet)-x0+10;h=max(z for x,z in feet)-z0+14
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {z0} {w} {h}">',
         f'<rect x="{x0}" y="{z0}" width="{w}" height="{h}" fill="#201d24"/>']
    for (x,z),y in sorted(feet.items(),key=lambda a:(a[0][1],a[0][0])):
        color=MATERIALS[blocks[x,y-1,z]]
        svg.append(f'<rect x="{x}" y="{z}" width="1" height="1" fill="{color}"/>')
    for name,(x,y,z) in points.items():
        svg.append(f'<circle cx="{x}" cy="{z}" r="1.5" fill="#f2a563" stroke="#241c21" stroke-width=".4"/>')
        svg.append(f'<text x="{x+2}" y="{z-.5}" font-family="sans-serif" font-size="4" fill="#fff1cc" stroke="#292325" stroke-width=".35" paint-order="stroke">{name}</text>')
    svg.append(f'<text x="{x0+4}" y="{z0+5}" font-family="sans-serif" font-weight="bold" font-size="4" fill="#f8e9cc">SCORIA FOOTHILLS · dry source block view</text></svg>')
    return ''.join(svg)+'\n'


def run(mask,ashford,pocket,output):
    raw=sparse.bounded_read(mask);sha=sha256(raw).hexdigest();masks=sparse.parse_masks(sparse.strict(raw))
    before,oldtop=quarry.source_ashford(ashford,sha,masks)
    existing,pocket_top=old_pocket(pocket,sha,masks)
    if oldtop.keys()&pocket_top.keys():raise ValueError('Prior job scope overlap')
    blocks,feet,paths,evidence=audit(before|existing,oldtop|pocket_top)
    job=ember.sparse_job(blocks,sha,masks);job['job_id']='scoria_field'
    sparse.parse_job(job,sha,masks)
    output.mkdir(parents=True,exist_ok=False)
    (output/'Scoria-Foothills-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    proof={'schema':'origins.world-zero.scoria-foothills.v1','status':'verified_dry_geometry_not_installed',
           'realm':'moltres','mask_sha256':sha,'ashford_source_manifest_sha':quarry.ASHFORD_BANDS_SHA,
           'starter_pocket_source_sha':EMBER_JOB_SHA,'protected_old_columns':len(oldtop)+len(pocket_top),
           'columns':len(feet),'blocks':len(blocks),'chunks':len(job['chunks']),'bounds_xz':(min(x for x,z in feet),min(z for x,z in feet),max(x for x,z in feet),max(z for x,z in feet)),
           'routes':paths,'area_evidence':evidence,'fluids':0,'entities':0,
           'realm_activated':False,'live_runtime':False,'client_verified':False}
    (output/'Scoria-Foothills-Proof.json').write_text(json.dumps(proof,separators=(',',':'))+'\n')
    (output/'Scoria-Foothills-Block-Plan.svg').write_text(render(feet,blocks,evidence['sector_waypoints']))
    return {k:v for k,v in proof.items() if k!='routes'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('mask','ashford','pocket','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.mask,a.ashford,a.pocket,a.output),indent=2))
