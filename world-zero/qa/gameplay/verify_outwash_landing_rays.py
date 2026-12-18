"""Conservatively replay the exact V1 landing and both V2 aim witness disks."""
import json
import sys
from itertools import product
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'continental'))
from outwash_maintenance_survey import SOURCE,NATIVE,REGION,STATIONS,pinned,read,first_hit,sampled_runtime_ray

V1_EYE=(-863.3630283810164,88.62,757.5436541898483)
OFFSETS=((.5,.5,.5),(.5,.78,.5),(.5,.24,.5),(.5,.5,.1),(.2,.78,.1),(.2,.78,.5))
def audit(field):
    pinned(field.read_bytes(),SOURCE)
    with ZipFile(field) as z: _,blocks=read(pinned(z.read(REGION),NATIVE))
    def test(eye,target):
        return [{'aim':p,'denseFirstHit':first_hit(blocks,eye,p),'runtimeStepFirstHit':sampled_runtime_ray(blocks,eye,p)}
                for d in OFFSETS for p in [tuple(a+b for a,b in zip(target,d))]]
    witness={}
    for k,(s,_,t,_) in STATIONS.items():
        if not t:continue
        n=0
        for dx,dz in product(range(-23,24),repeat=2):
            if dx*dx+dz*dz>23*23:continue
            eye=(s[0]+.5+dx/100,s[1]+1.62,s[2]+.5+dz/100)
            if not any(r['denseFirstHit']==r['runtimeStepFirstHit']==t for r in test(eye,t)):
                raise ValueError('No exact copper/blackstone ray in sampled stance disk')
            n+=1
        witness[k]=n
    trials=test(V1_EYE,STATIONS['weir'][2])
    if trials[0]['denseFirstHit']!=(-865,90,759) or not trials[3]['denseFirstHit']==trials[3]['runtimeStepFirstHit']==(-866,90,759):
        raise ValueError('V1 landing replay drifted')
    return {'variant':NATIVE,'landingRadiusMeters':.23,'oneCmSampleDiskCounts':witness,
            'v1Eye':V1_EYE,'v1FixedLandingRays':trials,'proofScope':'sampled geometry, no commands or gameplay'}
if __name__=='__main__':print(json.dumps(audit(Path(sys.argv[1])),indent=2))
