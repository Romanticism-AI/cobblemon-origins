"""Verify the entire signed campaign dry graph after independently authored fronts."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from compare_landscape_routes import report_for
from compare_scoria_landscape_routes import SCORIA_MATERIAL_REVIEW
import json

FRONTS='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
FRONTS_V2='3adaea7b76780ecc19cbcc52630c5afd657b730ed9492a21dda9ed5bc8d439a2'
PRIOR='385b41292adcb2b67ef59820ed43ebdab722e02416ce11af2d8989ace12376e9'

def build(terrain,prior,thunderhead_v2=False):
    pin=FRONTS_V2 if thunderhead_v2 else FRONTS
    b=prior.read_bytes()
    if sha256(b).hexdigest()!=PRIOR:raise ValueError('exact earlier Scoria V2 campaign proof required')
    old=json.loads(b);previous=old['candidateWaypoints']
    rows,levels=report_for(terrain,pin,{'waypoints':previous})
    changed=[{'name':x['name'],'realm':x['realm'],'old':p['steps_from_sanctuary'],'new':x['steps_from_sanctuary']}
             for p,x in zip(previous,rows,strict=True) if p!=x]
    if changed!=[{'name':'Thunderhead Array','realm':'zapdos','old':6267,'new':6247},
                 {'name':'Galespine Pasture','realm':'zapdos','old':5463,'new':5443}]:
        raise ValueError('three independent changes unexpectedly alter campaign route lengths '+str(changed))
    return {'schema':'origins/late-three-realm-route-review/1','parent':SCORIA_MATERIAL_REVIEW,'candidate':pin,'waypointsCompared':len(rows),
            'oldProgression':old['candidateProgression'],'candidateProgression':levels,'differences':changed,
            'candidateWaypoints':rows,'allSignedWaypointsReachable':True,'visualApproval':False,'runtimeVerified':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('terrain','prior','out'):p.add_argument(n,type=Path)
    p.add_argument("--thunderhead-v2",action="store_true")
    a=p.parse_args()
    with a.out.open('x') as f:json.dump(build(a.terrain,a.prior,a.thunderhead_v2),f,indent=2);f.write('\n')
