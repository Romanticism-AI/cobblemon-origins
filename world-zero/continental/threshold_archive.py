"""Threshold Archive in the central reservation, with two exact neutral approaches."""
import argparse
from collections import defaultdict
from hashlib import sha256
from math import hypot,sin
from pathlib import Path
import gzip
import json

import continental as geography
import freight_and_outwash as sparse
from moraine_seam import cross,ease

ARCHIVE=(-90,76,-101)
WEST_END=(-218,78,-224)
SOUTH_END=(-132,74,301)
WEST=(( -90,76,-109),(-97,76,-117),(-115,76,-131),(-125,77,-152),
      (-147,77,-164),(-170,77,-175),(-177,78,-197),(-201,78,-209),
      (-214,78,-217),WEST_END)
SOUTH=((-90,76,-93),(-90,76,-80),(-102,76,-67),(-104,75,-36),(-122,74,-12),
       (-124,74,28),(-127,73,57),(-109,72,88),(-111,72,132),(-128,72,165),
       (-137,73,203),(-126,73,230),(-126,73,252),(-125,74,274),SOUTH_END)
CROSSING=((-90,76,-109),ARCHIVE,(-90,76,-93))
SCOPE=(-263,-250,-57,319)
CORE_EXCLUSIONS=((0,0,319,431),(-1024,768,-705,1015),(1024,768,1163,1023))


def center_mask(layout):
    r,overlap=geography.ownership(layout)
    if overlap:raise ValueError('Base reservation polygons must still be disjoint')
    xmin,zmin,xmax,zmax=SCOPE
    allowed=set()
    for z in range(zmin,zmax+1):
        for start,end,i in r[z]:
            if geography.ORDER[i]!='central':continue
            for x in range(max(start,xmin),min(end,xmax+1)):
                allowed.add((x,z))
    return r,allowed


def intersects_owner(known,x,z):
    cx,u=divmod(x,16);cz,v=divmod(z,16)
    return bool(known.get((cx,cz),[0]*16)[v]&(1<<u))


def build(raw,layout):
    owners,allowed=center_mask(layout)
    pinned=json.loads(raw)
    if pinned.get('schema')!='origins.world-zero.sparse-mask.v1':
        raise ValueError('An unchanged v1 realm mask is required')
    occupied=defaultdict(lambda:[0]*16)
    # OR all realm records: territory borders may share storage chunks.
    for area in pinned['realms'].values():
        for item in area['chunks']:
            for v,row in enumerate(item['rows']):
                occupied[(item['cx'],item['cz'])][v]|=int(row,16)
    for x,z in allowed:
        if intersects_owner(occupied,x,z):raise ValueError(('Neutral allocation overlaps pinned realm',x,z))
    west,south,inside=map(cross,(WEST,SOUTH,CROSSING))
    routes={**west,**south,**inside}
    heights={};terrain={}
    for (x,z),y in routes.items():
        for u in range(x-13,x+14):
            for v in range(z-13,z+14):
                if (u,v) not in allowed:continue
                d=hypot(u-x,v-z)
                if d>9+2*sin(x*.11+z*.07):continue
                rank=(d,y,x,z)
                if (u,v) not in heights or rank<heights[u,v]:heights[u,v]=rank
    for (x,z),(d,y,u,v) in heights.items():
        dy=-3 if x>u else 4.6
        top=round(y-1+dy*ease((d-1.5)/7)+1.2*sin(z*.135+x*.089)*ease((d-1.5)/7))
        if (x,z) in routes:top=routes[x,z]-1
        for k in range(top-6,top+1):
            terrain[x,k,z]='stone' if k<top-1 else ('polished_tuff' if d<1.6 else 'tuff')
    # Archive is a buried masonry record hall opening in both directions.
    # Structure follows uneven two-wing footprint, keeps the central portal axis.
    for z in range(-116,-85):
        for x in range(-109,-73):
            u=x+90;v=z+101
            shape=(abs(u)<=5 and abs(v)<=14) or (abs(u)<=12 and abs(v)<=10 and u<3) or (
                   abs(u)<=13 and abs(v)<=7 and u>=3) or (u<=-11 and abs(v)<=4 and u>=-17)
            if not shape:continue
            if (x,z) not in allowed:raise ValueError('Archive footprint outside neutral reserve')
            for i in range(71,76):terrain[x,i,z]='stone_bricks' if i==75 else 'stone'
            for y in range(76,84):terrain.pop((x,y,z),None)
            cliff=(abs(u)==5 and abs(v)>10) or (u in (-12,13) and abs(v)>4) or abs(v)==10 and -12<=u<-5
            roof=81+int(abs(u)<=5)+int(abs(u)<=3)
            if cliff and abs(u)>=4:
                for y in range(76,roof):terrain[x,y,z]='tuff_bricks' if y<=78 else 'polished_tuff'
            if abs(v)<=12:
                terrain[x,roof,z]='smooth_basalt'
                if (u+v)%4==0:terrain[x,roof+1,z]='tuff'
    # Precise north/south lintels and asymmetrical west/east record stacks.
    for z in (-111,-91):
        for x in (-94,-86):
            for y in range(76,81):terrain[x,y,z]='stone_bricks'
        for x in range(-94,-85):terrain[x,81,z]='polished_tuff'
    for x,z in [(-103,-100),(-100,-104),(-101,-98),(-81,-103),(-79,-101)]:
        for y in (76,77):terrain[x,y,z]='dark_oak_planks'
    for x,z in [(-93,-103),(-86,-100),(-101,-102)]:
        terrain[x,76,z]='tuff_bricks'
        terrain[x,77,z]='copper_block'
    # Isolated natural lookout anchors midway on opposite sides.
    for (x,z,y) in [(-153,-169,81),(-159,-168,80),(-157,-166,83),(-129,121,75),(-132,128,76),(-130,127,77)]:
        if (x,z) not in allowed or (x,z) in routes:continue
        for h in range(y-4,y+1):terrain[x,h,z]='tuff' if h<y else 'polished_tuff'
    for (x,z),h in routes.items():
        if -117<=z<=-86 and -107<=x<=-72:
            terrain[x,h-1,z]='stone_bricks'
            for v in range(h,h+3):terrain.pop((x,v,z),None)
    # Build-time ownership checked again after architecture, not only for centerlines.
    for x,y,z in terrain:
        if (x,z) not in allowed:raise ValueError(('Block outside neutral scope',x,y,z))
        cx=x//16;cz=z//16
        if any(16*cx<=x1 and 16*cx+15>=x0 and 16*cz<=z1 and 16*cz+15>=z0 for x0,z0,x1,z1 in CORE_EXCLUSIONS):
            raise ValueError(('Existing Lab excluded chunk',x,y,z))
    return terrain,allowed,owners,(west,south,inside)


def vox_dist(terrain,start):
    # Sparse dry proof uses only materials compatible with stable fixed cubes.
    compatible={p:('stone' if v not in sparse.SOLIDS else v) for p,v in terrain.items()}
    return sparse.vox_walk(compatible,start)


def contract(raw,layout):
    terrain,allowed,owners,routes=build(raw,layout)
    spine=vox_dist(terrain,ARCHIVE)
    for target in (WEST_END,SOUTH_END):
        if target not in spine or ARCHIVE not in vox_dist(terrain,target):raise ValueError(('Branch not reciprocal',target))
    for lane in routes:
        bad=[(x,y,z) for (x,z),y in lane.items() if (x,y,z) not in spine]
        if bad:raise ValueError(('Authored branch interrupted',len(bad),bad[:12]))
    # Scope-only byte identity. Never serialize, edit or alias existing realm owners.
    digest=sha256(raw).hexdigest()
    bits=defaultdict(lambda:[0]*16)
    authored_columns={(x,z) for x,y,z in terrain}
    for x,z in authored_columns:
        cx,u=divmod(x,16);cz,v=divmod(z,16);bits[cx,cz][v]|=1<<u
    mask=dict(schema='origins.world-zero.neutral-mask.v1',chunk_size=16,
        jurisdiction='central',pinned_realm_mask_sha256=digest,
        chunks=[dict(cx=x,cz=z,rows=[f'{k:04x}' for k in row]) for (x,z),row in sorted(bits.items())])
    mask_raw=(json.dumps(mask,separators=(',',':'))+'\n').encode()
    chunks=defaultdict(list)
    for (x,y,z),b in sorted(terrain.items(),key=lambda t:(t[0][2],t[0][0],t[0][1])):
        cx,u=divmod(x,16);cz,v=divmod(z,16)
        ops=chunks[cx,cz]
        if ops and ops[-1][:2]==[u,v] and ops[-1][3]+1==y and ops[-1][4]==b:
            ops[-1][3]=y
        else:ops.append([u,v,y,y,b])
    for k,o in chunks.items():
        if sum(b-a+1 for _,__,a,b,___ in o)>4096:raise ValueError(('Neutral chunk exceeds job budget',k))
    job=dict(schema='origins.world-zero.neutral-job.v1',jurisdiction='central',private_test=True,
        neutral_mask_sha256=sha256(mask_raw).hexdigest(),pinned_realm_mask_sha256=digest,
        chunks=[dict(cx=x,cz=z,columns=ops) for (x,z),ops in sorted(chunks.items())])
    report=dict(name='Threshold Archive',status='neutral_built_offline_not_installed_no_cross_realm_links',
        jurisdiction='central',archive=list(ARCHIVE),pinned_realm_mask_sha256=digest,neutral_mask_sha256=job['neutral_mask_sha256'],
        neutral_scope=list(SCOPE),exact_mask_columns=len(authored_columns),written_voxels=len(terrain),chunks=len(chunks),reachable_feet=len(spine),
        approaches=[
            dict(name='Crown Moraine Approach',destination='Articuno',feet=list(WEST_END),steps=spine[WEST_END],
                 status='neutral_apron_only',reference_realm_anchor_missing_join=[-1243,116,-502]),
            dict(name='Redwater Divide Approach',destination='Moltres',feet=list(SOUTH_END),steps=spine[SOUTH_END],
                 status='neutral_apron_only',reference_realm_anchor_missing_join=[-896,102,605])],
        zapdos='planned_no_authored_link')
    if validate_export(raw,mask_raw,job,owners)!=terrain:
        raise ValueError('Independent cell replay differs from authored terrain')
    return mask_raw,job,report


def validate_export(raw,mask_raw,job,owner_rows):
    """Unknown schemas are rejected; never converts neutral into realm-owned sparse jobs."""
    mask=json.loads(mask_raw)
    if (mask['schema'],job['schema'])!=('origins.world-zero.neutral-mask.v1','origins.world-zero.neutral-job.v1'):
        raise ValueError('Requires exact neutral schema pair')
    if mask['jurisdiction']!='central' or job['jurisdiction']!='central' or job['private_test'] is not True:
        raise ValueError('No live authorization')
    expected=sha256(raw).hexdigest()
    if mask['pinned_realm_mask_sha256']!=expected or job['pinned_realm_mask_sha256']!=expected or job['neutral_mask_sha256']!=sha256(mask_raw).hexdigest():
        raise ValueError('Unexpected neutral or realm digest')
    auth={}
    for row in mask['chunks']:
        k=row['cx'],row['cz']
        if k in auth or len(row['rows'])!=16 or any(len(s)!=4 or s.lower()!=s for s in row['rows']):
            raise ValueError('Invalid neutral row mask')
        auth[k]=[int(s,16) for s in row['rows']]
        for vz,m in enumerate(auth[k]):
            for ux in range(16):
                if m&(1<<ux) and geography.realm_at(owner_rows,k[0]*16+ux,k[1]*16+vz)!='central':
                    raise ValueError('Neutral mask claims realm land')
    blocks={};visited=set()
    for section in job['chunks']:
        chunk=section['cx'],section['cz']
        if chunk in visited or chunk not in auth:raise ValueError('Unexpected or duplicate chunk')
        visited.add(chunk);count=0
        for x,z,a,b,m in section['columns']:
            if not (0<=x<16 and 0<=z<16 and -64<=a<=b<319):raise ValueError('Invalid column extent')
            if not (auth[chunk][z]&(1<<x)):raise ValueError('Column outside neutral mask')
            if m not in {'stone','stone_bricks','polished_tuff','tuff','tuff_bricks','smooth_basalt','dark_oak_planks','copper_block'}:
                raise ValueError('Unstable neutral material')
            for y in range(a,b+1):
                key=(16*chunk[0]+x,y,16*chunk[1]+z)
                if key in blocks:raise ValueError('Neutral column overwrite')
                blocks[key]=m;count+=1
            if count>4096:raise ValueError('Neutral chunk write budget exceeded')
    return blocks


def main():
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument('--mask',type=Path,required=True)
    arg.add_argument('--out',type=Path,required=True);arg.add_argument('--layout',type=Path,default=geography.PLAN)
    opt=arg.parse_args();packed=opt.mask.read_bytes();raw=gzip.decompress(packed) if packed[:2]==b'\x1f\x8b' else packed
    m,j,r=contract(raw,json.loads(opt.layout.read_text()))
    opt.out.mkdir(parents=True,exist_ok=True)
    (opt.out/'Threshold-Archive-Neutral-Mask.json').write_bytes(m)
    (opt.out/'Threshold-Archive-Neutral-Job.json').write_text(json.dumps(j,separators=(',',':'))+'\n')
    (opt.out/'Threshold-Archive-Proof.json').write_text(json.dumps(r,indent=2)+'\n')
    if packed!=opt.mask.read_bytes():raise ValueError('Pinned input unexpectedly changed')
    print(r)


if __name__=='__main__':main()
