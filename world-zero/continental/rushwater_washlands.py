"""Rushwater Washlands: broad canonical Zapdos side terrain and two existing contacts."""
import argparse
import gzip
import json
from math import hypot,sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
from moraine_seam import cross,ease
import rushwater_flats as flats
import reedglass_sluice_l3 as geom

FIELD='Rushwater Washlands'
ROAD_OLD=(874,69,610)
ROAD_JOIN=(874,69,609)
FLATS_OLD=(936,69,562)
FLATS_JOIN=(936,69,561)
SCOPE=(810,477,1009,609)
TARGET=(912,71,527)
WEST=(828,72,524)
EAST=(980,71,523)
ROAD=(ROAD_JOIN,(877,70,600),(872,70,586),(875,70,573),(885,71,564),
      (885,71,550),(893,71,537),TARGET)
FLATS=(FLATS_JOIN,(936,70,550),(931,70,538),(924,71,531),TARGET)
UPPER=(WEST,(843,72,522),(861,72,517),(878,73,516),(893,73,510),(907,73,511),
       (927,73,506),(947,72,512),(967,72,516),EAST)
CORE=(WEST,(845,72,529),(866,71,528),(881,71,532),(894,71,530),TARGET,
      (933,71,528),(951,71,532),(967,71,530),EAST)
MATERIALS={'stone','clay','basalt','tuff','andesite','polished_tuff','polished_andesite'}
WATERLINE=65


def lens(x,z):
    # Overlapping slanted alluvial lobes, not a rectangle or a single ellipse.
    a=((x-856+.41*(z-529))/41)**2+((z-529)/38)**2
    b=((x-913-.53*(z-532))/63)**2+((z-532)/51)**2
    c=((x-970+.38*(z-532))/38)**2+((z-532)/30)**2
    d=((x-886-.19*(z-563))/37)**2+((z-563)/27)**2
    return min(a,b,c,d)+.052*sin(x*.282+z*.194)+.033*sin(x*.087-z*.203)


def swale(x,z):
    # A longer rain-swale and a small cutoff pocket. Neither touches the freight spine.
    a=((x-878-7*sin(z*.137))/12.4)**2+((z-548)/13.1)**2
    b=((x-953+.39*(z-545))/10.2)**2+((z-546)/8.8)**2
    return min(a,b)


def terrain():
    older,old_water,hunt,hunt_water,*_=flats.build()
    prior={**older,**hunt}
    wet_prior={**old_water,**hunt_water}
    reserved={(x,z) for x,y,z in {*prior,*wet_prior}}
    paths=[cross(v) for v in (ROAD,FLATS,UPPER,CORE)]
    lane={k:v for path in paths for k,v in path.items()}
    if reserved&set(lane):raise ValueError(('New contour crosses an older stage',sorted(reserved&set(lane))[:8]))
    x0,z0,x1,z1=SCOPE
    top={};dry={};water={}
    for z in range(z0,z1+1):
        for x in range(x0,x1+1):
            if (x,z) in reserved:continue
            d,grade=min((hypot(x-u,z-v),h) for (u,v),h in lane.items())
            if lens(x,z)>1 and d>6.5:continue
            g=swale(x,z);hold=g<.89 and d>2.5
            if hold:
                h=60+int(g>.45)
            else:
                natural=(70.3+1.5*sin(x*.051+z*.081)+1.4*sin(z*.131-x*.101)+
                         (3.5*ease((520-z)/24) if z<520 else -.85*ease((z-534)/27)))
                y=natural-3.9*ease((1.55-g)/1.12)
                if g<1.55:y=max(y,WATERLINE+1)
                h=round(grade-1+(y-(grade-1))*ease((d-1.4)/6))
            if (x,z) in lane:h=lane[x,z]-1
            top[x,z]=h
            surface='clay' if hold or g<1.6 else ('polished_tuff' if d<1.6 else 'tuff')
            if z<521 and d>4 and sin(x*.18-z*.2)>.55:surface='basalt'
            if d>3 and surface=='tuff' and sin((x+z)*.19)>.58:surface='andesite'
            for y in range(h-5,h+1):dry[x,y,z]=surface if y==h else ('stone' if y<h-1 else 'andesite')
            if hold:
                for y in range(h+1,WATERLINE+1):water[x,y,z]='water'
    # Short exposed basalt bosses, tapering with the originally raised north shore.
    for x,z,n in [(856,507,3),(864,505,2),(892,496,3),(903,492,4),(942,495,3),
                  (959,499,4),(970,502,3),(967,550,2),(876,558,2),(907,553,3)]:
        for u,v,h in ((x,z,n),(x+1,z+1,n-1),(x+2,z+1,n-2)):
            if (u,v) in lane or (u,v) not in top or swale(u,v)<1.5:continue
            for y in range(top[u,v]+1,top[u,v]+max(0,h)+1):dry[u,y,v]='basalt'
    # Put a dry clay liner exactly on each otherwise exposed side or bottom.
    for x,y,z in water:
        for q in ((x,y-1,z),(x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1)):
            if q not in water and q not in dry:
                if (q[0],q[2]) in reserved:raise ValueError('Liner would touch an older field')
                dry[q]='clay'
    if reserved&{(x,z) for x,y,z in {*dry,*water}}:raise ValueError('Washlands overwrite earlier built terrain')
    if set(dry)&set(water):raise ValueError('Dry job intersects retained pool')
    return prior,wet_prior,dry,water,paths


def verify(raw):
    old,wet_old,new,water,paths=terrain()
    owners,_=geo.ownership(json.loads(geo.PLAN.read_text()))
    if not all(geo.realm_at(owners,x,z)=='zapdos' for x,y,z in {*new,*water}):
        raise ValueError('The widened land exceeds the realm allocation')
    dry={**old,**new}
    on=geom.vox_dist(dry,TARGET); wet=geom.vox_dist({**dry,**wet_old,**water},TARGET)
    for leg in paths:
        if not all((x,y,z) in on and (x,y,z) in wet for (x,z),y in leg.items()):
            raise ValueError(('A dry/wet path is not exact',[(x,y,z) for (x,z),y in leg.items() if (x,y,z) not in on or (x,y,z) not in wet][:10]))
    for k in (ROAD_OLD,FLATS_OLD,ROAD_JOIN,FLATS_JOIN,WEST,EAST):
        if k not in on or k not in wet:raise ValueError(('No exact dry or wet contact',k))
    # Prove geographic spread from marked banks in the actual voxel graph,
    # not from the bounding box. East-West must be connected without old land.
    standalone=geom.vox_dist(new,WEST)
    if EAST not in standalone or EAST[0]-WEST[0]+1<130:
        raise ValueError('Narrow authoring corridor is not a broad physically connected field')
    wash_foot=[(x,y,z) for x,y,z in standalone if new.get((x,y-1,z)) in MATERIALS]
    if len({(x,z) for x,y,z in wash_foot})<9_000:raise ValueError('Not enough walkable side terrain')
    job=sparse.job_for('zapdos','rushwater_widen',new,raw)
    return job,dict(schema='origins.world-zero.retained-water-preview.v1',private_test=True,
         realm='zapdos',mask_sha256=job['mask_sha256'],source_cells=[list(v) for v in sorted(water)]),dict(
        name=FIELD,realm='zapdos',status='authored_broad_side_field_no_runtime_no_install',bounds=SCOPE,
        old_road_join=[ROAD_OLD,ROAD_JOIN],old_flats_join=[FLATS_OLD,FLATS_JOIN],measured_width_endpoints=[WEST,EAST],
        connected_east_west_span=EAST[0]-WEST[0]+1,actual_east_west_steps=standalone[EAST],
        exact_new_reachable_columns=len({(x,z) for x,y,z in wash_foot}),new_dry_voxels=len(new),
        retained_water_preview_voxels=len(water),untouched_old_dry_voxels=len(old),untouched_old_water_preview_voxels=len(wet_old),
        verified_wet_and_dry_contacts=True,chunks=len(job['chunks']))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mask',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    j,w,r=verify(raw);a.out.mkdir(parents=True,exist_ok=True)
    for name,data in [('Sparse-Job',j),('Retained-Water-Preview',w),('Proof',r)]:
        (a.out/f'Rushwater-Washlands-{name}.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    print(r)


if __name__=='__main__':main()
