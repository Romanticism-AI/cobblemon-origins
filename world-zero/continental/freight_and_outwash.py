"""Independent Zapdos freight and Moltres outwash macro seams; no world activation."""
from argparse import ArgumentParser
from collections import defaultdict, deque
from hashlib import sha256
from math import hypot, sin
from pathlib import Path
import gzip
import json

from moraine_seam import cross,ease

ZAP_PATH=((1297,69,294),(1310,69,290),(1327,69,289),(1344,68,294),(1367,68,301),
          (1382,68,298),(1399,68,293),(1429,68,293),(1446,68,285),(1464,69,290),
          (1481,69,290),(1502,70,284),(1519,70,287))
ZAP_SIDE=((1367,68,301),(1379,68,311),(1391,67,318),(1398,67,318))
MOLT_PATH=((-1202,103,554),(-1218,103,563),(-1235,105,580),(-1261,107,588),
           (-1279,109,605),(-1292,110,603),(-1302,111,595),(-1325,114,609),
           (-1342,117,615),(-1354,118,630),(-1379,121,639),(-1397,120,640))
MOLT_SIDE=((-1302,111,595),(-1302,110,587),(-1313,110,582),(-1325,109,584))
ZAP_ORE=(1397,66,318)
ZAP_USE=(1398,67,318)
MOLT_ORE=(-1326,108,584)
MOLT_USE=(-1325,109,584)
WATER_Y=64
SOLIDS=('stone','andesite','tuff','clay','spruce_planks','dark_oak_planks','blackstone',
        'smooth_basalt','basalt','copper_block','terracotta','white_terracotta','calcite','polished_tuff')


def river(z):
    return 1412+6*sin((z-264)*.053)+4*sin((z-283)*.132)


def zapdos():
    main,spur=cross(ZAP_PATH),cross(ZAP_SIDE)
    centers={**main,**spur};dry={};water={}
    for z in range(255,330):
        for x in range(1278,1536):
            dis,y,U,V=min((hypot(x-a,z-b),h,a,b) for (a,b),h in centers.items())
            wr=river(z)
            rd=abs(x-wr)
            cap= z in (263,264,321,322)
            wet_zone=263<=z<=322 and rd<=10
            bank=263<=z<=322 and rd<=16
            envelope=16+4*sin(x*.18)+1.7*sin((x+z)*.15)
            if not (dis<envelope or bank):continue
            onwalk=(x,z) in centers or dis<1.5
            # The broad riverbed is lower than the shelf and retained inside stone necks.
            if wet_zone and not cap:
                floor=60+int(rd>=7)
                for h in range(floor-4,floor+1):dry[x,h,z]='stone' if h<floor else 'clay'
                for h in range(floor+1,WATER_Y+1):water[x,h,z]='water'
                if (x,z) in main or (abs(z-293)==1 and 1396<=x<=1429):
                    dry[x,67,z]='spruce_planks'
                    if (x-1396)%7==0 and abs(z-293)==1:
                        for h in range(65,67):dry[x,h,z]='dark_oak_planks'
                continue
            ybase=y-1 if onwalk else round(67+.9*sin(x*.106-z*.12)-3.4*ease((18-rd)/8))
            if dis<3:ybase=y-1
            if bank:ybase=max(ybase,65)
            if cap and wet_zone:ybase=max(ybase,65)
            for h in range(ybase-8,ybase-1):dry[x,h,z]='stone'
            dry[x,ybase-1,z]='andesite'
            dry[x,ybase,z]='andesite' if dis<2 else ('clay' if rd<=15 else 'tuff')
    # Shore-side loading berth, intentionally an L rather than a symmetric plaza.
    for x,z in ((1399,314),(1400,314),(1400,315),(1400,316),(1400,317),(1399,317)):
        if (x,WATER_Y,z) in water:continue
        if (x,66,z) not in dry:dry[x,66,z]='spruce_planks'
    for x,z in ((1400,314),(1400,317)):
        if all((x,h,z) not in water for h in (65,66,67)):
            for h in (65,66,67):dry[x,h,z]='dark_oak_planks'
    # Bridge marker posts and rails protect the adjacent drop without blocking the spine.
    for x in range(1402,1427):
        for z in (292,294):
            if (x,z) in centers or (x%5==2 and z==294):continue
            if (x,67,z) in dry:dry[x,68,z]='dark_oak_planks' if x%5==0 else 'spruce_planks'
    dry[ZAP_ORE]='clay'
    return dry,water,main,spur,ZAP_PATH,ZAP_SIDE,ZAP_ORE,ZAP_USE,'Lockbank Freight Seam'


def moltres():
    main,spur=cross(MOLT_PATH),cross(MOLT_SIDE);centers={**main,**spur};dry={}
    for z in range(532,670):
        for x in range(-1420,-1181):
            dis,y,U,V=min((hypot(x-a,z-b),h,a,b) for (a,b),h in centers.items())
            q=(z-V)-(x-U)*.15
            # Cut an inclined road into an asymmetric strata edge; lower fan
            # runs outside the travel line instead of copying Zapdos hydraulics.
            wide=13+5*sin(x*.067+z*.107)+3*sin(z*.214)
            if dis>wide:continue
            relief=(13 if q<0 else -9)*ease((dis-1.5)/11)
            pulses=2.5*sin(x*.144+z*.113)*ease((dis-2)/10)
            top=round(y-1+relief+pulses)
            if (x,z) in centers:top=centers[x,z]-1
            for h in range(top-10,top+1):
                datum=(h+int(x*.023)+int(z*.035))%11
                if datum<2:mat='calcite'
                elif datum<4:mat='terracotta'
                elif datum<8:mat='tuff'
                else:mat='basalt'
                if h==top and dis<1.38:mat='polished_tuff'
                if h==top and q>7:mat='tuff'
                dry[x,h,z]=mat
    # Two offset quarry buttresses identify narrowing without path barriers.
    for x,z,h in ((-1266,581,4),(-1274,586,5),(-1328,601,4),(-1349,609,6),(-1381,630,4)):
        if (x,z) in centers:continue
        levels=[y for y in range(80,140) if (x,y,z) in dry]
        if levels:
            for j in range(1,h+1):dry[x,max(levels)+j,z]='basalt' if j<h else 'tuff'
    dry[MOLT_ORE]='calcite'
    return dry,{},main,spur,MOLT_PATH,MOLT_SIDE,MOLT_ORE,MOLT_USE,'Redwash Quarry Seam'


def vox_walk(cells,start):
    def valid(x,y,z):
        return cells.get((x,y-1,z)) in SOLIDS and (x,y,z) not in cells and (x,y+1,z) not in cells
    assert valid(*start),start
    seen={start:0};q=deque([start])
    while q:
        x,y,z=q.popleft()
        for u,v in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)):
            for h in (y,y+1,y-1):
                t=u,h,v
                if t in seen or not valid(*t):continue
                if h>y and (x,y+2,z) in cells:continue
                if h<y and (u,y+1,v) in cells:continue
                seen[t]=seen[x,y,z]+1;q.append(t)
    return seen


def mask_lookup(masks,realm):
    return {(b['cx'],b['cz']):[int(x,16) for x in b['rows']] for b in masks['realms'][realm]['chunks']}


def job_for(realm,idx,dry,raw):
    masks=mask_lookup(json.loads(raw),realm)
    selected=defaultdict(list)
    exclusions=((0,0,319,431),(-1024,768,-705,1015),(1024,768,1163,1023))
    for (x,y,z),material in sorted(dry.items(),key=lambda item:(item[0][2],item[0][0],item[0][1])):
        cx,lx=divmod(x,16);cz,lz=divmod(z,16)
        if not (masks.get((cx,cz),(0,)*16)[lz]&(1<<lx)):raise ValueError(('outside allocated mask',realm,x,y,z))
        if any(cx*16<=c and cx*16+15>=a and cz*16<=d and cz*16+15>=b for a,b,c,d in exclusions):
            raise ValueError(('would touch Lab chunk',realm,cx,cz))
        cols=selected[cx,cz]
        if cols and cols[-1][:2]==[lx,lz] and y==cols[-1][3]+1 and material==cols[-1][4]:
            cols[-1][3]=y
        else:cols.append([lx,lz,y,y,material])
    for k,ops in selected.items():
        if sum(b-a+1 for x,z,a,b,m in ops)>4096:raise ValueError(('chunk budget',k))
    return dict(schema='origins.world-zero.sparse-job.v1',private_test=True,job_id=idx,
                mask_sha256=sha256(raw).hexdigest(),
        chunks=[dict(realm=realm,cx=x,cz=z,columns=ops) for (x,z),ops in sorted(selected.items())])


def build(realm,raw):
    fn=zapdos if realm=='zapdos' else moltres
    dry,water,main,spur,p,q,ore,use,name=fn()
    if set(dry)&set(water):raise ValueError('Water/solid overlap')
    world={**dry,**water}
    violations=[]
    for x,y,z in water:
        for point in ((x,y-1,z),(x-1,y,z),(x+1,y,z),(x,y,z-1),(x,y,z+1)):
            if point not in world:violations.append((x,y,z,point))
    if violations:raise ValueError(('Retained water must be enclosed below and on every side',len(violations),violations[:5]))
    seen=vox_walk(world,p[0])
    if not all((x,h,z) in seen for path in (main,spur) for (x,z),h in path.items()):
        miss=[(x,h,z) for path in (main,spur) for (x,z),h in path.items() if (x,h,z) not in seen]
        raise ValueError(('Exact route incomplete',len(miss),miss[:25]))
    if use not in seen or ore not in dry or (ore[0],ore[1]+1,ore[2]) in world:
        raise ValueError('Dry side route or geology pointer invalid')
    job=job_for(realm,'lockbank_seam' if realm=='zapdos' else 'redwash_seam',dry,raw)
    mask=mask_lookup(json.loads(raw),realm)
    for x,y,z in water:
        cx,lx=divmod(x,16);cz,lz=divmod(z,16)
        if not (mask.get((cx,cz),(0,)*16)[lz]&(1<<lx)):raise ValueError('water outside reservation')
    # This is not a fluid installation file. This volume is tested and shown only offline.
    fluid=dict(schema='origins.world-zero.retained-water-preview.v1',realm=realm,private_test=True,
        mask_sha256=job['mask_sha256'],source_cells=[list(v) for v in sorted(water)])
    report=dict(name=name,status='authored_private_geometry_not_installed',realm=realm,
        entry=list(p[0]),exit=list(p[-1]),spur_end=list(q[-1]),through_steps=seen[p[-1]],spur_steps=seen[q[-1]],
        connected_feet=len(seen),dry_voxels=len(dry),water_preview_voxels=len(water),
        selected_chunks=len(job['chunks']),landform='retained river and raised freight crossing' if realm=='zapdos' else 'dry exposed outwash and alternating quarry seams',
        resource_candidate=dict(block=list(ore),material=dry[ore],use_from=list(use),status='verified_material_not_harvestable'),
        route=[(x,y,z) for (x,z),y in main.items()],side=[(x,y,z) for (x,z),y in spur.items()])
    return job,fluid,report


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('--mask',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    a.out.mkdir(parents=True,exist_ok=True)
    for k,n in (('zapdos','Lockbank-Freight'),('moltres','Redwash-Quarry')):
        j,f,r=build(k,raw)
        for suffix,data in [('Sparse-Job',j),('Retained-Water-Preview',f),('Seam-Proof',r)]:
            if not data.get('source_cells',True):continue
            (a.out/f'{n}-{suffix}.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
        print(k,{key:val for key,val in r.items() if key not in ('route','side')})


if __name__=='__main__':main()
