"""Recreate exact historical inner Cook peers, then qualify later linked review.

Requires sealed 865e input rebuilt by qa/history/rebuild_865e.sh; no game
server, EULA, network, installation, archive repin, or historical change.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import os
import subprocess
import sys

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','qa','platform','wildlife')]
from build_integrated_lockbank_review import bind_cook
from regional_cook_linked_review import build

SEALED='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
PINS={
 'workshop-scoped.zip':'916183fa0150a9f3a17c909adeb114d275d9825a5388d34b7a354dcbd6824b6e',
 'workshop-xp.zip':'a239db367481d20db7503e5f23543c795121be76e45bde2ca44ea7fd46b0f277',
 'workshop-paid.zip':'52e5c08c8d05143eb0f50f862f82952ba5ddc3cbf1133511344a2732c0df4421',
 'workshop-foundation.zip':'d8c98902344fc6d11c5e9559dbb68693d01e659fe7cdd952381f9e5aa0ada2f5',
 'shore-pith.zip':'ef3478f8c03e401f7ff89896ac2a4a5a1e424fc3f7caf921528723afe73a06ba',
 'shore-practice.zip':'46d063a3f889951b1a2a01eef34773ba441fc2ab37a7525b1baaa12d81c24b18',
 'shore-field.zip':'df6859b9d88e75360cfd8a4d0955bc2911fa4ad9778bfe2cc42c9892be72ba25',
 'shore-scoped-xp.zip':'a9364af724896cd06fd17014bc50ac474d91eda48af79ba64b941599361b6e70',
 'shore-paid.zip':'32691aaf8a1731f8586b18b3f62fb9a3b1f00b4adbe5b0ba26d49d49888eb519',
 'shore-foundation.zip':'4e0df693d65a17de2623333fb9c9745a0c73162e140597c4620f55b58931abae',
}

def digest(p):return sha256(p.read_bytes()).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def recover(root,historical_root,rehearsal,dc8,progression,final,out):
    require(digest(rehearsal)==SEALED,'exact immutable 865e rehearsal required')
    out.mkdir(exist_ok=False)
    def verify(name):
        p=out/name;require(digest(p)==PINS[name],'historical peer hash mismatch: '+name)
        print(name,PINS[name],flush=True);return p
    def run(script,name,*args):
        subprocess.run([sys.executable,'-B',str(WORLD/script),*map(str,args)],check=True,
                       env={**os.environ,'LC_ALL':'C.UTF-8','TZ':'UTC'},timeout=120)
        return verify(name)
    scope=run('canonical_workshops.py','workshop-scoped.zip',out/'workshop-scoped.zip',
        '--landmarks',root/'landmarks','--neutral',root/'neutral','--craft-inspection','--scoped-private-requests','--moltres-fitting-regrade')
    xp=run('crafting_profession_levels.py','workshop-xp.zip',scope,out/'workshop-xp.zip','--scoped-workshops')
    paid=run('economy/workshop_paid_delivery.py','workshop-paid.zip',xp,out/'workshop-paid.zip')
    foundation=run('economy/zapdos_blacksmith_foundation.py','workshop-foundation.zip','--paid-workshop',paid,
                   '--graph',WORLD/'profession_chains.json','--out',out/'workshop-foundation.zip')
    pith=run('continental/shore_pith_trial.py','shore-pith.zip',historical_root,rehearsal,out/'shore-pith.zip')
    practice=run('continental/shore_cook_practice.py','shore-practice.zip',pith,out/'shore-practice.zip')
    field=run('continental/shore_cook_field_provision.py','shore-field.zip',practice,out/'shore-field.zip')
    scoped=run('continental/shore_cook_profession_xp.py','shore-scoped-xp.zip','--shore',field,'--workshop-xp',xp,'--out',out/'shore-scoped-xp.zip')
    paid_shore=run('continental/shore_cook_paid_delivery.py','shore-paid.zip','--shore',scoped,'--paid-workshop',paid,'--out',out/'shore-paid.zip')
    (out/'shore-foundation.zip').write_bytes(bind_cook(paid_shore.read_bytes(),foundation.read_bytes()))
    shore=verify('shore-foundation.zip')
    review,manifest,original=build(root,dc8.read_bytes(),progression.read_bytes(),final.read_bytes(),foundation.read_bytes(),shore.read_bytes())
    for realm,raw in original.items():(out/f'original-{realm}.zip').write_bytes(raw)
    (out/'linked-review.zip').write_bytes(review)
    summary={'rehearsal':SEALED,'intermediates':PINS,'linkedReview':digest(out/'linked-review.zip'),**manifest}
    (out/'Recovery-Proof.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
    print(json.dumps(summary,sort_keys=True),flush=True)
    return summary

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('root','historical-root','rehearsal','dc8','progression','final','out'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();recover(a.root,a.historical_root,a.rehearsal,a.dc8,a.progression,a.final,a.out)
