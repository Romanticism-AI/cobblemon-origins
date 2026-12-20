"""Verify the entire signed campaign dry graph after independently authored fronts."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from compare_landscape_routes import report_for
from compare_scoria_landscape_routes import SCORIA_MATERIAL_REVIEW
import json

FRONTS='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
PRIOR='385b41292adcb2b67ef59820ed43ebdab722e02416ce11af2d8989ace12376e9'

def build(terrain,prior):
    b=prior.read_bytes()
    if sha256(b).hexdigest()!=PRIOR:raise ValueError('exact earlier Scoria V2 campaign proof required')
    old=json.loads(b);previous=old['candidateWaypoints']
    rows,levels=report_for(terrain,FRONTS,{'waypoints':previous})
    changed=[{'name':x['name'],'realm':x['realm'],'old':p['steps_from_sanctuary'],'new':x['steps_from_sanctuary']}
             for p,x in zip(previous,rows,strict=True) if p!=x]
    if changed!=[{'name':'Thunderhead Array','realm':'zapdos','old':6267,'new':6247},
                 {'name':'Galespine Pasture','realm':'zapdos','old':5463,'new':5443}]:
        raise ValueError('three independent changes unexpectedly alter campaign route lengths '+str(changed))
    return {'schema':'origins/late-three-realm-route-review/1','parent':SCORIA_MATERIAL_REVIEW,'candidate':FRONTS,'waypointsCompared':len(rows),
            'oldProgression':old['candidateProgression'],'candidateProgression':levels,'differences':changed,
            'candidateWaypoints':rows,'allSignedWaypointsReachable':True,'visualApproval':False,'runtimeVerified':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('terrain','prior','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    with a.out.open('x') as f:json.dump(build(a.terrain,a.prior),f,indent=2);f.write('\n')
