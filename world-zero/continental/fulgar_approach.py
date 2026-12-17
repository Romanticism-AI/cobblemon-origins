"""Reedglass to Fulgar continental terrain. Private sparse jobs, no installation."""
import argparse
import gzip
import json
from math import hypot,sin
from pathlib import Path

import continental as c
import freight_and_outwash as f
import reedglass_approach as r
from moraine_seam import cross,ease
from moraine_approach import through_surface

START=r.END
CONTACT=(1568,71,687)
JOIN=(1568,71,688)
END=(2352,104,224)
MAIN=(JOIN,(1576,72,712),(1603,72,744),(1636,73,764),(1676,74,773),
      (1701,76,808),(1738,77,812),(1776,79,855),(1790,79,901),(1814,80,918),
      (1854,81,906),(1902,83,920),(1946,83,906),(1988,84,924),(2020,84,905),
      (2071,85,899),(2126,87,906),(2173,88,918),(2212,89,885),(2240,90,860),
      (2248,91,816),(2298,93,791),(2309,94,754),(2343,94,728),(2391,94,729),
      (2419,95,694),(2384,95,674),(2360,95,637),(2300,96,636),(2270,96,607),
      (2218,97,582),(2232,99,555),(2260,99,537),(2253,99,491),(2281,100,472),
      (2302,102,430),(2287,103,387),(2309,102,352),(2318,103,300),(2340,104,280),
      (2331,104,252),END)
ALT=((1776,79,855),(1800,81,853),(1825,83,875),(1843,83,886),(1854,81,906))
BENCH=((2212,89,885),(2203,90,868),(2186,91,857),(2168,92,849))


def terrain():
    legacy_dry,retained,prior,*_=r.build_terrain()
    dry={**legacy_dry,**prior}
    old_top=r.surfaces(dry)
    reserved=set(old_top)|{(x,z) for x,y,z in retained}
    main,alt,bench=map(cross,(MAIN,ALT,BENCH))
    exact={**main,**alt,**bench}
    cut={}
    for key,seq in enumerate((main,alt,bench)):
        for (x,z),y in seq.items():
            for u in range(x-17,x+18):
                for v in range(z-17,z+18):
                    if (u,v) in reserved:continue
                    d=hypot(u-x,v-z)
                    width=11+3.4*sin(x*.038-z*.058)+2.3*sin((x+z)*.219)
                    if key>0:width*=.72
                    if d>width:continue
                    val=(d,key,y,x,z)
                    if (u,v) not in cut or val<cut[u,v]:cut[u,v]=val
    tops={};new={}
    for (x,z),(d,k,y,u,v) in cut.items():
        side=(.79*(z-v)+.64*(x-u)) if z>741 else ((x-u)-.41*(z-v))
        slope=(7.1 if side>0 else -5.4) if z>800 else (10.2 if side>0 else -6.8)
        if k:slope=-5.2 if side<0 else 4.2
        pulse=2.25*sin(x*.135-z*.107)*ease((d-2)/8)
        h=round(y-1+slope*ease((d-1.5)/8.5)+pulse)
        if (x,z) in exact:h=exact[x,z]-1
        tops[x,z]=h
        top='polished_tuff' if d<=1.55 else ('basalt' if side>0 or sin(x*.082-z*.12)>.52 else 'andesite')
        for j in range(h-7,h+1):
            band=(j+int(x*.07)-int(z*.035))%12
            new[x,j,z]=top if h==j else ('tuff' if band<3 else ('andesite' if band<6 else 'basalt'))
    # Cooling joints follow related fracture orientations rather than repeating paired gates.
    for x,z,h in [(1659,756,3),(1724,806,5),(1804,899,6),(1947,901,4),(2078,888,4),
                  (2243,846,5),(2313,749,7),(2360,640,4),(2253,487,6),(2314,366,5)]:
        for X,Z,g in ((x,z,h),(x+1,z-1,h-1),(x+2,z-2,h-3)):
            if (X,Z) in exact or (X,Z) not in tops:continue
            y=tops[X,Z]
            for i in range(1,g+1):new[X,y+i,Z]='basalt' if i<g else 'tuff'
    if reserved&{(x,z) for x,y,z in new}:raise ValueError('Reedglass earlier jobs would be overwritten')
    contact=through_surface(old_top,START,CONTACT)
    return dry,retained,new,{**contact,**main},(alt,bench)


def prove():
    prev,water,new,main,spurs=terrain()
    dry={**prev,**new}
    cw=f.vox_walk({**dry,**water},START)
    fwd=f.vox_walk(dry,START)
    reverse=f.vox_walk(dry,END)
    for seen in (cw,fwd,reverse):
        for path in (main,*spurs):
            bad=[(x,y,z) for (x,z),y in path.items() if (x,y,z) not in seen]
            if bad:raise ValueError(('Unable to walk authored path',len(bad),bad[:8]))
    steps=fwd[END]
    if reverse[START]!=steps or cw[END]!=steps:raise ValueError('Route depends on direction or retained water')
    # Dict-based paint de-duplicates repeated corner cells. The walkline
    # restores any such elbow as a physically verified intermediate step.
    route=[]
    for (x,z),y in main.items():
        if route:
            X,Y,Z=route[-1]
            if abs(x-X)+abs(z-Z)==2:
                elbow=next(((u,h,v) for u,v in ((x,Z),(X,z)) for h in (Y,Y+1,Y-1)
                        if (u,h,v) in fwd and abs(x-u)+abs(z-v)==1 and abs(y-h)<=1),None)
                if elbow is None:raise ValueError('No exact elbow for visual route')
                route.append(elbow)
        route.append((x,y,z))
    raw_groups=r.divide(new,main)
    groups={k.replace('freight_','basalt_'):v for k,v in raw_groups.items()}
    if not all(0<len(v)<70_000 for v in groups.values()):raise ValueError('Invalid write budget')
    return dict(name='Reedglass to Fulgar',status='complete_macro_geometry_not_installed',
        realm='zapdos',start=START,end=END,connection=[CONTACT,JOIN],physical_steps=steps,
        reverse_steps=reverse[START],preview_water_steps=cw[END],
        with_water_same_path=True,modeled_walk_s=398.4,modeled_track_blocks=1653,
        walk_reference_s=round(steps/c.PACE,1),prior_dry_voxels=len(prev),
        prior_retained_preview_water=len(water),new_dry_voxels=len(new),
        bench=list(BENCH[-1]),bench_steps=fwd[BENCH[-1]],total_reachable_feet_from_reedglass=len(fwd),
        bands=[dict(id=k,voxels=len(v),chunks=len({(x//16,z//16) for x,y,z in v})) for k,v in groups.items()],
        route=route),groups


def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--mask',type=Path,required=True);arg.add_argument('--out',type=Path,required=True);arg.add_argument('--band')
    opt=arg.parse_args();data=opt.mask.read_bytes()
    mask=gzip.decompress(data) if data[:2]==b'\x1f\x8b' else data
    report,groups=prove()
    if opt.band and opt.band not in groups:arg.error('Select one of '+', '.join(groups))
    opt.out.mkdir(parents=True,exist_ok=True)
    (opt.out/'Reedglass-Fulgar-Approach-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    if opt.band:
        job=f.job_for('zapdos',opt.band,groups[opt.band],mask)
        (opt.out/f'Fulgar-{opt.band}-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    print({k:v for k,v in report.items() if k!='route'})


if __name__=='__main__':main()
