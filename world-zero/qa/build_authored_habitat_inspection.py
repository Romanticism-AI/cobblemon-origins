"""Optional fresh Creative inspection save of exact authored native geometry, not an MMO."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_exploration_save import build
from compare_landscape_routes import CENTRAL
from verify_anvil_with_minecraft import audit

GEOMETRY='a22a5e31abd3ba66beb77ebe8599490ccfb4de3c401cf4a65a57ecbb09891206'
ROUTES='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
EVIDENCE='91e131e7860933446c3cacf922eff09fa15c55ebcff700dc2e2990798a1a66e1'
LANDMARKS='0c5a49a4c5aa5388b5b18ab0e9cfc64546140449c834727a2b96e066ddc89a45'
SERVER='e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'

def checked(path,expected):
    if sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError('Wrong exact input: '+path.name)

def inspection(regions,routes,landmarks,server,out):
    source=ROOT/'qa/evidence/Authored-Habitat-Fronts-Offline.json'
    for p,pin in ((regions,GEOMETRY),(routes,ROUTES),(landmarks,LANDMARKS),(server,SERVER),(source,EVIDENCE)):checked(p,pin)
    ev=json.loads(source.read_bytes())
    if ev['sha256']!=GEOMETRY or ev['routeProof']['exactDistances']!=42 or ev['visualApproval'] or ev['runtimeVerified']:
        raise ValueError('Incorrect offline evidence')
    r=json.loads(routes.read_bytes())
    rows=r['candidateWaypoints']
    home={x['realm']:x['steps_from_archive'] for x in rows if x['category']=='sanctuary'}
    verified={'native_minecraft_decode':True,'sha256':GEOMETRY,'neutral_to_sanctuary_dry_steps':home,'waypoints':rows}
    with TemporaryDirectory(prefix='origins-authored-review-') as d:
        proof=Path(d)/'proof.json';proof.write_text(json.dumps(verified))
        # The full independent native decoder checked these exact 55 region
        # bytes. Recheck once during inspection assembly; no game is launched.
        audit(regions,'java',server)
        return build(regions,proof,landmarks,out,'java',server)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('regions','routes','landmarks','server','out'):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(inspection(**vars(a)),indent=2))
