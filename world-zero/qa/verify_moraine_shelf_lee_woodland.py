"""Independent exact Moraine Shelf lee woodland native archive and full signed routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife')]
from moraine_shelf_lee_woodland import PARENT,REGION,local,need
from galespine_lee_spall import records
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
CANDIDATE='2403d0bb4c15849ab2471623727f72f699e5fcdad5780448aae5dd8fcc73ebbf'
PROOF='baf1f6b8a0d584341b535552f68382e378d2a4467dcb221b5fb5246e10fea40e'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof):
    need((digest(base),digest(review),digest(proof))==(PARENT,CANDIDATE,PROOF),'wrong exact inputs')
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'region inventory changed')
        for region in old['regions']:
            if region!=REGION:
                need(old['regions'][region]==new['regions'][region] and a.read(region)==b.read(region),'unrelated native region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()<=after.keys() and x[4096:8192]==y[4096:8192],'native packet removed or old timestamp changed')
        edits={i for i,v in after.items() if before.get(i)!=v}
        expect=new['composition']['moraineShelfLeeWoodland'];need(sorted(edits)==expect['changedPackets'],'changed packet identity differs')
        added=0;cols=set();prior_count=0
        for i in sorted(edits):
            cx,cz=-128+i%32,-64+i//32
            p=local(i,before[i])[2] if i in before else {};q=local(i,after[i])[2]
            need(p.keys()<=q.keys() and all(q[k]==v for k,v in p.items()),'old native material changed')
            newkeys=q.keys()-p.keys();added+=len(newkeys);cols.update((cx*16+x,cz*16+z) for x,_,z in newkeys);prior_count+=len(p)
        need(added==expect['addedNativeBlocks'] and len(cols)==expect['newNativeColumns'],'native geometry census changed')
    data=json.loads(proof.read_bytes());rows=data['waypoints']
    need(data['sha256']==PARENT and len(rows)==21 and len({tuple(w['feet']) for w in rows})==21,'wrong signed route inventory')
    g=PooledNativeRouteGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    return {'candidate':CANDIDATE,'baseline':PARENT,'unchangedRegions':len(old['regions'])-1,'exactOldVoxelsInChangedPackets':prior_count,
            'addedNativeBlocks':added,'newColumns':len(cols),'preservedSignedDistances':42,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
