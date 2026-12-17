"""Reproduce the irregular reserves and stage only explicitly authored corridor geometry."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from continent.audit_layout import audit_sparse
from sparse_world import run as stage_job

ROOT=Path(__file__).resolve().parent


def build(out, *, lab=None, java=None, server_jar=None):
    if java and not lab:
        raise ValueError('Native validation needs an existing, known compatible Articuno laboratory build')
    out=out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    subprocess.run([sys.executable,str(ROOT/'continental/continental.py'),'--out',str(out)],check=True)
    mask=out/'Continental-Masks.json.gz'
    plan=out/'Continental-Routes.json'
    import gzip
    with gzip.open(mask,'rt',encoding='utf-8') as f:
        report=audit_sparse(json.loads(plan.read_text(encoding='utf-8')),json.load(f))
    if report['design_warnings']:
        raise ValueError(f'Continental quality gate failed: {report["design_warnings"]}')
    for generator in ('moraine_seam.py','freight_and_outwash.py'):
        subprocess.run([sys.executable,str(ROOT/'continental'/generator),'--mask',str(mask),'--out',str(out)],check=True)
    placements={}
    deck_addons=[]
    from sparse_world import bounded_read, strict
    packed=set()
    # Also consult this run's exact composer report when present. The sparse
    # engine has its own static upper-bound exclusions even without a lab.
    guards=[]
    if lab:
        current=json.loads((lab/'district-composition.json').read_text())
        guards=[district['world_bounds'] for district in current['districts'] if district.get('world_bounds')]
    for name, job in (
        ('moraine-shelf-seam','Moraine-Seam-Sparse-Job.json'),
        ('lockbank-freight','Lockbank-Freight-Sparse-Job.json'),
        ('redwash-quarry','Redwash-Quarry-Sparse-Job.json'),
    ):
        z=strict(bounded_read(out/job))
        coords={(entry['cx'],entry['cz']) for entry in z['chunks']}
        if any(a*16<=xx and a*16+15>=x and z*16<=zz and z*16+15>=y
               for a,z in coords for x,y,xx,zz in guards):
            raise ValueError('The sparse plan enters a declared authored lab footprint')
        if coords & packed:
            raise ValueError('Sparse seam jobs must be chunk-disjoint before sharing a lab')
        packed.update(coords)
        dst=out/name
        meta=stage_job(mask,out/job,dst,0.90)
        pack=dst/'ORIGINS-Sparse-Terrain-Job.zip'
        placements[name]={'authored_chunks':meta['authored_chunk_count'],
                          'authored_blocks':meta['authored_block_count'],
                          'max_temporarily_loaded':meta['max_temporary_chunks_per_window'],
                          'explicit_install_function':meta['explicit_install_function'],
                          'schema_pass_only':True,'installed':False,
                          'zip_sha256':sha256(pack.read_bytes()).hexdigest()}
        deck_addons.append(pack)
    if java:
        raw=json.loads((lab/'world-lab-manifest.json').read_text(encoding='utf-8'))
        core=lab/'ORIGINS-World-Zero-1.21.1.zip'
        verifier=[sys.executable,str(ROOT/'qa/verify_with_minecraft.py'),str(core),'--java',java]
        if server_jar:verifier+=['--server-jar',str(server_jar)]
        for name,digest in raw['pack_files'].items():
            p=lab/name
            if sha256(p.read_bytes()).hexdigest()!=digest:
                raise ValueError(f'Base laboratory digest does not match: {name}')
            if p!=core:verifier+=['--addon-pack',str(p)]
        for p in deck_addons:verifier+=['--addon-pack',str(p)]
        subprocess.run(verifier,check=True)
    report.update({'authored_placements':placements,'native_command_parse_run':bool(java),
                   'fabric_booted':False,'installed':False})
    (out/'Continental-Audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--output-dir',required=True,type=Path)
    p.add_argument('--lab',type=Path,help='known, generated offline World Zero laboratory folder')
    p.add_argument('--java',help='JDK 21 executable for original Minecraft parser; never boots the game')
    p.add_argument('--server-jar',type=Path)
    a=p.parse_args()
    result=build(a.output_dir,lab=a.lab,java=a.java,server_jar=a.server_jar)
    print(json.dumps({'status':result['status'],'placements':result['authored_placements'],
                      'warnings':result['design_warnings']},indent=2))
