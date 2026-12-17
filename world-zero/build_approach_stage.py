"""Stage eight serial terrain jobs for one Articuno macro leg without world writes."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from sparse_world import run as compile_job

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'continental'))
import moraine_approach as approach


def columns(job):
    seen=set()
    for c in job['chunks']:
        for lx,lz,_,_,_ in c['columns']:
            seen.add((c['cx']*16+lx,c['cz']*16+lz))
    return seen


def build(continent, out):
    mask=continent/'Continental-Masks.json.gz'
    raw=gzip.decompress(mask.read_bytes())
    old_job=json.loads((continent/'Moraine-Seam-Sparse-Job.json').read_text(encoding='utf-8'))
    occupied=columns(old_job)
    if old_job['mask_sha256']!=sha256(raw).hexdigest():
        raise ValueError('Existing seam proof is not from the exact territory mask')
    proof,groups=approach.validate(raw)
    out.mkdir(parents=True,exist_ok=True)
    packs={}
    for band,cells in groups.items():
        job=approach.sparse.job_for('articuno',band,cells,raw)
        current=columns(job)
        if occupied & current:
            raise ValueError('An approach band crossed a previously authored column')
        occupied.update(current)
        p=out/f'{band}.json'
        p.write_text(json.dumps(job,separators=(',',':'))+'\n',encoding='utf-8')
        q=out/band
        info=compile_job(mask,p,q,.90)
        path=q/'ORIGINS-Sparse-Terrain-Job.zip'
        packs[band]={'sha256':sha256(path.read_bytes()).hexdigest(),
                     'chunks':info['authored_chunk_count'],'blocks':info['authored_block_count'],
                     'max_active_chunks':info['max_temporary_chunks_per_window'],
                     'install_function':info['explicit_install_function']}
    proof['jobs']=packs
    proof['required_base_job']='moraine-shelf-seam'
    proof['install_serial_only']=True
    proof['installed']=False
    (out/'Stillwing-Moraine-Approach-Proof.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')
    return {k:v for k,v in proof.items() if k!='actual_route'}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--continent',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(build(a.continent,a.output_dir),indent=2))
