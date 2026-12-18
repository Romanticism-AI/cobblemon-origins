"""Reversible dry migration: no runtime launch, no default pack changes."""
import argparse
from collections import Counter
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

BASE='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
OLD='aa667cb87629d17807f09ea460958f5e2d5eea213a35f1bd91bbd7dea41fb562'
NEW='264116552cdc3b458d3d8ec79adeab479295bf2794eb204c5c951fe9db1b97fd'
NATIVE='01935ac0d3af407a46c99143fd8d502783234e9b3ee121ce7c0aa42e1843d377'
SIX_NATIVE='5d722f06d87774cf36cb974f6b78e81f902506e757ce0710bb2c2f8376c76289'
NAME='ORIGINS-Canonical-Workshops-OFF.zip'
PACK='ORIGINS-Private-Rehearsal/datapacks/'+NAME
TRIAL='Trial-Verification.json'

def digest(b):return sha256(b).hexdigest()

def checked(path,d,name):
    b=path.read_bytes()
    if digest(b)!=d:raise ValueError('Not the exact '+name)
    return b

def build(source,overlay,native,six_native,out,receipt):
    doctor=Path(__file__).resolve().parents[1]/'rehearsal_doctor.py'
    if out.exists() or receipt.exists() or out.is_symlink() or receipt.is_symlink() or out.resolve()==receipt.resolve():
        raise ValueError('Choose two absent and distinct artifact paths')
    base=checked(source,BASE,'55cde six-region source')
    checked(six_native,SIX_NATIVE,'successful six-region native receipt')
    new=checked(overlay,NEW,'reviewed OFF overlay')
    checked(native,NATIVE,'isolated native receipt')
    with ZipFile(io.BytesIO(base)) as a, ZipFile(io.BytesIO(new)) as p:
        load=p.read('data/origins_professions/function/load.mcfunction').decode().splitlines()
        expected={f'scoreboard players set #{r} owrp_gate 0' for r in ('articuno','zapdos','moltres','skinning')}
        if {line for line in load if 'owrp_gate' in line and 'players ' in line}!=expected:
            raise ValueError('Unexpected workshop load gate')
        if digest(a.read(PACK))!=OLD:raise ValueError('Unexpected replaced pack')
        prior=a.read(TRIAL)
        expected_json=json.loads(prior)
        pack_prefix='ORIGINS-Private-Rehearsal/datapacks/'
        if len(expected_json['packs'])!=18 or len(set(expected_json['packs']))!=18 or {m[len(pack_prefix):] for m in a.namelist() if m.startswith(pack_prefix)}!=set(expected_json['packs']):
            raise ValueError('Expected eighteen canonical packs only')
        if expected_json['pack_sha256'][NAME]!=OLD or prior.count(OLD.encode())!=1:
            raise ValueError('Unexpected trial metadata')
        trial=prior.replace(OLD.encode(),NEW.encode())
        expected_json['pack_sha256'][NAME]=NEW
        if json.loads(trial)!=expected_json:raise ValueError('Unexpected trial delta')
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            candidate=root/'migration.zip'
            with ZipFile(candidate,'x') as w:
                w.comment=a.comment
                for j in a.infolist():
                    # w.writestr mutates ZipInfo; leave the source index intact.
                    from copy import copy
                    w.writestr(copy(j),new if j.filename==PACK else trial if j.filename==TRIAL
                               else a.read(j.filename),compresslevel=4)
            with ZipFile(candidate) as result:
                members=a.namelist()
                if result.namelist()!=members or Counter(members).most_common(1)[0][1]!=1:
                    raise ValueError('Archive member set differs')
                changes=[m for m in members if a.read(m)!=result.read(m)]
                regions=[m for m in members if '/region/' in m and m.endswith('.mca')]
                if set(changes)!={PACK,TRIAL} or len(regions)!=42 or sum(m.endswith('/level.dat') for m in members)!=1:
                    raise ValueError('Unexpected migration content')
                result.extractall(root/'world')
            world=root/'world'
            for n in ('server.properties','whitelist.json'):
                shutil.copyfile(world/(n+'.example'),world/n)
            verdict=json.loads(subprocess.check_output(['python3',str(doctor),str(world)],text=True))
            if not verdict['fresh_local_layout'] or verdict['reviewed_region_files']!=42:
                raise ValueError('Rehearsal doctor did not verify the exact expected layout')
            artifact=candidate.read_bytes()
        result={'schema':'origins/private-six-moltres-consolidation/1','source_sha256':BASE,
                'output_sha256':digest(artifact),'replaced_workshop_sha256':OLD,'workshop_sha256':NEW,
                'prior_native_rehearsal_receipt_sha256':NATIVE,'six_region_play_receipt_sha256':SIX_NATIVE,'unchanged_other_canonical_packs':17,'added_optional_overlays':0,'changed_members':changes,
                'preserved_members':len(members)-2,'region_count_byte_identical':len(regions),
                'level_dat_byte_identical':True,'workshop_load_gate_off':True,'rehearsal_doctor':verdict,
                'candidate_runtime_launched':False,'published':False}
        with out.open('xb') as w:w.write(artifact)
        with receipt.open('x',encoding='utf-8') as w:json.dump(result,w,indent=2);w.write('\n')
        return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','overlay','native','six_native','output','receipt'):p.add_argument(name,type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.source,a.overlay,a.native,a.six_native,a.output,a.receipt),indent=2))
