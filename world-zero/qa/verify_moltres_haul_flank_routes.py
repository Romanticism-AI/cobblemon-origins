"""Exact pooled dry routes across the joined late-moraine and haul-flank review."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE
EXPECTED='89fe1507fb4d107a55329985e7b7c6ca72f92310b151e06970981a09607a39f5'
HAUL={'oldRim':(-1857,107,1817),'lowerFan':(-1850,88,1857),'runoff':(-1845,84,1879),'outerValley':(-1833,91,1911),'oppositeShoulder':(-1808,104,1900)}
def run(world,signed):
    if sha256(signed.read_bytes()).hexdigest()!=REFERENCE:raise ValueError('wrong signed reference')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=PooledNativeRouteGraph(world,EXPECTED)
    central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');targets={tuple(w['feet']) for w in r}
        if realm=='moltres':targets.update(HAUL.values())
        d=g.distances(home,targets)
        for w in r:
            f=tuple(w['feet']);assert (central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),w
        if realm=='moltres':
            distances={'home':{name:d[f] for name,f in HAUL.items()}}
            for w in r:
                if w['category']=='dungeon' and w['level'] in (3,6):
                    x=g.distances(tuple(w['feet']),set(HAUL.values()));distances[w['name']]={name:x[f] for name,f in HAUL.items()}
    return {'candidate':EXPECTED,'signedDestinations':21,'preservedSignedDistances':42,'haulDryApproaches':distances,'chunks':len(g.chunks),'uniqueMasks':len(g.masks),'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('world',type=Path);p.add_argument('signed',type=Path);a=p.parse_args();print(json.dumps(run(a.world,a.signed),indent=2,sort_keys=True))
