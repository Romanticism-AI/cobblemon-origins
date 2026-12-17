"""Galespine Pasture, broad high Zapdos hunt terrain and two pinned dry road stitches."""
import argparse
import gzip
import json
from math import hypot,sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
import reedglass_sluice_l3 as walk
import rushwater_washlands as lowland
import thunderhead_array_l10 as last
from moraine_seam import cross,ease

SOUTH_OLD=(2209,138,-586)
SOUTH_JOIN=(2210,138,-586)
NORTH_OLD=(2252,143,-672)
NORTH_JOIN=(2253,143,-672)
WEST=(2228,143,-581)
EAST=(2393,149,-608)
CORE=(2319,148,-596)
SCOPE=(2206,-706,2420,-538)
SOUTH=(SOUTH_JOIN,(2219,139,-585),(2223,141,-582),WEST,(2245,143,-577),
       (2263,145,-570),(2280,146,-571),(2299,147,-580),CORE)
NORTH=(NORTH_JOIN,(2270,143,-668),(2289,144,-655),(2302,145,-642),
       (2313,145,-628),(2315,147,-614),CORE)
CREST=(WEST,(2247,144,-588),(2277,146,-583),(2301,147,-587),CORE,
       (2340,149,-592),(2365,149,-599),(2380,150,-601),EAST)
LEE=((2280,146,-571),(2284,145,-556),(2301,144,-552),(2323,144,-565),
     (2339,145,-572),(2355,146,-583),(2365,149,-599))


def lobe(x,z):
    return min(
      ((x-2263+.38*(z+585))/48)**2+((z+585)/42)**2,
      ((x-2321-.53*(z+610))/67)**2+((z+610)/63)**2,
      ((x-2371+.31*(z+604))/45)**2+((z+604)/37)**2,
      ((x-2291-.44*(z+645))/43)**2+((z+645)/36)**2
      )+.051*sin(x*.171-z*.159)+.031*sin(x*.309+z*.213)


def lee_vale(x,z):
    v=-566+12*sin((x-2260)*.039)
    return abs(z-v)


def ground():
    prior,wet,array=last.build()
    old={**prior,**array}
    previous={(x,z) for x,y,z in {*old,*wet}}
    assert SCOPE[1]<SCOPE[3]<0<lowland.SCOPE[1]  # The separate lower wetland build is outside this reserve.
    lanes=[cross(k) for k in (SOUTH,NORTH,CREST,LEE)]
    all_paths={p:y for l in lanes for p,y in l.items()}
    if previous&set(all_paths):raise ValueError(('A new path crosses older terrain',sorted(previous&set(all_paths))[:8]))
    new={}
    x0,z0,x1,z1=SCOPE
    for z in range(z0,z1+1):
        for x in range(x0,x1+1):
            if (x,z) in previous:continue
            ds,level=min((hypot(x-u,z-v),h) for (u,v),h in all_paths.items())
            if lobe(x,z)>1 and ds>6.5:continue
            v=lee_vale(x,z)
            # Dry gullies descend between diagonal cooling joints. The closed
            # lower washland scheme is not reused here; exposed crags stay dry.
            ridge=5.1*ease((abs(z+601)-4)/32)
            roll=2.6*sin(x*.071-z*.127)+1.6*sin(z*.194+x*.108)
            h=148+ridge+roll-6.7*ease((16-v)/15)
            h=round(level-1+(h-(level-1))*ease((ds-1.75)/9.3))
            if (x,z) in all_paths:h=all_paths[x,z]-1
            rock=sin((x*.74+z)*.132)+sin(x*.173-z*.17)*.35
            top='polished_tuff' if ds<1.4 else ('tuff' if v<9 else ('basalt' if rock>.17 else 'andesite'))
            for y in range(h-5,h+1):
                new[x,y,z]=top if y==h else ('stone' if y<h-2 else ('basalt' if rock>.45 else 'tuff'))
    # Distinct tilted rock ribs provide lee-side cover without fencing the grassland.
    for x,z,h in [(2244,-595,4),(2263,-606,3),(2277,-612,4),(2297,-626,5),
                  (2327,-638,6),(2339,-645,5),(2356,-635,3),(2391,-615,4),
                  (2315,-560,3),(2336,-558,4),(2348,-573,3)]:
        for u,v,a in ((x,z,h),(x+1,z-1,h-1),(x+3,z-2,h-2)):
            if (u,v) in all_paths:continue
            top=max([y for y in range(130,161) if (u,y,v) in new],default=None)
            if top is None:continue
            for j in range(1,a+1):new[u,top+j,v]='smooth_basalt' if j<a else 'basalt'
    if previous&{(x,z) for x,y,z in new}:raise ValueError('Field writes across untouched ground')
    return old,wet,new,lanes


def cross_check_staged(candidate,root):
    """Optional detection of overlap with also-authored canonical realm/neutral job roots."""
    cols={(x,z) for x,y,z in candidate}
    if not root.is_dir():raise ValueError('Expected a populated canonical prior job directory')
    total=0
    for p in sorted(root.rglob('*.json')):
        q=json.loads(p.read_text())
        if q.get('schema') not in ('origins.world-zero.sparse-job.v1','origins.world-zero.neutral-job.v1'):continue
        if q.get('job_id')=='galespine_field':continue
        total+=1
        for c in q['chunks']:
            for x,z,*_ in c['columns']:
                if (x+c['cx']*16,z+c['cz']*16) in cols:
                    raise ValueError(('Canonical staged geometry overlap',p.name))
    if not total:raise ValueError('Requested prior directory has no sparse or neutral jobs')
    return total


def verify(raw,prior_root=None):
    old,water,new,lanes=ground()
    owner,_=geo.ownership(json.loads(geo.PLAN.read_text()))
    if any(geo.realm_at(owner,x,z)!='zapdos' for x,y,z in new):
        raise ValueError('Galespine field outside Zapdos')
    total=cross_check_staged(new,prior_root) if prior_root is not None else 0
    dry={**old,**new}
    field=walk.vox_dist(new,WEST)
    on=walk.vox_dist(dry,CORE)
    wet=walk.vox_dist({**dry,**water},CORE)
    for path in lanes:
        bad=[(x,y,z) for (x,z),y in path.items() if (x,y,z) not in on or (x,y,z) not in wet]
        if bad:raise ValueError(('Galespine route is not reciprocal with prior route',bad[:6]))
    if not all(p in on and p in wet for p in (SOUTH_JOIN,NORTH_JOIN,SOUTH_OLD,NORTH_OLD,EAST,WEST)):
        raise ValueError('Missing field or road interface')
    if EAST not in field or EAST[0]-WEST[0]+1<130:raise ValueError('Surface is not a broad reachable field')
    if len({(x,z) for x,y,z in field})<10_000:raise ValueError('Side terrain too narrow')
    blocked={p:b for p,b in dry.items() if not(2204<=p[0]<=2221 and -590<=p[2]<=-580)}
    back=walk.vox_dist(blocked,CORE)
    if SOUTH_JOIN in back or NORTH_OLD not in back:raise ValueError('No alternate egress with south connection closed')
    marked=[]
    transit={p for l in lanes for p in l}
    for x,y,z in field:
        if 2310<=x<=2358 and -632<=z<=-607 and (x+z)%3==0 and all((x+u,z+v) not in transit for u in (-1,0,1) for v in (-1,0,1)):
            marked.append((x,y,z))
    marked.sort()
    job=sparse.job_for('zapdos','galespine_field',new,raw)
    return job,dict(name='Galespine Pasture',status='authored_late_hunt_topography_no_spawns_no_install',realm='zapdos',level_band=[7,10],
        south_contact=[SOUTH_OLD,SOUTH_JOIN],north_contact=[NORTH_OLD,NORTH_JOIN],span_endpoints=[WEST,EAST],
        exact_span_blocks=EAST[0]-WEST[0]+1,foot_steps_across_new_surface=field[EAST],
        exact_new_reachable_columns=len({(x,z) for x,y,z in field}),candidate_habitat_ground=marked,
        core_to_north_road_steps_with_south_cut=back[NORTH_OLD],
        verified_contacts_dry_with_prior_preview=True,new_voxels=len(new),chunks=len(job['chunks']),
        preserved_early_and_earlier_dungeon_voxels=len(old),prior_staged_jobs_checked=total)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mask',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--prior-root',type=Path)
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    j,r=verify(raw,a.prior_root);a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Galespine-Pasture-Sparse-Job.json').write_text(json.dumps(j,separators=(',',':'))+'\n')
    (a.out/'Galespine-Pasture-Proof.json').write_text(json.dumps(r,indent=2)+'\n')
    print({**r,'candidate_habitat_ground':len(r['candidate_habitat_ground'])})


if __name__=='__main__':main()
