"""Native top-down atlas of serial habitat expansion; visuals remain unapproved."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import final_expanded_review_atlas as final
import realm_access_atlas as atlas

REVISIONS={
 'ashford-v1':'860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06',
 'ashford-v3':'f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a',
}
COUNTS={'articuno':1275848,'zapdos':1181434,'moltres':1227900,'neutral':17946}
HABITATS=(
 {'realm':'zapdos','name':'Reedlock Fen Floodgate Bank','feet':[1241,64,474],'category':'hunt_candidate',
   'detail':'Weedle Lv3 · pantano, canal de drenaje, puente y dos retiradas · candidato OFF'},
 {'realm':'articuno','name':'Moraine Shelf Glacial Lee','feet':[-1572,105,-547],'category':'hunt_candidate',
   'detail':'Starly Lv3 · bosque, refugio de vigilancia y claro mineral · candidato OFF'},
 {'realm':'moltres','name':'Ashford Channel Ash Cave','feet':[-1654,90,748],'category':'hunt_candidate',
   'detail':'Ekans Lv3 · cueva auténtica con dos salidas, revisión geométrica · candidato OFF'},
)
def build(old,new,client,routes,mask,out,revision):
    pin=REVISIONS[revision]
    if sha256(new.read_bytes()).hexdigest()!=pin:raise ValueError('Unreviewed habitat atlas geometry')
    evidence=Path(__file__).resolve().parents[1]/'qa/evidence/Slatejaw-Gully-V2-Offline.json'
    g=json.loads(evidence.read_text())
    cave={'realm':'moltres','name':'Slatejaw Gully','feet':g['exteriorSightStance'],'category':'hunt_candidate',
          'detail':'Gible Lv8 · acceso a madriguera propuesto · OFF'}
    saved=atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS
    try:
        atlas.AUTHORED=pin;atlas.AUTHORED_COUNTS=COUNTS
        atlas.AUTHORED_ACCESS=saved[2]+final.POINTS+final.HUNTS+(cave,)+final.NEW+HABITATS
        result=atlas.build(old,new,client,routes,mask,out,authored=True)
    finally:atlas.AUTHORED,atlas.AUTHORED_COUNTS,atlas.AUTHORED_ACCESS=saved
    return {**result,'geometry':pin,'realmCounts':COUNTS,'visualApproval':False,'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','new','client','routes','mask','out'):p.add_argument(k,type=Path)
    p.add_argument('--revision',choices=REVISIONS,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
