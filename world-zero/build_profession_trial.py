"""Generate separate inactive profession & fishing proofs for the exact composed terrain."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from fishing_probe import bind, read_catalog
from build_articuno_playtest import ROOT
from qa.check_pack_set import inspect


def build(lab, out, catalog):
    lab=lab.resolve();out=out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((lab/'world-lab-manifest.json').read_text())
    stage=lab/manifest['geometry_file']
    anchors=lab/'forge-checked-voxels.json'
    composition=lab/'non-canonical-layout.json'
    if not anchors.is_file():
        raise ValueError('Choose the full private Articuno route with its exact forge dry-path proof')
    composition_plan=json.loads(composition.read_text())
    if composition_plan.get('schema')!='origins.world-zero.compose.v1':
        raise ValueError('Incorrect composition provenance')
    new_siting=json.loads((ROOT/'articuno/meltwater-fishing-probe.json').read_text())
    ground=stage.read_bytes();approved=catalog.read_bytes()
    # Keep the reviewed positions fixed. Re-run all authored surface,
    # dry-reachability, species approval and exact coordinate checks at the
    # new composed geometry's hashes; do not trust copied proof from the lab.
    read_catalog(approved)
    new_siting.update(geometry_sha256=sha256(ground).hexdigest(),catalog_sha256=sha256(approved).hexdigest(),
                      compose_report=composition_plan)
    bind(new_siting,ground,approved)
    exact_siting=out/'Meltwater-siting.json'
    exact_siting.write_text(json.dumps(new_siting,indent=2)+'\n')
    fishing=out/'ORIGINS-Fishing-Candidate-OFF.zip'
    trade=out/'ORIGINS-Profession-Chains-Candidate-OFF.zip'
    subprocess.run([sys.executable,str(ROOT/'fishing_probe.py'),str(fishing),
                    '--site',str(exact_siting),'--terrain',str(stage),'--catalog',str(catalog)],check=True)
    subprocess.run([sys.executable,str(ROOT/'profession_chains.py'),str(trade),
                    '--composition',str(composition),'--sites',str(ROOT/'realm-harvest-preview-sites.json'),
                    '--articuno',str(stage),'--articuno-proof',str(anchors)],check=True)
    packs=[]
    for p,expected in manifest['pack_files'].items():
        path=lab/p
        if sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Lab changed since build: {p}')
        packs.append(path)
    inspect([*packs,fishing,trade])
    return {'status':'dormant','source_world_digest':sha256(ground).hexdigest(),
            'packs':{p.name:sha256(p.read_bytes()).hexdigest() for p in (fishing,trade)},
            'visual_watermarker_only':True,'cook_enabled':False,'skinning_receipt_producer':False,'client_gameplay_verified':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--lab',required=True,type=Path)
    p.add_argument('--output-dir',required=True,type=Path)
    p.add_argument('--catalog',required=True,type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.lab,a.output_dir,a.catalog),indent=2))
