"""Reviewed first macro seam in Articuno. Uses no prior Lab voxel data."""
import argparse
from collections import deque
from hashlib import sha256
from math import ceil, floor, hypot, sin
from pathlib import Path
import gzip
import json

import continental as c


def ease(a):
    a=max(0,min(1,a));return a*a*(3-2*a)


def cross(knots):
    lane={}
    for (x,y,z),(u,v,w) in zip(knots,knots[1:]):
        size=max(abs(u-x),abs(w-z))
        for i in range(size+1):
            j=i/size;xx,zz=round(x+(u-x)*j),round(z+(w-z)*j)
            yy=round(y+(v-y)*j)
            if lane:
                a,b=next(reversed(lane))
                if a!=xx and b!=zz:lane[xx,b]=yy
            lane[xx,zz]=yy
    return lane


KNOTS=((-1326,83,-530),(-1346,83,-538),(-1360,84,-544),
       (-1376,85,-551),(-1388,87,-563),(-1407,88,-569),
       (-1424,91,-571),(-1442,92,-580),(-1464,93,-579),
       (-1487,93,-587),(-1500,92,-583))
LOOK=((-1418,90,-570),(-1415,91,-563),(-1421,92,-557),(-1427,92,-555))


def build(conf,raw):
    masks=json.loads(raw)
    r={ (b['cx'],b['cz']):[int(i,16) for i in b['rows']]
        for b in masks['realms']['articuno']['chunks']}
    main,overlook=cross(KNOTS),cross(LOOK)
    columns={};height={}
    for z in range(-615,-497):
        for x in range(-1520,-1302):
            d,py,a,b=min((hypot(x-u,z-v),y,u,v) for (u,v),y in {**main,**overlook}.items())
            wide=15+7*sin(x*.129+z*.04)+3*sin(x*.42-z*.14)
            if d>max(8,wide):continue
            cx,lx=divmod(x,16);cz,lz=divmod(z,16)
            if (cx,cz) not in r or not ((r[cx,cz][lz]>>lx)&1):raise ValueError(('outside mask',x,z))
            # Sculpted route in a lateral dip; walls and shoulders retain relief.
            normal=(z-b)-.24*(x-a)
            relief=(7 if normal>0 else -6)*ease((d-2)/12)
            ripple=1.7*sin(x*.17-z*.13)*ease((d-1.6)/9)
            station=(7*sin(x*.059+z*.04))*ease((d-6)/10)
            sy=round(py-1+relief+ripple+station)
            if (x,z) in main:sy=main[x,z]-1
            if (x,z) in overlook:sy=overlook[x,z]-1
            if (x,z) in main and (x,z) in overlook and main[x,z]!=overlook[x,z]:
                raise ValueError(('junction misgrade',x,z))
            mat='andesite' if d<2 else ('snow_block' if normal>2 and (x-2*z)%23<13 else 'tuff')
            height[x,z]=sy
            base=sy-(8 if normal>0 else 6)
            column=columns.setdefault((cx,cz),[])
            column.append([lx,lz,base,sy-2,'stone'])
            column.append([lx,lz,sy-1,sy-1,'andesite' if d<3 else 'tuff'])
            column.append([lx,lz,sy,sy,mat])
    for key,items in columns.items():
        if sum(y1-y0+1 for x,z,y0,y1,b in items)>4096:raise ValueError(('chunk write budget',key))
    start=KNOTS[0];finish=KNOTS[-1];dest=LOOK[-1]
    seen={start:0};q=deque([start])
    while q:
        x,y,z=q.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            if (u,v) not in height:continue
            h=height[u,v]+1;t=(u,h,v)
            if abs(h-y)>1 or t in seen:continue
            seen[t]=seen[x,y,z]+1;q.append(t)
    for lane in (main,overlook):
        if not all((x,y,z) in seen for (x,z),y in lane.items()):
            raise ValueError(('disconnected authored path',[(x,y,z) for (x,z),y in lane.items() if (x,y,z) not in seen][:5]))
    footprint=[[x,z,y] for (x,z),y in height.items()]
    return dict(schema='origins.world-zero.sparse-job.v1',private_test=True,job_id='moraine_seam',
                mask_sha256=sha256(raw).hexdigest(),
                chunks=[dict(realm='articuno',cx=x,cz=z,columns=items) for (x,z),items in sorted(columns.items())]),dict(
                    name='Moraine Shelf Seam',status='authored_sparse_preview_only_no_install',
                    origin=list(start),return_point=list(finish),lookout=list(dest),
                    surface_columns=len(height),connected_columns=len(seen),
                    through_walk_steps=seen[finish],lookout_steps=seen[dest],
                    y_range=[min(height.values()),max(height.values())],
                    extents=[min(x for x,z in height),min(z for x,z in height),max(x for x,z in height),max(z for x,z in height)],
                    path=[[x,y,z] for (x,z),y in main.items()],
                    overlook_path=[[x,y,z] for (x,z),y in overlook.items()])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mask',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    job,report=build(json.loads(c.PLAN.read_text()),raw)
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Moraine-Seam-Sparse-Job.json').write_text(json.dumps(job,separators=(',',':'))+'\n')
    (a.out/'Moraine-Seam-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:v for k,v in report.items() if k not in ('path','overlook_path')})


if __name__=='__main__':main()
