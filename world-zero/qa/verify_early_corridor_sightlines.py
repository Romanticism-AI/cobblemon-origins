"""Independent actual new early dry approach visibility from pinned original standing feet."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno')]
from early_corridor_landform_infill import BASE,SITES,h,need
from mid_corridor_graded_entrances import local
from verify_early_corridor_landforms import FULL
from verify_graded_corridor_sightlines import solids,intersect,reachable

def verify(base,candidate):
    need((h(base.read_bytes()),h(candidate.read_bytes()))==(BASE,FULL),'wrong exact V5/early V2 input');report={}
    with ZipFile(base) as a,ZipFile(candidate) as b:
        for r,cfg in SITES.items():
            x,fy,z=cfg['eye'];dx,dz=cfg['direction'];box=(x-48,x+48,z-48,z+48);oldCols=local(a,box);native=solids(local(b,box));eye=x+.5,fy+1.62,z+.5;d=reachable(native,cfg['eye']);trials=[]
            for advance in range(6,36):
                for lateral in range(-5,6):
                    X=x+dx*advance+dz*lateral;Z=z+dz*advance-dx*lateral
                    if (X,Z) in oldCols:continue
                    for Y in range(fy-14,fy+35):
                        if (X,Y,Z) not in d:continue
                        block=intersect(native,eye,(X+.5,Y+1.62,Z+.5));trials.append({'forwardBlocks':advance,'lateralBlocks':lateral,'targetFeet':[X,Y,Z],'actualDrySteps':d[X,Y,Z],'firstHit':block})
            clear=[v for v in trials if v['firstHit'] is None];need(clear,'zero visible actual early entrance cells '+r)
            report[r]={'oldStandingEye':eye,'actualNewDryTargets':len(trials),'clearNewNativeRays':len(clear),'furthestClearActualTarget':max(clear,key=lambda v:(v['forwardBlocks'],-abs(v['lateralBlocks']))),'occludedTargets':len(trials)-len(clear)}
    return {'base':BASE,'archive':FULL,'realms':report,'visualApproval':False,'nativeClient':False,'scope':'Full-block slab visibility to actually reachable new native stances; old world empty void not counted as a visible destination.'}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
