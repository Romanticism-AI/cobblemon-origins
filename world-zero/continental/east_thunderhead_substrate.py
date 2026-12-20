"""Dry eastern Thunderhead substrate: immutable old chunks, bounded region authoring, no activation."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import file_digest, sha256
from math import ceil, floor, hypot, sin
from pathlib import Path
from statistics import median
from tempfile import SpooledTemporaryFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import gzip
import json
import shutil
import sys
import zlib

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'qa'),str(HERE.parent/'continental'),str(HERE.parent/'platform')]
from realm_footprint import owners, LATE_FRONTS, CURRENT_GEOMETRY, GEOMETRY_REGION
from terrain_relief_scaffold import PLAN_SHA
from continental import SCALE, line_dist
from archive_hike_plan import region_chunks, FLOORS
from offline_anvil import chunk_nbt, parse_chunk, i32

REALM='zapdos'
POLY=((1950,-1440),(2240,-1510),(2540,-1270),(2810,-1010),(2760,-610),
      (2490,-270),(2220,-270),(1910,-480),(1750,-840),(1790,-1180))
SECTOR=4096
ZERO_HEADER=b'\0'*8192
EXPECTED_COLUMNS=807366
SCAFFOLD_SHA='c547c93314e19f303de97bc6c73e2fa3c0fd2469f48b8d06fe88d3210095d15b'
TARGET_REGIONS=frozenset((x,z) for x in (3,4,5) for z in (-3,-2,-1))
EDGES=((-1,0,"west"),(1,0,"east"),(0,-1,"north"),(0,1,"south"))
FULL_AIR={'minecraft:air','minecraft:cave_air','minecraft:void_air'}

def digest(path):
    with path.open('rb') as f:return file_digest(f,'sha256').hexdigest()

def curve(t):
    t=max(0,min(1,t))
    return t*t*(3-2*t)

def scanline(z):
    q=z+.5
    edges=sorted(x+(u-x)*(q-y)/(v-y) for (x,y),(u,v) in zip(POLY,POLY[1:]+POLY[:1])
                 if min(y,v)<=q<max(y,v))
    return tuple((ceil(a-.5),ceil(b-.5)) for a,b in zip(edges[::2],edges[1::2]))

def occupied(payload,rx,rz):
    if len(payload)<8192 or len(payload)%SECTOR:raise ValueError('bad native region header')
    ids=set();used=set()
    for p in range(1024):
        off=int.from_bytes(payload[4*p:4*p+3],'big');n=payload[4*p+3]
        if off==0 and n==0:continue
        if off<2 or not n or (off+n)*SECTOR>len(payload):raise ValueError('bad native allocation')
        sectors=set(range(off,off+n))
        if used&sectors:raise ValueError('native allocation overlap')
        used|=sectors
        ids.add((32*rx+p%32,32*rz+p//32))
    return ids

def chunk_columns(cx,cz,rows,all_old,outline):
    if (cx,cz) in all_old:return
    left,right,north,south=((cx-1,cz) in all_old,(cx+1,cz) in all_old,
                           (cx,cz-1) in all_old,(cx,cz+1) in all_old)
    x0,z0=16*cx,16*cz
    for z,row in enumerate(rows):
        if (z<2 and north) or (z>13 and south):continue
        for a,b in outline.get(z0+z,()):
            low=max(2 if left else 0,a-x0);high=min(14 if right else 16,b-x0)
            for x in range(low,high):
                if row&(1<<x):yield x,z

def read_guide(scaffold):
    with gzip.open(scaffold,'rb') as f:
        raw=f.read(16*1024*1024+1)
    if len(raw)>16*1024*1024:raise ValueError('oversized relief guide')
    q=json.loads(raw)
    if (q['schema'],q['exactSource'],q['layoutSha256'],q['cellSize'],q['nativeBlocksCreated'])!=(
            'origins/terrain-relief-authoring-scaffold/1',CURRENT_GEOMETRY,PLAN_SHA,16,False):
        raise ValueError('expected coarse guide from exact current parent, not a voxel import')
    guide={(cx,cz):h for cx,cz,h,mat,wet,n,anchored in q['fields'][REALM]}
    if len(guide)!=len(q['fields'][REALM]):raise ValueError('duplicate guide cell')
    return guide

def native_anchors(source,listing):
    out={}
    for rx,rz in TARGET_REGIONS:
        member=listing.get((rx,rz))
        if member is None:continue
        for cx,cz,data in region_chunks(source.read(member),rx,rz,decoder=native_decode):
            if abs(cx-143)>42 or abs(cz+56)>44:continue
            tops={}
            for (x,y,z),m in data.items():
                if m not in FULL_AIR and y>tops.get((x,z),(-65,None))[0]:
                    tops[x,z]=(y,m)
            solid=[y for y,m in tops.values() if m in FLOORS]
            if len(solid)>=16:out[cx,cz]=float(median(solid))
    return out

def native_decode(raw,cx,cz):
    return parse_chunk(raw,cx,cz,persistent_spruce=True,extra_dry={'moss_block'},wetland_plants=True)

def interpolated(guide,x,z,cx,cz):
    u,v=(x+.5-8)/16,(z+.5-8)/16
    a,b=floor(u),floor(v);tx,tz=u-a,v-b
    vals=((a,b,(1-tx)*(1-tz)),(a+1,b,tx*(1-tz)),(a,b+1,(1-tx)*tz),(a+1,b+1,tx*tz))
    return sum(w*guide.get((i,j),guide[cx,cz]) for i,j,w in vals)

def make_cells(cx,cz,columns,guide,anchors,river):
    local=[(16*u+8,16*v+8,g) for (u,v),g in anchors.items() if abs(u-cx)<=4 and abs(v-cz)<=4]
    for a,b in columns:
        x,z=16*cx+a,16*cz+b
        base=interpolated(guide,x,z,cx,cz)
        distance=line_dist(x/SCALE,z/SCALE,river)*SCALE
        # Broad paired ridges; no PRNG, no independent per-block height jitter.
        loft=1.9*sin((.76*x+.48*z)/42)+1.2*sin((z-.21*x)/24)
        channel=3.4*(1-curve((distance-10)/32))
        h=base+loft-channel
        if local:
            ds=[(hypot(x+.5-u,z+.5-v),q) for u,v,q in local]
            weight=[(curve(1-d/57)**2,q) for d,q in ds if d<57]
            if weight:
                total=sum(w for w,q in weight)
                near=1-curve((min(d for d,q in ds)-11)/44)
                h=(1-near)*h+near*sum(w*q for w,q in weight)/total
        y=round(h)
        if not 44<=y<=188:raise ValueError('native substrate height outside reviewed envelope')
        if distance<19 and y<105:
            material,sub='clay','tuff'
        elif distance<74 or y<105:
            material,sub=('tuff' if sin((x+z*.61)/73)>.08 else 'andesite'),'andesite'
        elif y>=138:
            material,sub=('smooth_basalt' if sin((x-.55*z)/69)>.42 else 'basalt'),'andesite'
        else:
            material,sub='andesite','tuff'
        yield a,b,y,'minecraft:'+material,'minecraft:'+sub

def pack_chunk(cx,cz,columns,guide,anchors,river,metrics,sample):
    cells={}
    tops={}
    for x,z,y,cap,sub in make_cells(cx,cz,columns,guide,anchors,river):
        tops[x,z]=y
        metrics['newColumns']+=1
        metrics['surface:'+cap]+=1
        metrics['minY']=min(metrics['minY'],y)
        metrics['maxY']=max(metrics['maxY'],y)
        for yy in range(y-13,y-2):cells[x,yy,z]='minecraft:andesite'
        for yy in (y-2,y-1):cells[x,yy,z]=sub
        cells[x,y,z]=cap
    for (x,z),y in tops.items():
        for dx,dz in ((1,0),(0,1)):
            adjacent=tops.get((x+dx,z+dz))
            if adjacent is not None:
                step=abs(adjacent-y)
                metrics['examinedInternalAdjacencies']+=1
                metrics['internalStepsAboveOne']+=step>1
                metrics['maxInternalStep']=max(metrics['maxInternalStep'],step)
    if not cells:raise ValueError('no columns to encode')
    metrics['newVoxels']+=len(cells)
    raw=chunk_nbt(cx,cz,cells)
    if sample and parse_chunk(raw,cx,cz)!=cells:raise ValueError('new native sample did not roundtrip')
    payload=b'\x02'+zlib.compress(raw,5)
    packet=i32(len(payload))+payload
    n=ceil(len(packet)/SECTOR)
    if not 1<=n<=64:raise ValueError('substrate allocation overflow')
    return packet.ljust(n*SECTOR,b'\0'),n

def member_info(name):
    info=ZipInfo(name,(2026,1,1,0,0,0))
    info.compress_type=ZIP_DEFLATED
    return info

def member_at(rx,rz):
    return f'region/r.{rx}.{rz}.mca'

def write(archive,mask,scaffold,plan,out,*,sample_only=False):
    if archive.resolve()==out.resolve() or digest(archive)!=LATE_FRONTS or digest(plan)!=PLAN_SHA or digest(scaffold)!=SCAFFOLD_SHA:
        raise ValueError('incorrect late-front source or design')
    raw_mask=gzip.decompress(mask.read_bytes())
    masks,totals=owners(raw_mask)
    guide=read_guide(scaffold)
    river=json.loads(plan.read_bytes())[REALM]['river']
    outline={z:scanline(z) for z in range(min(z for _,z in POLY),max(z for _,z in POLY))}
    with ZipFile(archive) as parent:
        listing={}
        for name in parent.namelist():
            mt=GEOMETRY_REGION.fullmatch(name)
            if mt:
                key=tuple(map(int,mt.groups()))
                if key in listing:raise ValueError('duplicate native member')
                listing[key]=name
        old=set()
        for (rx,rz),name in listing.items():old.update(occupied(parent.read(name),rx,rz))
        keys=sorted(TARGET_REGIONS if not sample_only else {(4,-2)})
        anchors=native_anchors(parent,listing)
        # Bucket chunk masks once; no whole-world voxel grid.
        selected={key:[] for key in keys}
        for (cx,cz),by_realm in masks.items():
            key=cx//32,cz//32
            if key in selected and REALM in by_realm and (cx,cz) not in old:
                selected[key].append((cx,cz,by_realm[REALM]))
        receipt={'schema':'origins/zapdos-east-substrate/1','parentSha256':LATE_FRONTS,
            'reserveSha256':sha256(raw_mask).hexdigest(),'scaffoldSha256':digest(scaffold),
            'scaffoldAnchorSource':CURRENT_GEOMETRY,'refreshedLateFrontAnchors':len(anchors),
            'outlineXZ':POLY,'oldNativeChunksPreserved':len(old),'oldGeometryPacketsByteIdentical':True,
            'nativeSettlementOrGameplay':False,'visualApproval':False,'waterActivated':False,
            'detachedDryRouteBufferBlocks':2,'layerThickness':14,'sampleOnly':sample_only,'regions':{},'detachedSeams':[]}
        with out.open('xb') as f,ZipFile(f,'w',ZIP_DEFLATED,compresslevel=6) as dst:
            # Carry exact old regions and explicit parent evidence. Only append new chunks in changed regions.
            for k,name in sorted(listing.items()):
                if k not in keys:dst.writestr(member_info(name),parent.read(name),compress_type=ZIP_DEFLATED,compresslevel=6)
            for rx,rz in keys:
                name=member_at(rx,rz)
                baseline=parent.read(listing[rx,rz]) if (rx,rz) in listing else ZERO_HEADER
                head=bytearray(baseline[:8192])
                metrics=Counter(newColumns=0,newVoxels=0,newChunks=0,decodedSamples=0,minY=319,maxY=-64)
                with SpooledTemporaryFile(max_size=4*1024*1024) as buf:
                    buf.write(baseline[8192:])
                    for cx,cz,rows in sorted(selected[rx,rz],key=lambda c:(c[1],c[0])):
                        columns=tuple(chunk_columns(cx,cz,rows,old,outline))
                        if not columns:continue
                        for dx,dz,direction in EDGES:
                            if (cx+dx,cz+dz) in old and any(
                                x==(2 if dx<0 else 13) if dx else z==(2 if dz<0 else 13)
                                for x,z in columns):
                                receipt['detachedSeams'].append([cx,cz,direction,cx+dx,cz+dz])
                        pos=cx%32+32*(cz%32)
                        if head[pos*4:pos*4+4]!=b'\0'*4:raise ValueError('attempt to replace old packet')
                        sample=metrics['newChunks']==0 or metrics['newChunks']%256==0
                        payload,n=pack_chunk(cx,cz,columns,guide,anchors,river,metrics,sample)
                        offset=2+buf.tell()//SECTOR
                        head[pos*4:pos*4+4]=offset.to_bytes(3,'big')+bytes((n,))
                        buf.write(payload);metrics['newChunks']+=1;metrics['decodedSamples']+=sample
                        if sample_only and metrics['newChunks']>=16:break
                    for pos in range(1024):
                        old_entry=baseline[pos*4:pos*4+4]
                        if old_entry!=b'\0'*4 and head[pos*4:pos*4+4]!=old_entry:
                            raise ValueError('old packet header changed')
                    buf.seek(0)
                    if buf.read(len(baseline)-8192)!=baseline[8192:]:
                        raise ValueError('old packet bytes changed')
                    buf.seek(0)
                    with dst.open(member_info(name),'w') as member:
                        member.write(head);shutil.copyfileobj(buf,member,1<<20)
                receipt['regions'][name]=dict(metrics)
            count=sum(m['newColumns'] for m in receipt['regions'].values())
            if not sample_only and count!=EXPECTED_COLUMNS:raise ValueError(f'expected {EXPECTED_COLUMNS} untouched columns, got {count}')
            if not count:raise ValueError('no native substrate generated')
            receipt['newColumns']=count;receipt['realmReserveColumns']=totals[REALM]
            receipt['detachedSeamCount']=len(receipt['detachedSeams'])
            dst.writestr(member_info('substrate-receipt.json'),json.dumps(receipt,indent=2)+'\n')
            dst.writestr(member_info('provenance/parent-geometry-receipt.json'),parent.read('geometry-receipt.json'))
    return receipt

if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    for a in ('archive','mask','scaffold','plan','out'):ap.add_argument('--'+a,type=Path,required=True)
    ap.add_argument('--sample-only',action='store_true',help='16 encoded chunks in one region, not the broad prototype')
    b=ap.parse_args()
    print(json.dumps(write(b.archive,b.mask,b.scaffold,b.plan,b.out,sample_only=b.sample_only),indent=2))
