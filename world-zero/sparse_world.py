"""Compile selected, authored sparse terrain only, for a disposable World Zero instance."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import gzip
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from export_minecraft import block
from sanctuary_runtime import REALMS

NS='origins_compose'
PREFIX='sparse'
MASK_SCHEMA='origins.world-zero.sparse-mask.v1'
JOB_SCHEMA='origins.world-zero.sparse-job.v1'
MAX_MASK_ENTRIES=131_072
MAX_SELECTED_CHUNKS=384
MAX_WRITTEN_BLOCKS=160_000
MAX_PER_CHUNK=4096
WINDOW=16
Y_REFERENCE=319
MIN_CHUNK,MAX_CHUNK=-1_875_000,1_874_999
ROW=re.compile(r'[0-9a-f]{4}\Z')
ID=re.compile(r'[a-z][a-z0-9_]{0,15}\Z')
# Existing authored cores are exclusions, not input geometry or continental design.
# Furthest authored lab bounds (all nine milestone route fixture). The
# temporary placements are not canonical coordinates in the MMO.
BUILT_CORE_EXCLUSIONS=((0,0,319,799),(-1024,768,-705,1535),(1024,768,1163,1421))
OW='execute in minecraft:overworld '
# Stable dry blocks only for v1. Physics/source fluids, block entities and
# neighbour-dependent states are intentionally not accepted by this compiler.
DRY=frozenset('stone granite polished_granite diorite polished_diorite andesite polished_andesite '
              'deepslate cobbled_deepslate deepslate_bricks tuff polished_tuff tuff_bricks stone_bricks '
              'cobblestone basalt smooth_basalt blackstone calcite bedrock snow_block '
              'obsidian packed_ice blue_ice spruce_planks dark_oak_planks stripped_spruce_log clay copper_block '
              'terracotta white_terracotta yellow_terracotta cyan_terracotta sea_lantern'.split())



def integer(v,lo,hi,name):
    if type(v) is not int or not lo<=v<=hi:raise ValueError(f'{name}: integer {lo}..{hi} required')
    return v


def exact(v,fields,label):
    if not isinstance(v,dict) or set(v)!=set(fields):raise ValueError(f'Invalid {label} fields')


def pos(row):
    return (integer(row['cx'],MIN_CHUNK,MAX_CHUNK,'cx'),integer(row['cz'],MIN_CHUNK,MAX_CHUNK,'cz'))


def metrics(chunks):
    cols=0
    a=b=c=d=None
    for (cx,cz),rows in chunks.items():
        for z,mask in enumerate(rows):
            if not mask:continue
            cols+=mask.bit_count()
            x0=cx*16+(mask&-mask).bit_length()-1;x1=cx*16+mask.bit_length()-1
            zz=cz*16+z
            a=x0 if a is None else min(a,x0);c=x1 if c is None else max(c,x1)
            b=zz if b is None else min(b,zz);d=zz if d is None else max(d,zz)
    area=(c-a+1)*(d-b+1) if cols else 0
    return {'chunks':len(chunks),'columns':cols,'block_bounds':[a,b,c,d] if cols else None,
            'width':c-a+1 if cols else 0,'depth':d-b+1 if cols else 0,
            'unfilled_columns_in_bounds':area-cols,'bounding_box_coverage':round(cols/area,6) if area else 0}


def parse_masks(doc):
    exact(doc,('schema','chunk_size','realms'),'sparse mask')
    if doc['schema']!=MASK_SCHEMA or type(doc['chunk_size'])is not int or doc['chunk_size']!=16:
        raise ValueError('Use sparse mask v1 with 16×16 chunks')
    exact(doc['realms'],REALMS,'realm map')
    out={}
    # Same chunk may contain two realms but the same cell may never be assigned twice.
    occupied={}
    for realm,e in doc['realms'].items():
        exact(e,('chunks',),realm)
        if not isinstance(e['chunks'],list) or not e['chunks']:
            raise ValueError(f'{realm}: nonempty sparse mask required')
        own={}
        for item in e['chunks']:
            exact(item,('cx','cz','rows'),'chunk mask')
            k=pos(item)
            ro=item['rows']
            if (not isinstance(ro,list) or len(ro)!=16 or
                    not all(isinstance(x,str) and ROW.fullmatch(x) for x in ro)):
                raise ValueError('Expected sixteen lowercase four-hex-digit rows')
            values=tuple(int(x,16) for x in ro)
            if k in own or not any(values):raise ValueError('Repeated or empty mask chunk')
            prior=occupied.get(k,(0,)*16)
            if any(p&q for p,q in zip(values,prior)):raise ValueError(f'Territorial mask overlap at chunk {k}')
            occupied[k]=tuple(p|q for p,q in zip(values,prior))
            own[k]=values
            if sum(map(len,out.values()))+len(own)>MAX_MASK_ENTRIES:
                raise ValueError('Mask entry budget exceeded')
        out[realm]=own
    return out


@dataclass(frozen=True)
class Chunk:
    realm:str
    cx:int
    cz:int
    cells:dict


def parse_job(doc,mask_sha,masks):
    exact(doc,('schema','private_test','job_id','mask_sha256','chunks'),'sparse job')
    if doc['schema']!=JOB_SCHEMA or doc['private_test'] is not True:
        raise ValueError('Explicit disposable test opt-in required')
    job=doc['job_id']
    if not isinstance(job,str) or not ID.fullmatch(job):raise ValueError('Invalid job id')
    if doc['mask_sha256']!=mask_sha:raise ValueError('Job does not match exact territorial mask file')
    if not isinstance(doc['chunks'],list) or not 1<=len(doc['chunks'])<=MAX_SELECTED_CHUNKS:
        raise ValueError('Invalid selected-chunk count')
    selected={}; count=0
    for item in doc['chunks']:
        exact(item,('realm','cx','cz','columns'),'selected authored chunk')
        cx,cz=pos(item)
        realm=item['realm']
        if realm not in masks or (cx,cz) not in masks[realm]:raise ValueError('Chunk not in specified realm mask')
        k=cx,cz
        # Only one job ownership record per physical chunk. It may write to part of
        # the chunk, but is never allowed to write a neighbouring realm's cells.
        if k in selected:raise ValueError('Repeated selected chunk')
        if any(cx*16<=x1 and cx*16+15>=x0 and cz*16<=z1 and cz*16+15>=z0
               for x0,z0,x1,z1 in BUILT_CORE_EXCLUSIONS):
            raise ValueError(f'Selected chunk {k} intersects an excluded authored core')
        rows=masks[realm][k]
        if not isinstance(item['columns'],list) or not item['columns']:raise ValueError('Missing authored columns')
        cells={}
        for entry in item['columns']:
            if not isinstance(entry,list) or len(entry)!=5:raise ValueError('Column operation is [local_x,local_z,y_min,y_max,block]')
            x=integer(entry[0],0,15,'local_x');z=integer(entry[1],0,15,'local_z')
            y0=integer(entry[2],-64,Y_REFERENCE-1,'y_min');y1=integer(entry[3],y0,Y_REFERENCE-1,'y_max')
            if not (rows[z] & (1<<x)):raise ValueError('Authored operation outside its realm mask')
            material=block(entry[4])
            if material.removeprefix('minecraft:') not in DRY:
                raise ValueError('v1 uses stable dry blocks only; no fluids, air, gravity or block updates')
            for y in range(y0,y1+1):
                index=x,y,z
                if index in cells:raise ValueError('Overlapping authored operations')
                cells[index]=material
                count+=1
                if len(cells)>MAX_PER_CHUNK or count>MAX_WRITTEN_BLOCKS:raise ValueError('Authored block budget exceeded')
        selected[k]=Chunk(realm,cx,cz,cells)
    return job,tuple(selected[key] for key in sorted(selected))


def row_bands(cells):
    combined=defaultdict(list)
    for (x,y,z),v in cells.items():combined[y,z].append((x,v))
    for (y,z),items in sorted(combined.items()):
        start=end=None;value=None
        for x,v in sorted(items):
            if end is not None and (x!=end+1 or v!=value):
                yield start,end,y,z,value
                start=None
            if start is None:start=x;value=v
            end=x
        yield start,end,y,z,value


def compile_files(job,chunks):
    holder='#'+job
    stage='owzs_stage'
    ns=f'{NS}:{PREFIX}/{job}'
    path=f'{PREFIX}/{job}'
    files={
        'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'World Zero sparse disposable terrain job'}})+'\n',
        'data/minecraft/tags/function/load.json':json.dumps({'values':[ns+'/load']})+'\n',
    }
    def fn(name,rows):
        target=f'data/{NS}/function/{path}/{name}.mcfunction'
        if target in files:raise ValueError('Duplicate sparse function name')
        files[target]='\n'.join(rows)+'\n'
    def f(name):return 'function '+ns+'/'+name
    def later(name,t=1):return 'schedule function '+ns+'/'+name+f' {t}t replace'
    def wait(name):return 'execute if entity @a run return run '+later(name,20)
    def safe_index(c):return f'{c.cx*16} {c.cz*16}'
    fn('load',[f'scoreboard objectives add {stage} dummy','scoreboard objectives add owzm_stage dummy',
               f'scoreboard players add {holder} {stage} 0','scoreboard players add #lock owzm_stage 0'])
    fn('install',['execute if entity @a run return 0',
                  'execute unless score #build owz_state matches 2 run return 0',
                  'execute unless score #lock owzm_stage matches 0 run return 0',
                  f'execute unless score {holder} {stage} matches 0 run return 0',
                  'scoreboard players set #lock owzm_stage 1',
                  f'scoreboard players set {holder} {stage} 1',later('preflight/0/open')])
    fn('status',[f'scoreboard players get {holder} {stage}'])
    fn('abort',[f'scoreboard players set {holder} {stage} 3','scoreboard players set #lock owzm_stage 0','return 0'])
    fn('done',[f'scoreboard players set {holder} {stage} 2','scoreboard players set #lock owzm_stage 0','return 1'])
    windows=[chunks[i:i+WINDOW] for i in range(0,len(chunks),WINDOW)]
    phases=('preflight','place','verify')
    for w,window in enumerate(windows):
        for p,phase in enumerate(phases):
            head=f'{phase}/{w}'
            open_path=head+'/open'
            onward=(f'{phase}/{w+1}/open' if w+1<len(windows) else
                    f'{phases[p+1]}/0/open' if p+1<len(phases) else 'done')
            queries=[]
            for c in window:
                queries.extend([OW+f'store success score #prior {stage} run forceload query '+safe_index(c),
                                 f'execute if score #prior {stage} matches 1 run return run '+f('abort')])
            pins=[]
            for c in window:
                pins.extend([OW+f'store success score #pin {stage} run forceload add '+safe_index(c),
                             f'execute unless score #pin {stage} matches 1 run return run '+f(head+'/abort')])
            fn(open_path,[wait(open_path),*queries,*pins,later(head+'/chunk/0',10)])
            unload=[OW+'run forceload remove '+safe_index(c) for c in window]
            fn(head+'/abort',[*unload,f('abort'),'return 0'])
            for i,chunk in enumerate(window):
                now=f'{head}/chunk/{i}'
                done=[later(f'{head}/chunk/{i+1}')] if i+1<len(window) else [*unload,later(onward)]
                ox,oz=chunk.cx*16,chunk.cz*16
                base=[wait(now),OW+f'unless loaded {ox} 64 {oz} run return run '+later(now,5)]
                ref=f'run return run {f(head+"/abort")}'
                ops=[]
                cells=chunk.cells
                if phase=='preflight':
                    for x,z in sorted({(x,z) for x,_,z in cells}):
                        ops.append(OW+f'unless block {ox+x} {Y_REFERENCE} {oz+z} minecraft:air '+ref)
                    for a,b,y,z,_ in row_bands({v:'air' for v in cells}):
                        ops.append(OW+f'unless blocks {ox+a} {y} {oz+z} {ox+b} {y} {oz+z} {ox+a} {Y_REFERENCE} {oz+z} all '+ref)
                elif phase=='verify':
                    for (x,y,z),v in sorted(cells.items()):
                        ops.append(OW+f'unless block {ox+x} {y} {oz+z} {v} '+ref)
                else:
                    for a,b,y,z,v in row_bands(cells):
                        loc=f'{ox+a} {y} {oz+z}'
                        op=f'setblock {loc} {v}' if a==b else f'fill {loc} {ox+b} {y} {oz+z} {v}'
                        ops.append(OW+'run '+op)
                fn(now,[*base,*ops,*done])
    return files


def strict(raw):
    def no_duplicates(pairs):
        values={}
        for k,v in pairs:
            if k in values:raise ValueError(f'Duplicate JSON key: {k}')
            values[k]=v
        return values
    return json.loads(raw,object_pairs_hook=no_duplicates)


def bounded_read(path):
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rb') as fp:raw=fp.read(48*1024*1024+1)
    if len(raw)>48*1024*1024:raise ValueError('Input byte limit exceeded')
    return raw


@lru_cache(maxsize=1)
def _mask_basis(raw):
    mask_sha=sha256(raw).hexdigest()
    masks=parse_masks(strict(raw))
    report={'schema':'origins.world-zero.sparse-report.v1','mask_sha256':mask_sha,
            'authoring_can_activate_realms':False,'server_tested':False,
            'realms':{r:metrics(mask) for r,mask in sorted(masks.items())},
            'excluded_existing_cores':BUILT_CORE_EXCLUSIONS}
    count=[v['columns'] for v in report['realms'].values()]
    report['realm_area_spread_columns']=max(count)-min(count)
    report['smallest_to_largest_realm_area_ratio']=round(min(count)/max(count),6)
    return mask_sha,masks,report,min(count)/max(count)


def run(mask_file,job_file=None,destination=None,minimum_ratio=None):
    # Cache only the exact decompressed source, not the file path or mtime.
    mask_sha,masks,metadata,ratio=_mask_basis(bounded_read(mask_file))
    report=json.loads(json.dumps(metadata))
    if minimum_ratio is not None and not 0 < minimum_ratio <= 1:raise ValueError('Minimum realm area ratio must be in (0,1]')
    if minimum_ratio is not None and ratio<minimum_ratio:raise ValueError('Realm mask areas fall below requested balance ratio')
    if job_file is None:return report
    job,chunks=parse_job(strict(bounded_read(job_file)),mask_sha,masks)
    files=compile_files(job,chunks)
    report.update(job_id=job,authored_chunk_count=len(chunks),
                  authored_block_count=sum(len(c.cells) for c in chunks),
                  compiled_functions=sum(k.endswith('.mcfunction') for k in files),
                  explicit_install_function=f'{NS}:{PREFIX}/{job}/install',
                  max_temporary_chunks_per_window=min(WINDOW,len(chunks)))
    destination.mkdir(parents=True,exist_ok=False)
    with ZipFile(destination/'ORIGINS-Sparse-Terrain-Job.zip','x') as z:
        for name,content in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),content.encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
    (destination/'sparse-report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mask',type=Path,required=True)
    p.add_argument('--job',type=Path)
    p.add_argument('--output-dir',type=Path)
    p.add_argument('--minimum-realm-area-ratio',type=float)
    args=p.parse_args()
    if (args.job is None)!=(args.output_dir is None):p.error('Use --job and --output-dir together, or validate the territory alone')
    print(json.dumps(run(args.mask,args.job,args.output_dir,args.minimum_realm_area_ratio),indent=2,sort_keys=True))
