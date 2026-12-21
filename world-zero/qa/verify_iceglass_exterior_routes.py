"""Recheck the combined Iceglass V4 native geometry and all signed dry routes."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_iceglass_exterior_review import BASE,EXPECTED,REGION,verify,compare_regions,need
from verify_broad_emberwell_routes import _run_pinned
from iceglass_relay_exterior_v4 import BOX, D6, verify as local_verify
from windfold_tread_review import load

def run(base,world,signed):
    verify(base,BASE);verify(world,EXPECTED)
    with ZipFile(base) as old,ZipFile(world) as new:
        old_region,new_region=old.read(REGION),new.read(REGION)
        changed,added,cols=compare_regions(old_region,new_region)
        oldmeta=json.loads(old.read('geometry-receipt.json'))
        newmeta=json.loads(new.read('geometry-receipt.json'))
        need(oldmeta['regions'].keys()==newmeta['regions'].keys(),'Unexpected combined realm inventory')
        for name in oldmeta['regions']:
            if name!=REGION:
                need(old.read(name)==new.read(name),'Unrelated region changed: '+name)
        vertices=load((old,new),BOX)[1]
        original,revised=vertices[old],vertices[new]
        additions={p:m for p,m in revised.items() if p not in original}
        need(len(additions)==added and all(revised.get(p)==v for p,v in original.items()),'Local voxel comparison differs')
        roots={p for p in additions if any((p[0]+a,p[1]+b,p[2]+c) in original for a,b,c in D6)}
        observed=local_verify(original,additions,{p:'exact exterior addition' for p in additions},roots)
        need((observed['oldLocalDistancesExact'],observed['newReachable'],observed['nativeAddedVoxels'],observed['rootVoxels'],observed['preservedOriginalOpticalRays'])==(2613,750,30752,1652,12),'Iceglass local proof counts changed')
        need(observed['signedExactDryLegs']=={'0-1':17,'0-2':17,'0-3':30,'1-2':8,'1-3':13,'2-3':21,'bank-to-old-safe':7},'Iceglass signed local dry legs changed')
    global_routes=_run_pinned(world,signed,EXPECTED)
    return {'candidate':EXPECTED,'changedPackets':changed,'addedDryVoxels':added,'newColumns':cols,
            'localDistancesPreserved':observed['oldLocalDistancesExact'],'newLocalReachable':observed['newReachable'],
            'signedExactDryLegs':observed['signedExactDryLegs'],'preservedOriginalOpticalRays':observed['preservedOriginalOpticalRays'],
            'globalRoutes':global_routes,'runtimeVerified':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','world','signed'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(run(a.base,a.world,a.signed),sort_keys=True,indent=2))
