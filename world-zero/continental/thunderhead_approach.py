"""Fulgar to Thunderhead: third dormant Zapdos continental terrain leg."""
import argparse
import gzip
import json
from pathlib import Path
from math import hypot,sin

import continental as continent
import freight_and_outwash as sparse
import fulgar_approach as previous
import reedglass_approach as lower
from moraine_approach import through_surface
from moraine_seam import cross,ease

START=previous.END
END=(1971,143,-918)
CONTACT=(2352,113,213)
JOIN=(2352,113,212)
MAIN=(JOIN,(2360,112,192),(2380,113,160),(2392,113,129),(2425,114,108),
      (2431,115,75),(2465,116,56),(2474,117,23),(2509,118,0),
      (2507,119,-31),(2489,119,-68),(2491,120,-108),(2478,121,-149),
      (2484,121,-195),(2461,122,-226),(2465,123,-274),(2441,124,-320),
      (2435,125,-353),(2419,125,-403),(2391,126,-418),(2357,126,-412),
      (2327,126,-421),(2283,127,-415),(2240,127,-436),(2211,127,-420),
      (2173,127,-428),(2150,128,-426),(2132,129,-459),(2145,130,-483),
      (2164,130,-527),(2200,131,-544),(2203,132,-593),(2231,133,-616),
      (2240,134,-672),(2230,134,-699),(2227,134,-727),(2221,134,-758),
      (2220,134,-774),(2211,135,-809),(2177,135,-839),(2170,136,-880),
      (2148,137,-912),(2154,138,-950),(2130,138,-984),(2106,139,-1008),
      (2075,141,-1014),(2050,142,-982),(2022,142,-975),(1995,143,-948),
      END)
LEE=((2435,125,-353),(2407,124,-369),(2382,123,-392),(2357,126,-412))
LOOK=((2154,138,-950),(2161,140,-962),(2178,141,-971),(2194,141,-974))


def roof_echo(c):
    return c%8 not in (1,2,5)


def build_terrain():
    earlier,water,mid,*_=previous.terrain()
    solids={**earlier,**mid}
    tops=lower.surfaces(solids)
    protected=set(tops)|{(x,z) for x,y,z in water}
    spine,lee,look=map(cross,(MAIN,LEE,LOOK))
    path={**through_surface(tops,START,CONTACT),**spine}
    centers={**spine,**lee,**look}
    closest={}
    for layer,strip in enumerate((spine,lee,look)):
        for (x,z),y in strip.items():
            for u in range(x-16,x+17):
                for v in range(z-16,z+17):
                    if (u,v) in protected:continue
                    d=hypot(u-x,v-z)
                    radius=(12+3.1*sin(x*.046-z*.092)+2.7*sin(z*.183+x*.068))*(1 if layer==0 else .72)
                    if d>radius:continue
                    datum=(d,layer,y,x,z)
                    if (u,v) not in closest or datum<closest[u,v]:closest[u,v]=datum
    new={};newtop={}
    for (x,z),(d,layer,y,u,v) in closest.items():
        p=(x-u)-.45*(z-v)
        stress=7.3 if p>0 else -5.5
        if z<-430:stress=9.4 if p>0 else -7.9
        if layer==1:stress=4.2 if p>0 else -7.2
        if -775<=z<=-726:stress=-11.5 if p>0 else -7.3
        grain=2.4*sin(x*.136+z*.105)*ease((d-2)/10)
        h=round(y-1+stress*ease((d-1.3)/8)+grain)
        if (x,z) in centers:h=centers[x,z]-1
        newtop[x,z]=h
        surface='polished_tuff' if d<=1.35 else ('smooth_basalt' if p>1 else 'tuff')
        if d<2 and -775<=z<=-726:surface='andesite'
        for j in range(h-7,h+1):
            new[x,j,z]=surface if h==j else ('basalt' if (j+int(x*.13)-int(z*.07))%11<7 else 'andesite')
    # Taller faces signal the exposed section; low overhangs are confined
    # to the alternate so the primary high spine keeps its open horizon.
    for (x,z),y in lee.items():
        if roof_echo(z):
            for dx in (1,2,3):
                pos=(x+dx,z)
                if pos not in newtop or pos in centers:continue
                for h in range(newtop[pos]+1,y+5 if dx==3 else y+4):
                    if dx==3 or h>=y+3:new[x+dx,h,z]='basalt'
    for (x,z),y in spine.items():
        if not -774<=z<=-726:continue
        # Preserve the low gorge channel; spread a few stone-footed piers
        # along the dry block span, not a reservoir or an actual fluid job.
        if z%11==0:
            for dx in (-2,2):
                q=(x+dx,z)
                if q not in newtop or q in centers:continue
                for h in range(y-13,y):new[x+dx,h,z]='andesite'
        if z%3!=0:
            for dx in (-2,2):
                q=x+dx,z
                if q in newtop and q not in centers:
                    new[x+dx,y-1,z]='andesite'
                    new[x+dx,y,z]='smooth_basalt'
    if protected&{(x,z) for x,y,z in new}:raise ValueError('Would overwrite a prior authored column')
    return solids,water,new,path,(lee,look)


def report():
    old,water,new,path,extras=build_terrain()
    dry={**old,**new}
    fwd=sparse.vox_walk(dry,START);rev=sparse.vox_walk(dry,END)
    wet=sparse.vox_walk({**dry,**water},START)
    seen_module=sparse.vox_walk(dry,lower.START)
    for g in (fwd,rev,wet):
        for lane in (path,*extras):
            gaps=[(x,y,z) for (x,z),y in lane.items() if (x,y,z) not in g]
            if gaps:raise ValueError(('Disconnected terrain',len(gaps),gaps[:7]))
    if not(fwd[END]==rev[START]==wet[END]):raise ValueError('Route changes with direction or preview water')
    if END not in seen_module:raise ValueError('Stormlee does not reach the final milestone through physical terrain')
    walkline=[]
    for (x,z),y in path.items():
        if walkline:
            X,Y,Z=walkline[-1]
            if abs(x-X)+abs(z-Z)==2:
                elbow=next(((u,h,v) for u,v in ((x,Z),(X,z)) for h in (Y,Y+1,Y-1)
                        if (u,h,v) in fwd and abs(x-u)+abs(z-v)==1 and abs(y-h)<=1),None)
                if elbow is None:raise ValueError('No exact waypoint elbow')
                walkline.append(elbow)
        walkline.append((x,y,z))
    jobs={k.replace('freight_','storm_'):v for k,v in lower.divide(new,path).items()}
    if not all(0<len(v)<70_000 for v in jobs.values()):raise ValueError('Invalid approved job scale')
    return dict(name='Fulgar to Thunderhead',realm='zapdos',status='complete_macro_geometry_not_installed',
        start=START,end=END,old_edge=CONTACT,new_edge=JOIN,
        measured_steps=fwd[END],reverse_steps=rev[START],preview_water_steps=wet[END],
        reference_walk_seconds=round(fwd[END]/continent.PACE,1),
        modeled_track_blocks=1742,modeled_walk_seconds=427.8,
        full_realm_geometry_steps_from_stormlee=seen_module[END],
        full_realm_reference_walk_seconds=round(seen_module[END]/continent.PACE,1),
        earlier_dry_voxels_preserved=len(old),earlier_preview_water_voxels_preserved=len(water),new_dry_voxels=len(new),
        reachable_feet_from_fulgar=len(fwd),sheltered_branch=list(LEE[-1]),top_lookout=list(LOOK[-1]),
        top_lookout_steps=fwd[LOOK[-1]],gorge_crossing='dry_geometry_water_not_installed',
        bands=[dict(id=k,voxels=len(v),chunks=len({(x//16,z//16) for x,y,z in v})) for k,v in jobs.items()],
        route=walkline),jobs


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mask',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--band')
    a=p.parse_args();raw=a.mask.read_bytes()
    mask=gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw
    proof,jobs=report()
    if a.band and a.band not in jobs:p.error('Select one of '+', '.join(jobs))
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Fulgar-Thunderhead-Approach-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    if a.band:
        job=sparse.job_for('zapdos',a.band,jobs[a.band],mask)
        (a.out/f'Thunderhead-{a.band}-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    print({k:v for k,v in proof.items() if k!='route'})


if __name__=='__main__':main()
