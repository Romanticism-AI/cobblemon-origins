"""Canonical Thunderhead Array L10: open-air instrument bowl and sheltered dry return."""
import argparse
import gzip
import json
from math import floor,sin
from pathlib import Path

import continental as geo
import freight_and_outwash as sparse
import fulgar_runworks_l6 as past
import reedglass_sluice_l3 as geom
import thunderhead_approach as chain
from moraine_seam import cross

ROAD=chain.END
CONTACT=(1963,137,-918)
JOIN=(1962,137,-918)
ANCHORS=dict(entry=(1952,137,-918),prepare=(1945,137,-918),test=(1933,139,-924),
   lee_sill=(1932,137,-912),combine=(1924,138,-918),guardian=(1913,138,-918),
   record=(1915,140,-909),return_=(1918,138,-905),restore=(1956,137,-918))
ROOMS={'chart':dict(name='Weather Chart Hall',anchor=ANCHORS['prepare']),
       'observatory':dict(name='Vane and Lee Sill',anchor=ANCHORS['test']),
       'array':dict(name='Thunderhead Basin',anchor=ANCHORS['guardian'])}
MAIN=(JOIN,(1952,137,-918),(1945,137,-918),(1940,137,-918),
      (1937,138,-922),(1933,139,-924),(1929,138,-922),(1924,138,-918),
      (1919,138,-918),(1913,138,-918))
LEE=((1940,137,-918),(1937,137,-915),(1932,137,-912),(1928,137,-912),(1924,138,-918))
RETURN=((1913,138,-918),(1913,138,-914),(1914,139,-911),(1915,140,-909),
        (1917,139,-907),(1918,138,-905),(1925,138,-900),(1935,138,-899),
        (1947,137,-903),(1954,137,-907),(1956,137,-911),(1956,137,-918))


def build():
    prev,water,fulgar=past.build()
    stable={**prev,**fulgar}
    old={(x,z) for x,y,z in stable}|{(x,z) for x,y,z in water}
    zones={}
    def ground(id,x0,x1,z0,z1,feet,square):
        X=(x0+x1)*.5;Z=(z0+z1)*.5;U=(x1-x0)*.5+.65;V=(z1-z0)*.5+.65
        for z in range(z0,z1+1):
            for x in range(x0,x1+1):
                if abs((x-X)/U)**square+abs((z-Z)/V)**square<=1:
                    zones[x,z]=feet,id
    ground('chart',1940,1952,-922,-913,137,4)
    ground('north_vane',1925,1940,-931,-918,139,2.8)
    ground('lee',1925,1939,-920,-907,137,2.6)
    ground('bowl',1907,1928,-930,-905,138,2.5)
    ground('record',1911,1920,-912,-906,140,3.0)
    ground('shoulder',1922,1945,-903,-896,138,2.5)
    for key,route in [('arrival',MAIN),('lee',LEE),('return',RETURN)]:
        for (x,z),h in cross(route).items():
            for n in (-1,0,1):
                zones[x,z+n]=h,key
    for key,route in [('arrival',MAIN),('lee',LEE),('return',RETURN)]:
        for (x,z),h in cross(route).items():zones[x,z]=h,key
    if old&set(zones):raise ValueError('Array base pavement intersects existing terrain')

    landscape={}
    for (x,z),(h,k) in zones.items():
        for v in range(z-6,z+7):
            for u in range(x-6,min(1962,x+6)+1):
                if (u,v) in old:continue
                d=abs(x-u)+abs(z-v)
                if d>8:continue
                q=(d,h)
                if (u,v) not in landscape or q<landscape[u,v]:landscape[u,v]=q
    new={}
    for (x,z),(d,near) in landscape.items():
        if (x,z) in zones:
            y,k=zones[x,z];top=y-1
        else:
            k='shoulder';y=near;top=round(y-1+min(6,d*.72)+1.7*sin(x*.25-z*.3))
        pal='polished_andesite' if k in ('bowl','arrival') else ('polished_tuff' if k in ('chart','return','record') else 'tuff')
        for h in range(top-6,top+1):new[x,h,z]=pal if h==top else ('basalt' if h<top-1 else 'andesite')
    # Sheltered instrument chart and record only; arena, vane and sill
    # remain open-air, without a uniform ceiling or repeated stage boxes.
    centers={p for route in (MAIN,LEE,RETURN) for p in cross(route)}
    for x0,x1,z0,z1,y in ((1942,1950,-922,-914,142),(1911,1918,-911,-906,145)):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                if (x,z) in old:raise ValueError('Shelter cover would overlap old ground')
                if (x,z) not in zones:continue
                new[x,y,z]='smooth_basalt' if (x+z)%4 else 'tuff_bricks'
                if (x,z) not in centers and ((x in (x0,x1) and z in (z0,z1)) or (z==z0 and x%3==0)):
                    h,_=zones[x,z]
                    for v in range(h,y):new[x,v,z]='polished_tuff'
    for x,z,h,n in [(1951,-921,137,5),(1951,-915,137,3),(1934,-926,139,5),(1932,-926,139,7),
                    (1935,-910,137,3),(1928,-910,137,2),(1923,-921,138,4),(1923,-915,138,4),
                    (1910,-925,138,2),(1909,-913,138,3),(1918,-921,138,4),(1917,-909,140,2)]:
        if (x,z) in centers or (x,z) in old:continue
        for y in range(h,h+n):new[x,y,z]='basalt' if y<h+n-1 else 'copper_block'
    if old&{(x,z) for x,y,z in new}:raise ValueError('New Array blocks intersect old allocation')
    return stable,water,new


def verify(raw):
    old,water,new=build();world={**old,**new}
    seen=geom.vox_dist(world,ROAD);home=geom.vox_dist(world,ANCHORS['guardian'])
    view=geom.vox_dist({**world,**water},ROAD)
    if not all(k in seen and k in home and seen[k]==view.get(k) for k in (CONTACT,JOIN,*ANCHORS.values())):
        raise ValueError(('Some Thunderhead anchor is unreachable',[k for k in ANCHORS.values() if k not in seen]))
    for leg in (MAIN,LEE,RETURN):
        bad=[(x,y,z) for (x,z),y in cross(leg).items() if (x,y,z) not in seen or (x,y,z) not in home]
        if bad:raise ValueError(('Array route discontinuity',bad[:12]))
    for x,y,z in (ANCHORS['test'],ANCHORS['lee_sill'],ANCHORS['guardian'],(1911,138,-923)):
        if any((x,yp,z) in world for yp in range(y+1,165)):raise ValueError(('Expected permanent open sky',x,y,z))
    closed=dict(world)
    for x in range(1922,1925):
        for z in range(-922,-914):
            for y in range(138,143):closed[x,y,z]='stone'
    back=geom.vox_dist(closed,ANCHORS['guardian'])
    if ROAD not in back or not all((x,y,z) in back for (x,z),y in cross(RETURN).items()):
        raise ValueError('Outer dry return route blocked by capped encounter portal')
    for label,s,t in [('chart_entrance',(1956.5,138.62,-917.5),(1952.5,138.63,-917.5)),
                      ('array_mouth',(1927.5,139.62,-918.5),(1924.5,139.63,-917.5))]:
        for i in range(1,100):
            key=tuple(floor(a+(b-a)*i/100) for a,b in zip(s,t))
            if key in new:raise ValueError(('Approach eye ray occluded',label,key))
    owner,_=geo.ownership(json.loads(geo.PLAN.read_text()))
    if any(geo.realm_at(owner,x,z)!='zapdos' for x,y,z in new):raise ValueError('Thunderhead Array outside owner')
    job=sparse.job_for('zapdos','thunderhead_l10',new,raw)
    anchors={('return' if key=='return_' else key):v for key,v in ANCHORS.items()}
    return job,dict(schema='origins.world-zero.canonical-dungeon-terrain.v1',
        status='authored_dry_interior_no_runtime_no_install',name='Thunderhead Array',realm='zapdos',level=10,
        approach=ROAD,old_road_contact=CONTACT,first_new_foot=JOIN,entrance_faces='west',
        rooms=ROOMS,anchors=anchors,gate_planes={'chart':ANCHORS['entry'],'array':ANCHORS['combine']},
        verified_open_sky_anchors=['test','lee_sill','guardian'],
        all_dry_even_with_previous_water_preview=True,
        road_to_entry_steps=seen[ANCHORS['entry']],road_to_guardian_steps=seen[ANCHORS['guardian']],
        return_when_array_gate_blocked_steps=back[ROAD],verified_eye_rays=['chart_entrance','array_mouth'],
        earlier_world_dry_voxels_preserved=len(old),earlier_world_preview_water_voxels_preserved=len(water),
        new_dry_voxels=len(new),selected_chunks=len(job['chunks']))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mask',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    args=p.parse_args();raw=args.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    j,r=verify(raw);args.out.mkdir(parents=True,exist_ok=True)
    (args.out/'Thunderhead-Array-L10-Sparse-Job.json').write_text(json.dumps(j,separators=(',',':'))+'\n')
    (args.out/'Thunderhead-Array-L10-Proof.json').write_text(json.dumps(r,indent=2)+'\n')
    print(r)


if __name__=='__main__':main()
