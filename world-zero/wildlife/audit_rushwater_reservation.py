"""Check that the disposable Rushwater pilot doesn't consume gathering cells or its observation stand."""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys

from rushwater_private_pilot import BED, STAND, verify

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from canonical_stormfern import bind


def zone(p,width,offsets):
    x,y,z=p
    return {(i,y+d,j) for i in range(x-width,x+width+1)
            for j in range(z-width,z+width+1) for d in offsets}


def check(pins,nodes):
    exact = {tuple(p[:3]) for p in pins}
    if exact != {STAND}|zone(BED,1,(0,)) or len(pins)!=10:
        raise ValueError('changed approach station or nine-cell bed')
    pilot = zone(BED,1,(-1,0,1,2))|zone(STAND,0,(-1,0,1,2))
    seen=set()
    distance={}
    for row in nodes:
        host,feet=tuple(row['host']),tuple(row['feet'])
        # Planting includes its two substrate cells; working includes the
        # floor, body, and head. Observe them even when the host is unplanted.
        reservation=zone(host,0,(-2,-1,0,1))|zone(feet,0,(-1,0,1))
        if reservation&pilot or reservation&seen:
            raise ValueError('hunt and profession reservation overlap')
        seen.update(reservation)
        radius2=min(sum((a-b)**2 for a,b in zip(BED,p,strict=True)) for p in (host,feet))
        if radius2<=16:
            raise ValueError('harvest face intersects the pilot player-clearance zone')
        distance[row['id']]=radius2
    if set(distance)!={'shelf','clay','bank'}:
        raise ValueError('requires all three physical Stormfern reservations')
    return dict(squared_distances_from_spawn_to_nearest_work_cell=distance, spawn_footprint_voxels=36,
                observation_footprint_voxels=4, profession_protected_voxels=len(seen),
                runtime_leash=False, automatic_entity_mutation=False)


def audit(evidence,geometry,verification):
    proof=verify(evidence/'catalog.json',evidence/'continent/Continental-Routes.json',
                 evidence/'hunts',geometry,verification)
    nodes,_=bind(evidence)
    return dict(check(proof['pins'],nodes),geometry_sha256=proof['native_archive_sha256'],
                sparse_job_sha256=proof['habitat_sha256'],terrain_only=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('evidence','geometry','verification'):
        p.add_argument('--'+k,required=True,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),indent=2,sort_keys=True))
