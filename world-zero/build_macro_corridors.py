"""Rebuild and audit the authored macro routes. This entry point never changes a world."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

from build_approach_stage import build as build_moraine
from sparse_world import bounded_read, run, strict

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'continental'))
from freight_and_outwash import job_for
import hangingwater_shelves
import reedglass_approach
import fulgar_approach
import thunderhead_approach
import whiteout_cirque


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return strict(bounded_read(path))


def inspect_jobs(mask_hash, jobs):
    """A job can split one column into spans, but two jobs must not share it."""
    occupied = {}
    holders = set()
    manifest = []
    for source, pack in jobs:
        job = read(source)
        tag = job['job_id']
        if job['mask_sha256'] != mask_hash or tag in holders:
            raise ValueError(f'Wrong mask or repeated job ID: {tag}')
        holders.add(tag)
        additions = set()
        realms = set()
        for chunk in job['chunks']:
            realms.add(chunk['realm'])
            additions.update((chunk['cx']*16+x,chunk['cz']*16+z)
                             for x,z,_,_,_ in chunk['columns'])
        if len(realms)!=1:
            raise ValueError(f'{tag} must remain in one realm')
        clashes = occupied.keys() & additions
        if clashes:
            point = min(clashes)
            raise ValueError(f'{tag} overwrites {occupied[point]} at {point}')
        occupied.update(dict.fromkeys(additions,tag))
        detail = read(pack.with_name('sparse-report.json'))
        if detail['mask_sha256']!=mask_hash or detail['job_id']!=tag:
            raise ValueError(f'Report/sparse job mismatch for {tag}')
        manifest.append({'id':tag,'realm':realms.pop(),'columns':len(additions),
                         'blocks':detail['authored_block_count'],
                         'max_active_chunks':detail['max_temporary_chunks_per_window'],
                         'install':detail['explicit_install_function'],'sha256':digest(pack)})
    return manifest


def stage_leg(mask, out, realm, name, proof, groups):
    raw=bounded_read(mask)
    out.mkdir(parents=True,exist_ok=True)
    paths=[]
    for key, voxels in groups.items():
        job=out/f'{key}.json'
        job.write_text(json.dumps(job_for(realm,key,voxels,raw),separators=(',',':'))+'\n')
        dst=out/key
        run(mask,job,dst,.90)
        paths.append((job,dst/'ORIGINS-Sparse-Terrain-Job.zip'))
    (out/name).write_text(json.dumps(proof,indent=2)+'\n')
    return paths


def stage_moltres(mask, continent, out):
    from moltres.ashford_channel import run as ashford_build
    ashford_build(mask,continent/'Redwash-Quarry-Sparse-Job.json',
                  continent/'Redwash-Quarry-Seam-Proof.json',out)
    return stage_file_jobs(mask,out)


def stage_file_jobs(mask,out):
    paths=[]
    for job in sorted(out.glob('*.json')):
        source=read(job)
        if source.get('schema')!='origins.world-zero.sparse-job.v1':
            continue
        dst=out/source['job_id']
        run(mask,job,dst,.90)
        paths.append((job,dst/'ORIGINS-Sparse-Terrain-Job.zip'))
    if not paths:
        raise ValueError('Ashford did not produce any terrain')
    return paths


def verify_emitted_chain(pairs, milestones):
    from moltres.ashford_channel import independent_walk
    from sparse_world import DRY
    from moraine_approach import unpack
    from continental import PACE
    output={}
    for realm, marks in milestones.items():
        dry={}
        for source, _ in pairs:
            job=read(source)
            if job['chunks'][0]['realm']==realm:
                dry.update(unpack(job))
        stops=[tuple(mark) for mark in marks]
        if not all(value.removeprefix('minecraft:') in DRY for value in dry.values()):
            raise ValueError(f'{realm} has unpredictable or wet authored terrain')
        go=independent_walk(dry,stops[0],stops[-1],stops[1:-1])
        back=independent_walk(dry,stops[-1],stops[0],stops[1:-1])
        n=go['shortest_four_neighbour_steps']
        if n!=back['shortest_four_neighbour_steps']:
            raise ValueError(f'{realm} climbing direction changed mandatory travel distance')
        output[realm]={'candidate_anchors':stops,'from_sanctuary_candidate_steps':
                       [0,*[p['approach_steps'] for p in go['checked_decision_sites']],n],
                       'roundtrip_shortest_steps':n*2,'reference_minutes_one_way':round(n/PACE/60,2)}
    routes=[each['roundtrip_shortest_steps'] for each in output.values()]
    if min(routes)<=0 or max(routes)/min(routes)>1.25:
        raise ValueError('The finished route skeleton exceeds a 25% physical travel spread')
    return output


def build(continent, output, lab=None, java=None, server_jar=None):
    """Read immutable inputs; emit only explicit private preview jobs."""
    if java and not lab:
        raise ValueError('Native parser needs the exact laboratory')
    output.mkdir(parents=True,exist_ok=True)
    mask=continent/'Continental-Masks.json.gz'
    mask_hash=sha256(bounded_read(mask)).hexdigest()
    pairs=[]
    for name, source in (('moraine-shelf-seam','Moraine-Seam-Sparse-Job.json'),
                         ('lockbank-freight','Lockbank-Freight-Sparse-Job.json'),
                         ('redwash-quarry','Redwash-Quarry-Sparse-Job.json')):
        pairs.append((continent/source,continent/name/'ORIGINS-Sparse-Terrain-Job.zip'))
    art1,art2=output/'stillwing-moraine',output/'moraine-iceglass'
    moraine=build_moraine(continent,art1)
    iceglass=hangingwater_shelves.build(continent,art2)
    for phase,report in ((art1,moraine),(art2,iceglass)):
        for tag in report['jobs']:
            pairs.append((phase/f'{tag}.json',phase/tag/'ORIGINS-Sparse-Terrain-Job.zip'))
    whiteout,groups=whiteout_cirque.construct(bounded_read(mask),[art2/f'{tag}.json' for tag in iceglass['jobs']])
    pairs.extend(stage_leg(mask,output/'iceglass-whiteout','articuno','Iceglass-Whiteout-Approach-Proof.json',whiteout,groups))
    wetlands,groups=reedglass_approach.prove()
    pairs.extend(stage_leg(mask,output/'stormlee-reedglass','zapdos','Stormlee-Reedglass-Approach-Proof.json',wetlands,groups))
    fulgar,groups=fulgar_approach.prove()
    pairs.extend(stage_leg(mask,output/'reedglass-fulgar','zapdos','Reedglass-Fulgar-Approach-Proof.json',fulgar,groups))
    thunder,groups=thunderhead_approach.report()
    pairs.extend(stage_leg(mask,output/'fulgar-thunderhead','zapdos','Fulgar-Thunderhead-Approach-Proof.json',thunder,groups))
    ashford_path=output/'emberwell-cinderline'
    pairs.extend(stage_moltres(mask,continent,ashford_path))
    from moltres.quarry_drifts import run as quarry
    quarry_path=output/'cinderline-blackglass'
    quarry(mask,ashford_path,quarry_path)
    pairs.extend(stage_file_jobs(mask,quarry_path))
    from moltres.kilnward_switchbacks import run as kilnward
    kilnward_path=output/'blackglass-ashen-crown'
    molten=kilnward(mask,quarry_path,kilnward_path,ashford=ashford_path,
                    redwash=continent/'Redwash-Quarry-Sparse-Job.json')
    pairs.extend(stage_file_jobs(mask,kilnward_path))
    jobs=inspect_jobs(mask_hash,pairs)
    # Stand on every milestone candidate in the *union of emitted job cells*.
    # This check does not depend on a water preview, route drawing, or on an
    # individual script's assumption about which ledge gets installed first.
    walked=verify_emitted_chain(pairs, {
        'articuno': (moraine['from_feet'],moraine['to_feet'],iceglass['to_feet'],whiteout['to_feet']),
        'zapdos': (wetlands['start'],wetlands['end'],fulgar['end'],thunder['end']),
        'moltres': (molten['whole_dry_chain']['start'],read(ashford_path/'ashford-corridor-proof.json')['end'],
                    read(quarry_path/'quarry-drifts-proof.json')['end'],molten['end']),
    })
    if java:
        from qa.verify_with_minecraft import audit
        core=lab/'ORIGINS-World-Zero-1.21.1.zip'
        manifest=read(lab/'world-lab-manifest.json')
        addons=[]
        for filename,expected in manifest['pack_files'].items():
            p=lab/filename
            if digest(p)!=expected:
                raise ValueError(f'Lab manifest digest mismatch: {filename}')
            if p!=core:
                addons.append(p)
        if core.name not in manifest['pack_files']:
            raise ValueError('Lab manifest missing the required core checksum')
        audit(core,java,server_jar,addons+[pack for _,pack in pairs])
    result={'schema':'origins.world-zero.combined-macro.v1','mask_sha256':mask_hash,
            'installation_authorized':False,'installed':False,'player_tested':False,
            'parsed_with_minecraft':bool(java),'jobs':jobs,
            'authored_columns':sum(j['columns'] for j in jobs),
            'authored_blocks':sum(j['blocks'] for j in jobs),
            'exact_stillwing_to_iceglass_steps':iceglass['full_from_stillwing_steps'],
            'exact_iceglass_to_whiteout_steps':whiteout['exact_steps'],
            'exact_stormlee_to_reedglass_steps':wetlands['physical_steps'],
            'exact_reedglass_to_fulgar_steps':fulgar['physical_steps'],
            'exact_stormlee_to_thunderhead_steps':thunder['full_realm_geometry_steps_from_stormlee'],
            'verified_emitted_dry_chain':walked}
    (output/'Macro-Corridor-Manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--continent',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--lab',type=Path)
    p.add_argument('--java')
    p.add_argument('--server-jar',type=Path)
    args=p.parse_args()
    result=build(args.continent,args.output_dir,args.lab,args.java,args.server_jar)
    print(json.dumps({k:v for k,v in result.items() if k!='jobs'},indent=2))
