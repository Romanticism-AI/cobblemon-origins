"""Independent native archive/lineage and all 42 signed dry distances."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife')]
from ashford_channel_final_ash_cave_v3 import PARENT,REGION,local,need,SKY,RIM,OUTSIDE
from galespine_lee_spall import records
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
CANDIDATE='f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a'
PROOF='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof):
    need((digest(base),digest(review),digest(proof))==(PARENT,CANDIDATE,PROOF),'wrong exact inputs')
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'region inventory changed')
        inherited=dict(new['composition']);e=inherited.pop('ashfordChannelFinalAshCaveV3')
        need(inherited==old['composition'],'earlier composition evidence overwritten')
        for r in old['regions']:
            if r!=REGION:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated native region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()<=after.keys() and x[4096:8192]==y[4096:8192],'native packet removed or timestamp changed')
        edits={i for i,v in after.items() if before.get(i)!=v}
        need(sorted(edits)==e['changedPackets'],'changed packet identity differs')
        added=0;cols=set();prior_count=0;guard_tops={}
        for i in sorted(edits):
            cx,cz=-128+i%32,32+i//32
            p=local(i,before[i])[2] if i in before else {};q=local(i,after[i])[2]
            need(p.keys()<=q.keys() and all(q[k]==v for k,v in p.items()),'old native material changed')
            for x,y,z in q:
                point=(cx*16+x,cz*16+z)
                if point in SKY|RIM|OUTSIDE:guard_tops[point]=max(y,guard_tops.get(point,-255))
            more=q.keys()-p.keys();added+=len(more);cols.update((cx*16+x,cz*16+z) for x,_,z in more);prior_count+=len(p)
        need(added==e['addedNativeBlocks'] and len(cols)==e['newNativeColumns'],'native geometry census changed')
        need(guard_tops.keys()==SKY|RIM|OUTSIDE and all(guard_tops[p]==89 for p in SKY),'native skylight changed')
        need(min(guard_tops[p] for p in RIM)-max(guard_tops[p] for p in OUTSIDE)>=3,'native guard is accessible from adjacent approach')
    data=json.loads(proof.read_bytes());rows=data['candidateWaypoints']
    need(len(rows)==21 and len({tuple(w['feet']) for w in rows})==21,'wrong signed waypoint inventory')
    g=PooledNativeRouteGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    return {'candidate':CANDIDATE,'parent':PARENT,'priorCompositionRetained':True,'unchangedRegions':len(old['regions'])-1,'exactOldVoxelsInChangedPackets':prior_count,
            'addedNativeBlocks':added,'newColumns':len(cols),'preservedSignedDistances':42,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
