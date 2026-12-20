"""Exact pooled dry routes across three independent broad landform reviews."""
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
EXPECTED='b35815b39eed2a41007274a382e69c3d24564593a16a5cc728e91356d5d573cc'
GLACIAL={'westRim':(-1756,97,-614),'eastRim':(-1610,95,-606),'shoulderCenter':(-1682,99,-562),'lowIncision':(-1683,77,-603)}
EAST={'northRim':(1216,66,394),'southRim':(1227,63,438),'scour':(1229,53,414)}
HAUL={'oldRim':(-1857,107,1817),'lowerFan':(-1850,88,1857),'runoff':(-1845,84,1879),'outerValley':(-1833,91,1911),'oppositeShoulder':(-1808,104,1900)}
def run(world,signed):
    if sha256(signed.read_bytes()).hexdigest()!=REFERENCE:raise ValueError('wrong signed reference')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=PooledNativeRouteGraph(world,EXPECTED)
    central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');targets={tuple(w['feet']) for w in r}
        if realm=='moltres':targets.update(HAUL.values())
        if realm=='zapdos':targets.update(EAST.values())
        if realm=='articuno':targets.update(GLACIAL.values())
        d=g.distances(home,targets)
        for w in r:
            f=tuple(w['feet']);assert (central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),w
        if realm=='articuno':
            glacial={'home':{name:d[f] for name,f in GLACIAL.items()}}
            w=next(w for w in r if w['category']=='dungeon' and w['level']==3);a=g.distances(tuple(w['feet']),set(GLACIAL.values()));glacial[w['name']]={name:a[f] for name,f in GLACIAL.items()}
            a=g.distances(GLACIAL['westRim'],{GLACIAL['eastRim']});assert a[GLACIAL['eastRim']]==174
        if realm=='zapdos':
            east={'home':{name:d[f] for name,f in EAST.items()}}
            w=next(w for w in r if w['category']=='dungeon' and w['level']==3)
            a=g.distances(tuple(w['feet']),set(EAST.values()));east[w['name']]={name:a[f] for name,f in EAST.items()}
            assert east['home']['northRim']+east[w['name']]['northRim']==2076
        if realm=='moltres':
            distances={'home':{name:d[f] for name,f in HAUL.items()}}
            for w in r:
                if w['category']=='dungeon' and w['level'] in (3,6):
                    x=g.distances(tuple(w['feet']),set(HAUL.values()));distances[w['name']]={name:x[f] for name,f in HAUL.items()}
    return {'candidate':EXPECTED,'signedDestinations':21,'preservedSignedDistances':42,'haulDryApproaches':distances,'eastShoulderDryApproaches':east,'glacialShoulderDryApproaches':glacial,'chunks':len(g.chunks),'uniqueMasks':len(g.masks),'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('world',type=Path);p.add_argument('signed',type=Path);a=p.parse_args();print(json.dumps(run(a.world,a.signed),indent=2,sort_keys=True))
