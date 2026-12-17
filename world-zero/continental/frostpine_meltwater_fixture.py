"""Separate private OFF fixture for five already reviewed Frostpine tuff cells."""
from argparse import ArgumentParser
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from audit_frostpine_meltwater import audit, decode_archive, BOWL, AIR
import sparse_world

NS='origins_meltwater_fixture'
GATE='owmw_wet_gate'
NAME='Lower Meltwater Pocket'
WATER='minecraft:water[level=0]'


def proven(hunts,rehearsal,mask_file):
    report=audit(hunts,rehearsal)
    proposal=report['proposal']
    job=json.loads((hunts/'Frostpine-Hollow-Sparse-Job.json').read_bytes())
    raw=decompress(mask_file.read_bytes())
    digest=sha256(raw).hexdigest()
    if digest!=job['mask_sha256']:
        raise ValueError('Territorial mask differs from the exact authored Frostpine job')
    masks=sparse_world.parse_masks(sparse_world.strict(raw))
    targets={tuple(p) for p in proposal['tuff_cells_to_replace_in_a_separate_approved_hydrology_pass']}
    floors={tuple(p) for p in proposal['stone_floor_keep']}
    rim={tuple(p) for p in proposal['same_height_tuff_rim_keep']}
    stances={tuple(p) for p in proposal['bank_stances']}
    if targets!=BOWL or len(rim)!=9 or len(floors)!=5 or len(stances)!=2:
        raise ValueError('Expected the exact surveyed five-cell pocket')
    floor_from=lambda points:{(x,y-1,z) for x,y,z in points}
    if floors!=floor_from(targets) or not floor_from(stances)<=rim:
        raise ValueError('Incomplete basin floor or dry bank rim')
    # Air over sources and all rim/bank headsheets, with no unrelated writes.
    headroom={(x,y+j,z) for x,y,z in targets|rim for j in (1,2)}
    headroom|={(x,y+j,z) for x,y,z in stances for j in (0,1,2)}
    for x,y,z in targets|floors|rim|headroom:
        rows=masks['articuno'].get((x//16,z//16))
        if rows is None or not rows[z%16]&(1<<(x%16)):
            raise ValueError('Fixture witness is outside its Articuno terrain authority')
        if any(a<=x<=c and b<=z<=d for a,b,c,d in sparse_world.BUILT_CORE_EXCLUSIONS):
            raise ValueError('Fixture witness overlaps a protected legacy core')
    with ZipFile(rehearsal) as archive:
        read=decode_archive(archive)
        for points,expected in ((targets|rim,'minecraft:tuff'),(floors,'minecraft:stone'),(headroom,AIR)):
            for point in points:
                if read(point)!=expected:
                    raise ValueError(f'Anvil witness changed at {point}: expected {expected}')
    return dict(proposal=proposal,pins=report['reviewed'],mask_sha256=digest,
                targets=sorted(targets),floors=sorted(floors),rim=sorted(rim),
                headroom=sorted(headroom),stances=sorted(stances))


def build(site=None):
    f={}
    def put(key,*lines):f[key]='\n'.join(lines)+'\n'
    def pos(p):return ' '.join(map(str,p))
    def need(predicate):return 'execute unless '+predicate+' run return 0'
    def call(key):return f'function {NS}:{key}'
    def blocks(points,name):
        return [need(f'block {pos(p)} {name}') for p in points]
    put('load',f'scoreboard objectives add {GATE} dummy',f'scoreboard players set #armed {GATE} 0')
    if not site:
        return f
    targets=site['targets']
    if set(targets)!=BOWL or len(targets)!=5:
        raise ValueError('Fixture never compiles for other coordinates')
    witness=set(targets+site['floors']+site['rim']+site['headroom'])
    all_chunks={((x//16)*16+8,(z//16)*16+8) for x,_,z in witness}
    put('guard/substrate',need('dimension minecraft:overworld'),
        *(need(f'loaded {x} 104 {z}') for x,z in sorted(all_chunks)),
        *blocks(site['floors'],'minecraft:stone'),*blocks(site['rim'],'minecraft:tuff'),
        *blocks(site['headroom'],AIR),'return 1')
    put('guard/fresh',need(call('guard/substrate')),*blocks(targets,'minecraft:tuff'),'return 1')
    put('verify/wet',need(call('guard/substrate')),*blocks(targets,WATER),'return 1')
    alone='execute if entity @a run return 0'
    put('operator/arm',alone,need(call('guard/fresh')),
        f'scoreboard players set #armed {GATE} 1','return 1')
    put('operator/disarm',f'scoreboard players set #armed {GATE} 0','return 1')
    put('operator/place',alone,need(f'score #armed {GATE} matches 1'),need(call('guard/fresh')),
        # All read-only preflight completes before the first write. There are
        # exactly five intentional replacements; no generic carve command.
        *(f'setblock {pos(p)} {WATER} replace' for p in targets),
        f'scoreboard players set #armed {GATE} 0','return run '+call('verify/wet'))
    return f


def write(out,site):
    f=build(site)
    with ZipFile(out,'x') as z:
        def emit(name,text):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),text,compress_type=ZIP_DEFLATED,compresslevel=9)
        emit('pack.mcmeta',json.dumps({'pack':{'pack_format':48,'description':NAME+' · private source-water fixture (OFF)'}}))
        emit('data/minecraft/tags/function/load.json',json.dumps({'values':[NS+':load']}))
        for name,body in sorted(f.items()):
            emit(f'data/{NS}/function/{name}.mcfunction',body)
        if site:
            emit('origins-meltwater-private-fixture.json',json.dumps({
                'site':NAME,**site,'start_off':True,'private_only':True,'conditional_explicit_operator_only':True,
                'wets_existing_world_automatically':False,'fishing_or_reward_source':False,'native_verified':False,
            },sort_keys=True))
    return sha256(out.read_bytes()).hexdigest()


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    p.add_argument('--hunts',type=Path,required=True)
    p.add_argument('--rehearsal',type=Path,required=True)
    p.add_argument('--mask',type=Path,required=True)
    a=p.parse_args()
    print(write(a.out,proven(a.hunts,a.rehearsal,a.mask)))
