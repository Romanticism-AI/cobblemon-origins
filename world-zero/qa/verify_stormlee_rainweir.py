"""Independent full baseline signed-route check for Stormlee Rainweir."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from stormlee_rainweir import PARENT,REGION,CANDIDATE,check,load,need
from galespine_lee_spall import records
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
PROOF="baf1f6b8a0d584341b535552f68382e378d2a4467dcb221b5fb5246e10fea40e"
def verify(base,review,proof):
    need(sha256(base.read_bytes()).hexdigest()==PARENT and sha256(review.read_bytes()).hexdigest()==CANDIDATE,'wrong baseline or candidate')
    need(sha256(proof.read_bytes()).hexdigest()==PROOF,'wrong exact native baseline proof')
    signed=json.loads(proof.read_bytes());rows=signed['waypoints']
    need(signed['sha256']==PARENT and len(rows)==21 and len({tuple(w['feet']) for w in rows})==21,'wrong baseline route proof')
    with ZipFile(base) as b,ZipFile(review) as c:
        old=json.loads(b.read('geometry-receipt.json'));new=json.loads(c.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'changed region inventory')
        for n in old['regions']:
            if n!=REGION:
                need(old['regions'][n]==new['regions'][n] and b.read(n)==c.read(n),'unrelated region changed: '+n)
        a=load(records(b.read(REGION)));d=load(records(c.read(REGION)))
        need(a.keys()<=d.keys() and all(d[k]==m for k,m in a.items()),'old Stormlee blocks changed')
        added={k:d[k] for k in d.keys()-a.keys()}
        local=check(a,added)
        receipt=new['composition']['stormleeRainweir']
        need(len(added)==receipt['newNativeVoxels'] and local['oldStances']==receipt['oldStances'],'review receipt mismatch')
    candidate=sha256(review.read_bytes()).hexdigest();g=PooledNativeRouteGraph(review,candidate)
    central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        group=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in group if w['category']=='sanctuary')
        d=g.distances(home,{tuple(w['feet']) for w in group})
        for w in group:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed signed destination: '+w['name'])
    return {'candidateSha256':candidate,'baselineSha256':PARENT,'preservedSignedDistances':42,'unchangedRegions':len(old['regions'])-1,
            'nativeDryGraph':True,'nativePlayer':False,'visualApproval':False,**local}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(verify(**vars(a)),indent=2,sort_keys=True))
