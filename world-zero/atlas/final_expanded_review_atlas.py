"""Exact final broader native geometry atlas; current runtime remains OFF."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
import realm_access_atlas as atlas
from broad_landforms_review_atlas import HUNTS
from final_dungeon_review_atlas import POINTS

PIN='bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c'
# Exact full native raster census; geometric delta columns also count thin plants,
# which this atlas intentionally excludes from top-surface color tiles.
FINAL={'articuno':1273556,'zapdos':1178390,'moltres':1226078,'neutral':17946}
NEW=(
 {'realm':'articuno','name':'Iceglass Relay Exterior (review)','feet':[-1450,123,-1915],'category':'landmark',
  'detail':'30.752 bloques nativos añadidos · seis recorridos conservados · OFF'},
 {'realm':'moltres','name':'Emberwell Ashford Gate (review)','feet':[-896,101,640],'category':'landmark',
  'detail':'26.499 bloques nativos añadidos · acceso al santuario 33 pasos · OFF'},
)
def build(old,new,client,routes,mask,out):
    evidence=Path(__file__).resolve().parents[1]/'qa/evidence/Slatejaw-Gully-V2-Offline.json'
    g=json.loads(evidence.read_text())
    cave={'realm':'moltres','name':'Slatejaw Gully','feet':g['exteriorSightStance'],'category':'hunt_candidate',
          'detail':'Gible Lv8 · acceso a madriguera propuesto · OFF'}
    orig=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS
    try:
        atlas.AUTHORED=PIN;atlas.AUTHORED_COUNTS=FINAL
        atlas.AUTHORED_ACCESS=orig[2]+POINTS+HUNTS+(cave,)+NEW
        receipt=atlas.build(old,new,client,routes,mask,out,authored=True)
    finally:atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS=orig
    return {**receipt,'geometry':PIN,'realmCounts':FINAL,'visualApproval':False,'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','new','client','routes','mask','out'):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(build(**vars(a)),indent=2))
