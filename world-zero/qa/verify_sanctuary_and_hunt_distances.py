"""Full exact authored sanctuary routes plus physically surveyed hunt approaches."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json,sys
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE
from survey_regional_hunt_beds import WORLD
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return sha256(p.read_bytes()).hexdigest()
def run(world,signed,survey):
    assert sha(world)==WORLD and sha(signed)==REFERENCE
    data=json.loads(signed.read_bytes())['candidateWaypoints'];h=json.loads(survey.read_bytes())
    assert h['geometry']==WORLD and len(h['sitedCandidates'])==4 and not h['nativeSpawnEnabled']
    g=PooledNativeRouteGraph(world,WORLD)
    alltargets={tuple(w['feet']) for w in data};a=g.distances(CENTRAL,alltargets)
    for realm in ('articuno','zapdos','moltres'):
        rows=[w for w in data if w['realm']==realm]
        home=next(tuple(w['feet']) for w in rows if w['category']=='sanctuary')
        sites=[s for s in h['sitedCandidates'] if s['realm'].lower()==realm]
        targets={tuple(w['feet']) for w in rows}|{tuple(s['firstVisibleApproach']) for s in sites}
        b=g.distances(home,targets)
        for w in rows:
            p=tuple(w['feet']);assert (a[p],b[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),w
        for s in sites:
            s['dryStepsFromSanctuary']=b[tuple(s['firstVisibleApproach'])]
        if sites:
            anchors=[w for w in rows if w['category']=='dungeon' and w['level'] in (6,10)]
            target={tuple(s['firstVisibleApproach']) for s in sites}
            for w in anchors:
                d=g.distances(tuple(w['feet']),target)
                for s in sites:s.setdefault('dryStepsFromDungeon',{})[w['name']]=d[tuple(s['firstVisibleApproach'])]
    return {'geometry':WORLD,'signedDestinations':21,'preservedSignedDistances':42,'fullChunks':len(g.chunks),
            'uniqueMasks':len(g.masks),'survey':h,'nativeClient':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('world','signed','survey'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(run(a.world,a.signed,a.survey),indent=2,sort_keys=True))
