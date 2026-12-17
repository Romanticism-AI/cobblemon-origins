"""Archive fresh, read-back-verified Minecraft 1.21.1 region geometry, with no world boot."""
from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import json
import math
import os
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sparse_world as sparse
from save_evidence import NBT

VERSION=3955
SECTOR=4096
MIN_Y=-64
MAX_SELECTED=24_000
MAX_CELLS=8_000_000
MAX_JOBS=256
MAX_REGION_BYTES=(1024*64+2)*SECTOR
AIR='minecraft:air'
HEIGHTS=('MOTION_BLOCKING','MOTION_BLOCKING_NO_LEAVES','OCEAN_FLOOR','WORLD_SURFACE')


def u16(b):return struct.pack('>H',b)
def i32(b):return struct.pack('>i',b)
def i64(b):return struct.pack('>q',b)
def string(s):
    raw=s.encode()
    return u16(len(raw))+raw


def field(tag,key,value):
    return bytes((tag,))+string(key)+value


def compound(fields):
    return b''.join(fields)+b'\0'


def root(fields):return b'\x0a\0\0'+compound(fields)


def tag_list(sub,values):
    return bytes((sub,))+i32(len(values))+b''.join(values)


def tag_array(values):
    return i32(len(values))+b''.join(struct.pack('>Q',word) for word in values)


def padded_words(values,bits):
    per=64//bits
    words=[0]*math.ceil(len(values)/per)
    mask=(1<<bits)-1
    for i,k in enumerate(values):
        if k&~mask:raise ValueError('Encountered value outside the palette width')
        words[i//per]|=k<<((i%per)*bits)
    return words


def decode_words(raw,bits,n):
    per=64//bits
    if len(raw)!=math.ceil(n/per)*8:raise ValueError('Invalid palette word count')
    words=tuple(x[0] for x in struct.iter_unpack('>Q',raw))
    mask=(1<<bits)-1
    return [(words[i//per]>>((i%per)*bits))&mask for i in range(n)]


def chunk_nbt(cx,cz,cells):
    sections=defaultdict(dict)
    height=[0]*256
    for (x,y,z),material in cells.items():
        if not 0<=x<16 or not 0<=z<16 or not MIN_Y<=y<=318:
            raise ValueError('Chunk cell outside dry build envelope')
        sections[y//16][x+(z<<4)+((y%16)<<8)]=material
        col=x+(z<<4);height[col]=max(height[col],y-MIN_Y+1)
    encoded=[]
    for sy,voxels in sorted(sections.items()):
        palette=([AIR] if len(voxels)!=4096 else [])+sorted(set(voxels.values()))
        indices={b:i for i,b in enumerate(palette)}
        entries=[compound([field(8,'Name',string(v))]) for v in palette]
        data=[]
        if len(palette)>1:
            values=[indices[voxels[i]] if i in voxels else indices[AIR] for i in range(4096)]
            data=[field(12,'data',tag_array(padded_words(values,max(4,(len(palette)-1).bit_length()))))]
        states=compound([field(9,'palette',tag_list(10,entries)),*data])
        biome=compound([field(9,'palette',tag_list(8,[string('minecraft:plains')]))])
        encoded.append(compound([field(1,'Y',struct.pack('>b',sy)),field(10,'block_states',states),field(10,'biomes',biome)]))
    hm=tag_array(padded_words(height,9))
    return root([
        field(3,'DataVersion',i32(VERSION)),field(3,'xPos',i32(cx)),field(3,'zPos',i32(cz)),
        field(3,'yPos',i32(-4)),field(8,'Status',string('minecraft:full')),
        field(4,'LastUpdate',i64(0)),field(4,'InhabitedTime',i64(0)),
        field(1,'isLightOn',b'\0'),field(9,'sections',tag_list(10,encoded)),
        field(9,'block_entities',tag_list(10,[])),field(9,'block_ticks',tag_list(10,[])),
        field(9,'fluid_ticks',tag_list(10,[])),
        field(9,'PostProcessing',tag_list(9,[tag_list(2,[]) for _ in range(24)])),
        field(10,'Heightmaps',compound([field(12,n,hm) for n in HEIGHTS])),
        field(10,'structures',compound([field(10,'starts',b'\0'),field(10,'References',b'\0')])),
    ])


def cell_digest(cx,cz,cells):
    h=sha256()
    h.update(struct.pack('>ii',cx,cz))
    for (x,y,z),m in sorted(cells.items()):
        h.update(struct.pack('>BhB',x,y,z));h.update(m.encode()+b'\0')
    return h.hexdigest()


def parse_chunk(raw,cx,cz):
    stream=NBT(raw);c=stream.root()
    if stream.s.read(1) or (c.get('DataVersion'),c.get('xPos'),c.get('zPos'),c.get('yPos'),c.get('Status'))!=(VERSION,cx,cz,-4,'minecraft:full'):
        raise ValueError('Chunk identity/version mismatch')
    if any(c[k] for k in ('block_entities','block_ticks','fluid_ticks')):raise ValueError('Unexpected block entity or tick')
    cells={};seen=set()
    for s in c['sections']:
        sy=s['Y']
        if sy in seen or not -4<=sy<=19:raise ValueError('Invalid section position')
        seen.add(sy)
        if s['biomes']!={'palette':['minecraft:plains']}:raise ValueError('Unexpected biome palette')
        p=s['block_states'];pal=[i['Name'] for i in p['palette']]
        if not pal or len(pal)!=len(set(pal)) or any(k!=AIR and k.removeprefix('minecraft:') not in sparse.DRY for k in pal):
            raise ValueError('Invalid dry palette')
        if len(pal)==1:
            if 'data' in p:raise ValueError('Single palette must be implicit')
            values=(0,)*4096
        else:
            values=decode_words(p['data'],max(4,(len(pal)-1).bit_length()),4096)
        for i,v in enumerate(values):
            if v>=len(pal):raise ValueError('Palette index out of bounds')
            m=pal[v]
            if m!=AIR:
                x=i&15;z=(i>>4)&15;y=sy*16+(i>>8)
                cells[x,y,z]=m
    heights=[0]*256
    for x,y,z in cells:
        i=x+16*z;heights[i]=max(heights[i],y-MIN_Y+1)
    if set(c['Heightmaps'])!=set(HEIGHTS):
        raise ValueError('Incomplete heightmaps')
    for raw_height in c['Heightmaps'].values():
        if decode_words(raw_height,9,256)!=heights:raise ValueError('Heightmap differs from authored dry solids')
    return cells


def make_region(rx,rz,chunks):
    head=bytearray(SECTOR*2);body=bytearray();scope={}
    for cx,cz,cells in chunks:
        if (cx//32,cz//32)!=(rx,rz):raise ValueError('Wrong region assignment')
        pos=(cx%32)+32*(cz%32)
        if pos in scope:raise ValueError('Duplicate region chunk')
        raw=chunk_nbt(cx,cz,cells)
        digest=cell_digest(cx,cz,cells)
        if cell_digest(cx,cz,parse_chunk(raw,cx,cz))!=digest:raise ValueError('Chunk roundtrip failed')
        packed=b'\x02'+zlib.compress(raw,6)
        payload=i32(len(packed))+packed
        n=math.ceil(len(payload)/SECTOR)
        start=2+len(body)//SECTOR
        if not 1<=n<=64 or start>0xffffff:raise ValueError('Chunk allocation limit exceeded')
        head[pos*4:pos*4+4]=start.to_bytes(3,'big')+bytes((n,))
        body.extend(payload)
        body.extend(b'\0'*(n*SECTOR-len(payload)))
        scope[pos]=(cx,cz,digest,len(cells))
    return head+body,scope


def verify_region(raw,rx,rz,scope):
    if not 8192<=len(raw)<=MAX_REGION_BYTES or len(raw)%SECTOR:raise ValueError('Invalid region length')
    used=set();observed=set()
    for pos in range(1024):
        table=raw[pos*4:pos*4+4]
        if table==b'\0'*4:continue
        offset,n=int.from_bytes(table[:3],'big'),table[3]
        span=set(range(offset,offset+n))
        if offset<2 or not n or len(raw)<(offset+n)*SECTOR or span&used or pos not in scope:
            raise ValueError('Unexpected or overlapping region sector')
        used.update(span);observed.add(pos)
        start=offset*SECTOR
        size=int.from_bytes(raw[start:start+4],'big')
        if not 2<=size<=n*SECTOR-4 or raw[start+4]!=2:raise ValueError('Unexpected region codec or size')
        if any(raw[start+4+size:(offset+n)*SECTOR]):raise ValueError('Nonzero sector padding')
        d=zlib.decompressobj()
        decoded=d.decompress(raw[start+5:start+4+size],512_000)
        if not d.eof or d.unused_data or d.unconsumed_tail:raise ValueError('Invalid chunk compression')
        cx=rx*32+pos%32;cz=rz*32+pos//32
        cells=parse_chunk(decoded,cx,cz)
        if (cx,cz,cell_digest(cx,cz,cells),len(cells))!=scope[pos]:
            raise ValueError('On-disk region roundtrip differs from intended voxels')
    if observed!=set(scope) or len(used)!=len(raw)//SECTOR-2:raise ValueError('Region allocation inventory mismatch')


def stage_inputs(db,paths,mask_sha,masks):
    if not 1<=len(paths)<=MAX_JOBS:raise ValueError('Provide 1..256 explicit sparse jobs')
    db.execute('CREATE TABLE chunks(rx INTEGER, rz INTEGER, cx INTEGER, cz INTEGER, job TEXT, blocks BLOB, PRIMARY KEY(rx,rz,cx,cz,job))')
    db.execute('CREATE TABLE owners(cx INTEGER, cz INTEGER, local INTEGER, PRIMARY KEY(cx,cz,local)) WITHOUT ROWID')
    jobs={};total=0
    for p in paths:
        if not p.is_file() or p.is_symlink():raise ValueError('Sparse job must be a regular explicit file')
        raw=sparse.bounded_read(p)
        name,chunks=sparse.parse_job(sparse.strict(raw),mask_sha,masks)
        if name in jobs:raise ValueError('Repeated sparse job ID')
        entries=[(c.cx//32,c.cz//32,c.cx,c.cz,name,
                  zlib.compress(json.dumps([[x,y,z,m] for (x,y,z),m in sorted(c.cells.items())],separators=(',',':')).encode(),1))
                 for c in chunks]
        count=sum(len(c.cells) for c in chunks)
        total+=count
        if total>MAX_CELLS:raise ValueError('Whole-preview cell budget exceeded')
        jobs[name]={'sha256':sha256(raw).hexdigest(),'chunks':len(chunks),'dry_blocks':count}
        for c in chunks:
            occupied={(x,z) for x,_,z in c.cells}
            try:
                db.executemany('INSERT INTO owners VALUES(?,?,?)',((c.cx,c.cz,x+16*z) for x,z in sorted(occupied)))
            except sqlite3.IntegrityError as exc:
                raise ValueError(f'Sparse job {name} overlaps previous jobs at chunk {(c.cx,c.cz)}') from exc
        db.executemany('INSERT INTO chunks VALUES(?,?,?,?,?,?)',entries)
    db.commit()
    unique=db.execute('SELECT count(*) FROM (SELECT DISTINCT cx,cz FROM chunks)').fetchone()[0]
    if unique>MAX_SELECTED:raise ValueError('Whole-preview chunk budget exceeded')
    return jobs,total,unique


def iter_region(db,rx,rz):
    previous=None
    owners=set();merged={}
    for cx,cz,job,data in db.execute(
            'SELECT cx,cz,job,blocks FROM chunks WHERE rx=? AND rz=? ORDER BY cx,cz,job',(rx,rz)):
        k=cx,cz
        if previous!=k:
            if previous is not None:yield (*previous,merged)
            previous=k;owners=set();merged={}
        c={(x,y,z):m for x,y,z,m in json.loads(zlib.decompress(data))}
        occupied={(x,z) for x,_,z in c}
        if occupied&owners:raise ValueError(f'Jobs own the same horizontal column in chunk {k}')
        owners.update(occupied);merged.update(c)
    if previous is not None:yield (*previous,merged)


def zip_item(z,name,data):
    handle=ZipInfo(name,(2026,1,1,0,0,0))
    handle.external_attr=(0o100644<<16)
    z.writestr(handle,data,compress_type=ZIP_DEFLATED,compresslevel=4)


def export(mask,paths,output):
    # Atomic no-replace publication. No argument is a save root, no save is opened.
    if output.suffix!='.zip' or os.path.lexists(output):raise ValueError('Expected an absent output ZIP path')
    if not mask.is_file() or mask.is_symlink():raise ValueError('Must supply an explicit regular territorial mask file')
    raw=sparse.bounded_read(mask);mask_sha=sha256(raw).hexdigest()
    masks=sparse.parse_masks(sparse.strict(raw))
    with tempfile.TemporaryDirectory(prefix='.anvil-stage-',dir=output.parent) as stage:
        folder=Path(stage);payload=folder/'geometry.zip'
        with sqlite3.connect(folder/'stage.sqlite3') as db, ZipFile(payload,'x') as z:
            jobs,total,unique=stage_inputs(db,paths,mask_sha,masks)
            columns=db.execute('SELECT count(*) FROM owners').fetchone()[0]
            regions={}
            counts=0
            for rx,rz in db.execute('SELECT DISTINCT rx,rz FROM chunks ORDER BY rx,rz'):
                density,scope=make_region(rx,rz,iter_region(db,rx,rz))
                name=f'region/r.{rx}.{rz}.mca'
                zip_item(z,name,density)
                # Verify the bytes stored inside the actual deliverable, not just input data.
                verify_region(z.read(name),rx,rz,scope)
                block_count=sum(x[3] for x in scope.values());counts+=block_count
                regions[name]={'sha256':sha256(density).hexdigest(),'chunks':len(scope),'dry_blocks':block_count}
            if counts!=total or sum(r['chunks'] for r in regions.values())!=unique:
                raise ValueError('Region count differs from preflight')
            receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','game_version':'1.21.1',
                     'chunk_data_version':VERSION,'mask_sha256':mask_sha,'jobs':jobs,
                     'regions':regions,'terrain_chunks':unique,'dry_columns':columns,'dry_blocks':total,
                     'region_readback_verified':True,'has_world_metadata':False,
                     'runtime_client_verified':False,'runtime_server_verified':False,'realms_activated':[],
                     'import_policy':'region_geometry_preview_only_no_existing_saves'}
            zip_item(z,'geometry-receipt.json',(json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode())
            zip_item(z,'README.txt',b'OFFLINE GEOMETRY ONLY. No level.dat, spawn, entities, datapacks, EULA, or ready-to-play world.\nUse only in a disposable isolated import workspace. Never overwrite an existing save.\n')
        with payload.open('rb') as f:os.fsync(f.fileno())
        os.link(payload,output)
        dirfd=os.open(output.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(dirfd)
        finally:os.close(dirfd)
    return receipt


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mask',type=Path,required=True)
    p.add_argument('--job',type=Path,required=True,action='append')
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    try:
        r=export(a.mask,a.job,a.output)
        print(json.dumps({k:v for k,v in r.items() if k not in ('regions','jobs')} | {'regions':len(r['regions']),'jobs':len(r['jobs'])},indent=2))
    except (ValueError,OSError,sqlite3.Error) as exc:
        p.exit(2,f'Offline Anvil export: {exc}\n')
