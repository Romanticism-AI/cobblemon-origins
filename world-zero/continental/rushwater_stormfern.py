"""Guarded optional Stormfern host planting, without harvest registration or activation."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from realm_harvest import PROFILES

import continental as continent
import rushwater_flats as wetland
from moraine_approach import unpack

NS='origins_rushwater_fern'
MASK_SHA='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
FLATS_JOB_SHA='cd0c4888871e18a009aab1ff5d69dfe1c29071313486411ff9bdefb98f52a1f8'
NODES=(((923,70,567),(923,70,568)),((929,71,580),(928,71,580)),((943,71,570),(944,71,570)))
FULL_GROUND={'tuff','clay','andesite','polished_tuff'}


def down(p,n=1):x,y,z=p;return x,y-n,z
def pos(p):return ' '.join(map(str,p))


def bound(raw,job_raw):
    profile=PROFILES['zapdos']
    if (profile['host'],profile['tool_cmd'],profile['cmd'])!=('fern',423230,423231):
        raise ValueError('Approved Zapdos botanical IDs or fern host changed')
    if (sha256(raw).hexdigest(),sha256(job_raw).hexdigest())!=(MASK_SHA,FLATS_JOB_SHA):
        raise ValueError('Expected exact existing canonical Rushwater ownership and job')
    prior,priorwater,dry,preview,path_a,path_b=wetland.build()
    if unpack(json.loads(job_raw))!=dry:
        raise ValueError('Rushwater block evidence differs from approved job')
    placed={**prior,**dry}
    reachable=wetland.sparse.vox_walk(placed,wetland.HUNT)
    owner,_=continent.ownership(json.loads(continent.PLAN.read_text()))
    nodes=[]
    for host,feet in NODES:
        support=down(host);base=down(host,2);stand_support=down(feet)
        head=down(feet,-1);over=down(host,-1)
        if continent.realm_at(owner,*host[::2])!='zapdos' or continent.realm_at(owner,*feet[::2])!='zapdos':
            raise ValueError('Would place outside Zapdos')
        if abs(host[0]-feet[0])+abs(host[2]-feet[2])!=1 or feet[1]-host[1] not in (0,1):
            raise ValueError('Not adjacent under approved harvest geometry')
        if feet not in reachable or dry.get(base) not in FULL_GROUND or dry.get(stand_support) not in FULL_GROUND:
            raise ValueError('No reachable dry foot or stable full existing base')
        if any(p in placed or p in priorwater or p in preview for p in (support,host,over,feet,head)):
            raise ValueError('Cannot authorize placing over a previously present voxel')
        if any((host[0]+x,host[2]+z) in q for x in (-1,0,1) for z in (-1,0,1) for q in (path_a,path_b)):
            raise ValueError('Host would block adjacent declared dry walk')
        nodes.append(dict(host=host,support=support,feet=feet,head=head,host_clear_above=over,
                 terrain_support=dict(xyz=base,block=dry[base]),stance_support=dict(xyz=stand_support,block=dry[stand_support]),
                 placement=[dict(xyz=support,block='minecraft:dirt'),dict(xyz=host,block='minecraft:fern')],
                 field_walk_from_habitat_steps=reachable[feet],already_has_host=False))
    return nodes,dict(schema='origins.rushwater-stormfern.placement.v1',realm='zapdos',
        area='Rushwater Flats',coordinates='canonical_world_absolute',status='candidate_operator_placement_only_not_registered_not_installed',
        requires_existing_world_build_score=2,needs_loaded_chunks_and_no_players=True,
        mask_sha256=MASK_SHA,prior_rushwater_sparse_job_sha256=FLATS_JOB_SHA,
        profile=dict(host='minecraft:fern',tool=profile['tool_name'],tool_model_id=profile['tool_cmd'],
            output=profile['name'],output_model_id=profile['cmd'],output_base=profile['material']),
        unchanged_harvest_semantics='The existing harvest provider, registration gate and tool issuance are not called or modified.',
        actual_host_absent_until_operator_placement=True,
        nodes=nodes)


def functions(nodes):
    def file(n):return f'data/{NS}/function/{n}.mcfunction'
    def format(ls):return '\n'.join(ls)+'\n'
    needs=['execute unless score #build owz_state matches 2 run return 0','execute if entity @a run return 0']
    validate=[];write=[];confirm=[]
    for n in nodes:
        h=pos(n['host']);s=pos(n['support']);f=pos(n['feet'])
        stand=n['stance_support'];base=n['terrain_support']
        validate+= [f'execute unless loaded {h} run return 0',
            f'execute unless loaded {f} run return 0',
            f'execute unless block {pos(base["xyz"])} minecraft:{base["block"]} run return 0',
            f'execute unless block {pos(stand["xyz"])} minecraft:{stand["block"]} run return 0',
            f'execute unless block {f} minecraft:air run return 0',
            f'execute unless block {pos(n["head"])} minecraft:air run return 0',
            f'execute unless block {pos(n["host_clear_above"])} minecraft:air run return 0',
            f'execute unless block {s} minecraft:air unless block {s} minecraft:dirt run return 0',
            f'execute unless block {h} minecraft:air unless block {h} minecraft:fern run return 0',
            f'execute if block {h} minecraft:fern unless block {s} minecraft:dirt run return 0']
        write+= [f'execute if block {s} minecraft:air run setblock {s} minecraft:dirt keep',
                 f'execute if block {s} minecraft:dirt if block {h} minecraft:air run setblock {h} minecraft:fern keep']
        confirm += [f'execute unless loaded {h} run return 0',
                    f'execute unless block {s} minecraft:dirt run return 0',
                    f'execute unless block {h} minecraft:fern run return 0']
    return {
       'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'Private manual Rushwater fern placement; no harvest provider'}})+'\n',
       file('place'):format([*needs,f'execute in minecraft:overworld run return run function {NS}:place_checked']),
       file('place_checked'):format([*needs,'execute unless dimension minecraft:overworld run return 0',
           f'execute unless function {NS}:preflight run return 0',*write,f'return run function {NS}:placed_check']),
       file('preflight'):format([*needs,'execute unless dimension minecraft:overworld run return 0',*validate,'return 1']),
       file('placed_check'):format(['execute unless dimension minecraft:overworld run return 0',*confirm,'return 1'])}


def emit(raw,job_raw,out):
    nodes,report=bound(raw,job_raw); files=functions(nodes)
    out.mkdir(parents=True,exist_ok=True)
    with ZipFile(out/'Rushwater-Stormfern-Placement.zip','w',ZIP_DEFLATED) as z:
        for n,c in sorted(files.items()):
            z.writestr(ZipInfo(n,(2026,1,1,0,0,0)),c.encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
    (out/'Rushwater-Stormfern-Placement-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--mask',required=True,type=Path)
    p.add_argument('--rushwater-job',required=True,type=Path);p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();raw=a.mask.read_bytes()
    if raw[:2]==b'\x1f\x8b':raw=gzip.decompress(raw)
    r=emit(raw,a.rushwater_job.read_bytes(),a.out)
    print(r)


if __name__=='__main__':main()
