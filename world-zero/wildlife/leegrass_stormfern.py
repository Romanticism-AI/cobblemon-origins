"""Exact dry Leegrass starter work-face, paired to the existing Bank stock."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

from leegrass_private_habitat import ARCHIVE, BED, OLD, REGION, REGION_SHA, RETREAT, SOURCE
from gustbreak_private_habitats import read_region
from slagveil_private_habitat import TEN, pin
from ten_field_coverage import distances, exact_graph
from canonical_stormfern import bind, write

HOST = (778,73,419)
STANCE = (779,73,419)
BRANCH = ((779,73,419),(779,73,418),(779,73,417),(779,73,416),(779,72,415),
          (779,72,414),(779,72,413),(779,72,412),(779,72,411),(779,72,410))
STORMLEE = (672,79,290)


def verify(ten, leegrass, sealed):
    for t,h in ((ten,TEN),(leegrass,ARCHIVE),(sealed,OLD)):
        pin(t,h)
    with ZipFile(ten) as t, ZipFile(leegrass) as l, ZipFile(sealed) as s:
        region=t.read(REGION)
        previous=s.read('ORIGINS-Private-Rehearsal/'+REGION)
        if (sha256(region).hexdigest()!=REGION_SHA or region!=l.read(REGION)
                or sha256(previous).hexdigest()!=SOURCE):
            raise ValueError('Expected unchanged official Leegrass readback in exact ten-field terrain')
        proof=json.loads(l.read('Leegrass-Common-Proof.json'))
        regions=json.loads(t.read('geometry-receipt.json'))['regions']
        graph,_=exact_graph(t,regions,(651,847,265,478),set())
    blocks, old=read_region(region,1,0), read_region(previous,1,0)
    if not all(blocks.get(p)==m for p,m in old.items()):
        raise ValueError('Original occupied terrain differs')
    main={tuple(p) for t in proof['trialRoutes'] for p in t}
    if BRANCH[0]!=STANCE or BRANCH[-1] not in main:
        raise ValueError('Missing exact trail return')
    excluded={(x,z) for x,y,z in set(old)|main|set(RETREAT)}
    excluded|={(x,z) for x in range(BED[0]-2,BED[0]+3) for z in range(BED[2]-2,BED[2]+3)}
    excluded|={(x,z) for (x,y,z),m in blocks.items() if m.endswith('_ore') or m in
               {'copper_block','spruce_planks','spruce_log','polished_andesite','dark_oak_planks'}}
    x,y,z=HOST
    a,b,c=STANCE
    expect={(x,y-2,z):'moss_block',(a,b-1,c):'moss_block',
            **{(x,y+k,z):None for k in (-1,0,1,2)},**{(a,b+k,c):None for k in (0,1,2)}}
    if any(blocks.get(p)!=m for p,m in expect.items()) or y!=b or abs(x-a)+abs(z-c)!=1:
        raise ValueError('Exact potted host and dry three-block working clearance required')
    margins=[min(max(abs(i-u),abs(k-w)) for u,w in excluded) for i,_,k in (HOST,STANCE)]
    if min(margins)<4:
        raise ValueError('Work face overlaps primary road, hunt retreat, ore or structures')
    for i,(a,b,c) in enumerate(BRANCH):
        if not graph.get((a,c),0)&(1<<(b+64)) or (i<len(BRANCH)-1 and (a,c) in excluded):
            raise ValueError('No independent dry climb to this work face')
        if i:
            u,v,w=BRANCH[i-1]
            if abs(a-u)+abs(c-w)!=1 or abs(b-v)>1:
                raise ValueError('No reciprocal footing to this work face')
    distance=distances(graph,STORMLEE,{STANCE}).get(STANCE)
    if distance!=236:
        raise ValueError('The exact 236-edge Stormlee route changed')
    patch=dict(id='leegrass',pool='bank',host=HOST,feet=STANCE,soil='moss_block',floor='moss_block')
    evidence=dict(site='Lee Loom Moss Fold',regionSha256=REGION_SHA,terrainSha256=TEN,
                  host=HOST,feet=STANCE,dryEdgesFromStormlee=distance,branchToOriginalTrail=BRANCH,
                  hostAndStanceMinimumProtectedMargins=margins,
                  exactVoxels=[dict(pos=p,block=m or 'air') for p,m in sorted(expect.items())],
                  qualityCap=1, sharedCanonicalPool='Rushwater Bank', independentRespawn=False,
                  existingRushwaterSiteCount=3, newPhysicalWorkFaces=1, maximumIndependentStockSlots=3,
                  offsetsModifyOnlyInitiallyAir=True, requiresPerTrialOperatorPlantThenArm=True,
                  startsOff=True, dryGeometryOnly=True, clientOrServerTested=False)
    return patch,evidence


def main():
    p=ArgumentParser(description=__doc__)
    for name in ('ten','leegrass','sealed','canonical-root','out'):
        p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--private-variant-only',action='store_true',required=True)
    a=p.parse_args()
    if a.out.exists() or not a.out.name.endswith('-OFF.zip'):
        p.error('Expected fresh, separate OFF variant filename')
    site, proof=verify(a.ten,a.leegrass,a.sealed)
    nodes, court=bind(a.canonical_root)
    write(a.out,nodes,court,early=site,early_proof=proof)


if __name__=='__main__':
    main()
