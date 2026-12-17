"""Verified optional physical normal copper hosts, without harvest or realm activation."""
from __future__ import annotations

import argparse
import ast
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

import ashford_ember_scrape as terrain
import scoria_foothills as scoria
import sparse_world as sparse

NS='origins_compose'
MODULE='resource/blackglass_copper'
ORE='minecraft:copper_ore'
FIELD_JOB_SHA='d83bbc99bfaff569f57d3f9f8d41ff912204d445e5fb32f8ea6b1681b4d87b7e'
FIELD_PROOF_SHA='70e8784cce1422f2a8325e8d8e7e08c9f75d9cf7dbd1b0f64290f7ae125f674e'
PROFILE={'realm':3,'host':'copper_ore','tool':'wooden_pickaxe','tool_name':'Ashford Pick',
         'tool_cmd':423232,'material':'raw_copper','name':'Blackglass Copper','cmd':423233}
NODES=(
    ('basalt_shoulder',(-1077,99,665),(-1077,99,664),'minecraft:basalt'),
    ('calcite_rib',(-1031,94,713),(-1032,94,713),'minecraft:calcite'),
    ('dry_fan',(-967,91,675),(-968,91,675),'minecraft:terracotta'),
)


def read_profile(path):
    raw=sparse.bounded_read(path)
    tree=ast.parse(raw,filename=path.name)
    candidates=[]
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(a,ast.Name) and a.id=='PROFILES' for a in node.targets):
            candidates.append(node.value)
    if len(candidates)!=1 or not isinstance(candidates[0],ast.Dict):
        raise ValueError('Expected explicit approved realm_harvest PROFILES dictionary')
    profile=candidates[0];matches=[]
    for k,v in zip(profile.keys,profile.values):
        if isinstance(k,ast.Constant) and k.value=='moltres':matches.append(v)
    if len(matches)!=1:raise ValueError('Approved Moltres profile missing')
    chosen=matches[0]
    if isinstance(chosen,ast.Call) and isinstance(chosen.func,ast.Name) and chosen.func.id=='dict' and not chosen.args:
        vals={k.arg:ast.literal_eval(k.value) for k in chosen.keywords}
    elif isinstance(chosen,ast.Dict):vals=ast.literal_eval(chosen)
    else:raise ValueError('Approved Moltres harvest profile is not static data')
    for k,v in PROFILE.items():
        if type(vals.get(k)) is not type(v) or vals[k]!=v:raise ValueError(f'Approved harvest contract differs: {k}')
    return sha256(raw).hexdigest()


def load_field(job_file,proof_file,mask_file):
    raw=sparse.bounded_read(mask_file);digest=sha256(raw).hexdigest();masks=sparse.parse_masks(sparse.strict(raw))
    job_raw=sparse.bounded_read(job_file);pr=sparse.bounded_read(proof_file)
    if sha256(job_raw).hexdigest()!=FIELD_JOB_SHA or sha256(pr).hexdigest()!=FIELD_PROOF_SHA:
        raise ValueError('Expected exact verified Scoria source and proof')
    meta=sparse.strict(pr)
    if meta['mask_sha256']!=digest or meta['realm']!='moltres':
        raise ValueError('Scoria proof does not bind to exact territorial mask')
    name,chunks=sparse.parse_job(sparse.strict(job_raw),digest,masks)
    if name!='scoria_field' or any(c.realm!='moltres' for c in chunks):
        raise ValueError('Expected canonical dry Moltres field')
    cells={(c.cx*16+x,y,c.cz*16+z):m for c in chunks for (x,y,z),m in c.cells.items()}
    must_keep={(x,z) for section in meta['routes'] for x,y,z in section}
    return cells,must_keep,digest


def standable(cells,p):
    x,y,z=p
    return (cells.get((x,y-1,z),'').removeprefix('minecraft:') in sparse.DRY
            and (x,y,z) not in cells and (x,y+1,z) not in cells)


def evaluate(cells,avoid,nodes=NODES,gate_a=scoria.ASH_GATE,gate_b=scoria.EMBER_GATE):
    result=[];sites=set();hosts={}
    for name,h,p,support in nodes:
        x,y,z=h;u,v,w=p
        if name in sites or h in hosts or abs(x-u)+abs(z-w)!=1 or y!=v or (x,z) in avoid:
            raise ValueError('Host must be distinct, off the route, and face a same-level stand')
        sites.add(name);hosts[h]=ORE
        if cells.get((x,y-1,z))!=support or not standable(cells,h) or not standable(cells,p):
            raise ValueError(f'{name} missing its verified dry host support or floor')
        foot_floor=cells[u,v-1,w]
        result.append({'id':name,'host':h,'host_base':support,'standing_feet':p,'standing_floor':foot_floor})
    placed=cells|hosts
    for node in result:
        p=node['standing_feet']
        if not standable(placed,p):raise ValueError('Other planned host occludes a foot stand')
        a=terrain.navigate(placed,gate_a,p);back=terrain.navigate(placed,p,gate_b)
        node.update(ashford_gate_steps_after_placement=len(a)-1,
                    ember_scrape_gate_steps_after_placement=len(back)-1,
                    existing_copper_in_source=False,
                    setblock_keep_operator_only=True)
    direct=terrain.navigate(placed,gate_a,gate_b)
    reverse=terrain.navigate(placed,gate_b,gate_a)
    return result,(len(direct)-1,len(reverse)-1)


def pos(p):return ' '.join(map(str,p))
def lower(p):return p[0],p[1]-1,p[2]
def above(p):return p[0],p[1]+1,p[2]
def ref(slug,suffix):return f'{NS}:{MODULE}/{slug}/{suffix}'
def in_world(command):return 'execute in minecraft:overworld '+command


def commands(nodes):
    files={'pack.mcmeta':json.dumps({'pack':{'pack_format':48,'description':'Blackglass Copper | manual physical host proof only'}})+'\n'}
    def put(slug,kind,lines):
        files[f'data/{NS}/function/{MODULE}/{slug}/{kind}.mcfunction']='\n'.join(lines)+'\n'
    for site in nodes:
        slug=site['id'];h=site['host'];p=site['standing_feet']
        shared=[
            'execute unless score #build owz_state matches 2 run return 0',
            in_world(f'unless loaded {pos(h)} run return 0'),
            in_world(f'unless loaded {pos(p)} run return 0'),
            in_world(f'unless block {pos(lower(h))} {site["host_base"]} run return 0'),
            in_world(f'unless block {pos(lower(p))} {site["standing_floor"]} run return 0'),
            *(in_world(f'unless block {pos(q)} minecraft:air run return 0') for q in (above(h),p,above(p))),
        ]
        put(slug,'verify',[*shared,in_world(f'unless block {pos(h)} {ORE} run return 0'),'return 1'])
        put(slug,'install',[
            'execute if entity @a run return 0',
            *shared,
            in_world(f'if block {pos(h)} {ORE} run return 1'),
            in_world(f'unless block {pos(h)} minecraft:air run return 0'),
            in_world(f'positioned {pos(h)} if entity @e[dx=0,dy=1,dz=0] run return 0'),
            f'return run {in_world(f"run setblock {pos(h)} {ORE} keep")}',
        ])
    return files


def run(mask,job,proof,harvest,output):
    profile_hash=read_profile(harvest)
    cells,route,digest=load_field(job,proof,mask)
    sites,bidirectional=evaluate(cells,route)
    pack=commands(sites)
    output.mkdir(parents=True,exist_ok=False)
    archive=output/'Blackglass-Copper-Physical-Hosts-Private.zip'
    with ZipFile(archive,'x') as z:
        for name,data in sorted(pack.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),data.encode(),compress_type=ZIP_DEFLATED,compresslevel=9)
    for site in sites:
        site['install_function']=ref(site['id'],'install')
        site['verify_function']=ref(site['id'],'verify')
    info={'schema':'origins.world-zero.blackglass-copper-placement.v1',
          'status':'placement_only_offline_geometry_proof_not_installed','realm':'moltres',
          'mask_sha256':digest,'field_sparse_job_sha256':FIELD_JOB_SHA,
          'field_proof_sha256':FIELD_PROOF_SHA,'approved_harvest_source_sha256':profile_hash,
          'approved_harvest_contract':PROFILE,'sites':sites,'site_count':len(sites),
          'field_gate_steps_after_adding_all_hosts':bidirectional,
          'auto_installed':False,'harvesting_enabled':False,'item_or_reward_issued':False,
          'existing_harvest_state_modified':False,'server_verified':False,'client_verified':False,
          'pack_sha256':sha256(archive.read_bytes()).hexdigest()}
    (output/'Blackglass-Copper-Placement-Proof.json').write_text(json.dumps(info,indent=2,sort_keys=True)+'\n')
    return info


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('mask','field-job','field-proof','harvest-source','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.mask,a.field_job,a.field_proof,a.harvest_source,a.output),indent=2))
