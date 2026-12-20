"""Audit actual detached terrain surface access after one optional graded connection."""
from argparse import ArgumentParser
from pathlib import Path
from collections import deque
from hashlib import sha256
from zipfile import ZipFile
import json
from compare_landscape_routes import load_bits,feet_masks,distances,OFF,CENTRAL
from realm_footprint import LATE_FRONTS,GEOMETRY_REGION
from galespine_lee_spall import records

TIE='4b3567f805895c6fb61365aea206717e3811e4e5f69842e1458f9a42f8fd1bf4'
# Exact new columns in the one optional terraced seam.
JOIN={(x,z) for z,last in ((-599,2197),(-598,2197),(-597,2197),(-596,2196),(-595,2196)) for x in range(2190,last)}

def build(tie,parent,prior):
    if sha256(parent.read_bytes()).hexdigest()!=LATE_FRONTS:raise ValueError('prior late-front geometry required')
    raw=prior.read_bytes()
    if sha256(raw).hexdigest()!='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93':raise ValueError('exact prior route proof required')
    data=json.loads(raw)
    if data['candidate']!=LATE_FRONTS:raise ValueError('prior signed route receipt mismatch')
    old=set()
    with ZipFile(parent) as z:
        for n in z.namelist():
            match=GEOMETRY_REGION.fullmatch(n)
            if match:
                rx,rz=map(int,match.groups())
                old.update((rx*32+i%32,rz*32+i//32) for i in records(z.read(n)))
    blocks=load_bits(tie,TIE);feet=feet_masks(blocks)
    surface={(x,z):b.bit_length()-OFF for (x,z),b in blocks.items() if (x//16,z//16) not in old and (x,z) not in JOIN}
    if len(surface)!=807366:raise ValueError('substrate surface census differs')
    start=(2189,-595);q=deque([start]);seen={start}
    while q:
        x,z=p=q.popleft();h=surface[p]
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            nxt=x+dx,z+dz
            if nxt not in seen and nxt in surface and abs(surface[nxt]-h)<=1:
                seen.add(nxt);q.append(nxt)
    if surface[start]!=130:raise ValueError('tie endpoint height drift')
    waypoints=data['candidateWaypoints'];all_targets={tuple(w['feet']) for w in waypoints}
    homes={w['realm']:tuple(w['feet']) for w in waypoints if w['category']=='sanctuary'}
    central,_=distances(blocks,feet,CENTRAL,all_targets)
    realm_results={}
    for r,home in homes.items():
        realm_results[r],_=distances(blocks,feet,home,{tuple(w['feet']) for w in waypoints if w['realm']==r})
    changes=[]
    for w in waypoints:
        p=tuple(w['feet']);a=w['steps_from_sanctuary'];b=realm_results[w['realm']][p]
        if a!=b or w['steps_from_archive']!=central[p]:changes.append({'name':w['name'],'old':a,'new':b,'oldArchive':w['steps_from_archive'],'newArchive':central[p]})
    g=next(tuple(w['feet']) for w in waypoints if w['name']=='Galespine Pasture')
    access,_=distances(blocks,feet,g,{(2189,130,-595)})
    return {'schema':'origins/substrate-scree-connection-review/1','candidate':TIE,'newScreeColumns':len(JOIN),
            'substrateColumns':len(surface),'reachableNativeTopSurfaceColumnsFromTie':len(seen),
            'isolatedOrSteepSurfaceColumns':len(surface)-len(seen),'GalespineToNewFootDryEdges':access[(2189,130,-595)],
            'signedCampaignWaypoints':len(waypoints),'differences':changes,'runtimeVerified':False,'visualApproval':False,
            'topSurfaceGraphOnly':True}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('tie','parent','prior','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    with a.out.open('x') as f:json.dump(build(a.tie,a.parent,a.prior),f,indent=2);f.write('\n')
