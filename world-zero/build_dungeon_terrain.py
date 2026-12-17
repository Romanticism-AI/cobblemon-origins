"""Build present continental dungeon interiors and combine their actual voxel coverage."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'platform'))
from offline_anvil import job_dirs
from sparse_world import bounded_read, parse_job, parse_masks, strict, run


def gameplay_manifest(out):
    manifest=json.loads((ROOT/'encounters/starter/placements.json').read_text())
    for level in (6,10):
        placement=ROOT/f'encounters/starter/placements-level{level}.json'
        if not placement.is_file():
            continue
        added=json.loads(placement.read_text())['rooms']
        if set(manifest['rooms'])&set(added):
            raise ValueError('Duplicate reviewed gameplay site')
        manifest['rooms'].update(added)
    for key,k in manifest['rooms'].items():
        k['proof']=f"{key}/{k['proof']}"
        k['job']=[f"{key}/{p}" for p in k['job']]
    (out/'Starter-Placement-Manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


def build(continent,macro,landmarks,out):
    mask=continent/'Continental-Masks.json.gz'
    raw=bounded_read(mask)
    hash_=sha256(raw).hexdigest()
    masks=parse_masks(strict(raw))
    out.mkdir(parents=True,exist_ok=False)

    def invoke(path, **opts):
        subprocess.run([sys.executable,str(ROOT/path),'--mask',str(mask),
                        *[s for k,v in opts.items() for item in (v if isinstance(v,list) else [v])
                          for s in ('--'+k.replace('_','-'),str(item))]],check=True)

    invoke('continental/moraine_intake_canonical.py',out=out/'moraine')
    invoke('continental/reedglass_sluice_l3.py',out=out/'reedglass')
    invoke('moltres/cinderline_interior.py',ashford=macro/'emberwell-cinderline',
           quarry=macro/'cinderline-blackglass',output=out/'cinderline')
    invoke('continental/whiteout_roost_l10.py',gate_job=landmarks/'Whiteout-Gate-Disjoint-Sparse-Job.json',
           cirque=macro/'iceglass-whiteout',out=out/'whiteout')
    invoke('continental/iceglass_relay_canonical.py',guard=[out/'moraine/moraine_rooms.json',out/'moraine/moraine_return.json'],
           out=out/'iceglass')
    invoke('continental/fulgar_runworks_l6.py',out=out/'fulgar')
    invoke('moltres/blackglass_interior.py',quarry=macro/'cinderline-blackglass',
           kilnward=macro/'blackglass-ashen-crown',output=out/'blackglass')
    invoke('continental/thunderhead_array_l10.py',out=out/'thunderhead')
    invoke('moltres/ashen_crown_interior.py',kilnward=macro/'blackglass-ashen-crown',output=out/'ashencrown')
    input_paths=job_dirs([out/name for name in ('moraine','reedglass','cinderline','whiteout','iceglass',
                                                'fulgar','blackglass','thunderhead','ashencrown')])
    title={
        'moraine':('Moraine Intake','Moraine-Intake-Geometry-Proof.json',3),
        'reedglass':('Reedglass Sluice','Reedglass-Sluice-L3-Proof.json',3),
        'cinderline':('Cinderline Quarry','Cinderline-Quarry-L3-Proof.json',3),
        'whiteout':('Whiteout Roost','Whiteout-Roost-L10-Proof.json',10),
        'iceglass':('Iceglass Relay','Iceglass-Relay-Geometry-Proof.json',6),
        'fulgar':('Fulgar Runworks','Fulgar-Runworks-L6-Proof.json',6),
        'blackglass':('Blackglass Hoist','Blackglass-Hoist-L6-Proof.json',6),
        'thunderhead':('Thunderhead Array','Thunderhead-Array-L10-Proof.json',10),
        'ashencrown':('Ashen Crown','Ashen-Crown-L10-Proof.json',10),
    }
    room_extractors={
        'moraine':lambda j:[v['feet'] for v in j['chambers'].values()],
        'reedglass':lambda j:[v['stand'] for v in j['rooms'].values()],
        'cinderline':lambda j:[v['feet'] for v in j['chambers']],
        'whiteout':lambda j:list(j['rooms'].values()),
        'iceglass':lambda j:[v['feet'] for v in j['chambers'].values()],
        'fulgar':lambda j:[v['anchor'] for v in j['rooms'].values()],
        'blackglass':lambda j:[v['feet'] for v in j['chambers']],
        'thunderhead':lambda j:[v['anchor'] for v in j['rooms'].values()],
        'ashencrown':lambda j:[v['feet'] for v in j['chambers']],
    }
    gameplay_manifest(out)
    rooms=[]
    for key,(name,src,level) in title.items():
        path=out/key/src; data=path.read_bytes()
        marks=room_extractors[key](json.loads(data))
        if len(marks)!=3 or len({tuple(p) for p in marks})!=3:
            raise ValueError(f'Expected real independent room markers for {name}')
        rooms.append({'site':name,'level':level,'rooms':marks,
                      'geometry_proof':str(path.relative_to(out)),'sha256':sha256(data).hexdigest()})
    output_paths={}
    colowners={}
    for src in input_paths:
        data=src.read_bytes()
        j,chunks=parse_job(strict(data),hash_,masks)
        if j in output_paths:
            raise ValueError(f'Duplicate dungeon job ID: {j}')
        for chunk in chunks:
            for x,z in {(x,z) for x,y,z in chunk.cells}:
                p=chunk.cx*16+x,chunk.cz*16+z
                if p in colowners:
                    raise ValueError(f'{j} overlaps {colowners[p]} in {p}')
                colowners[p]=j
        flattened=out/f'{j}-Interior-Sparse-Job.json'
        flattened.write_bytes(data)
        target=out/f'{j}-Installer'
        run(mask,flattened,target,.90)
        output_paths[j]={'sha256':sha256(data).hexdigest(),'source':flattened.name}
    # Region preview combines every authored X/Z claim globally against
    # earlier terrain with the same source masks; it rejects any overlap.
    manifest={'schema':'origins.world-zero.dungeon-terrain.v1','mask_sha256':hash_,
              'rooms':rooms,'jobs':output_paths,'client_tested':False,'installed':False}
    (out/'Canonical-Dungeon-Geometry.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('continent','macro','landmarks','out'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(build(a.continent,a.macro,a.landmarks,a.out),indent=2))
