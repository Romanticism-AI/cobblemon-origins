"""Independent actual starter acreage geometry, twelve sites and 42 global routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
from math import dist
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife','articuno')]
from three_realm_starter_hunt_acreage import PARENT,MASK,CAT,SITES,design,read,decode,records,need,collision,topmap,D8
from dove_gully_native_join import stance_graph,walk
from galespine_lee_spall import first_hit
from sparse_world import parse_masks
from verify_stormlee_stormbird_monument import CommercialRouteGraph,COOK,QUAL,block,PROOF
from compare_landscape_routes import CENTRAL
CANDIDATE='056d809995c00fcaee8ac32b305ee009255639e3af69a48b84d49e502faa57af'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,mask,catalog):
    need(tuple(map(digest,(base,review,proof,mask,catalog)))==(PARENT,CANDIDATE,PROOF,MASK,CAT),'wrong exact inputs')
    masks=parse_masks(json.loads(decompress(mask.read_bytes())));registry={r['id']:r for r in json.loads(catalog.read_text())['registry']}
    local={}
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        inherited=dict(new['composition']);e=inherited.pop('threeRealmStarterHuntAcreage')
        need(inherited==old['composition'] and old['regions'].keys()==new['regions'].keys(),'previous composition/region inventory changed')
        changed_regions={s['region'] for s in SITES.values()}
        for r in old['regions']:
            if r not in changed_regions:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated native region changed')
        for realm,s in SITES.items():
            n=s['region'];x,y=a.read(n),b.read(n);p,q=records(x),records(y);r=e[realm]
            need(p.keys()<=q.keys() and x[4096:8192]==y[4096:8192],'packet inventory/timestamp changed')
            edits={i for i,v in q.items() if p.get(i)!=v};need(sorted(edits)==r['changedPackets'],'changed packet census differs')
            prior_voxels=0;added_blocks=0
            for i in edits:
                u=decode(n,i,p[i]) if i in p else {};v=decode(n,i,q[i])
                need(u.keys()<=v.keys() and all(v[k]==m for k,m in u.items()),'old native voxel replaced '+realm)
                prior_voxels+=len(u);added_blocks+=len(v)-len(u)
            o,w=read(n,x,s['bounds']),read(n,y,s['bounds']);expected,re=design(realm,s,o,masks[realm],registry)
            need(w==o|expected and all(r[k]==v for k,v in json.loads(json.dumps(re)).items()),'native exact geometry/receipt mismatch')
            cols={p[::2] for p in w.keys()-o.keys()};need(added_blocks==r['newNativeBlocks'] and len(cols)==r['newNativeColumns'],'native additions mismatch')
            oc,wc=collision(o),collision(w);g0,g1=stance_graph(oc),stance_graph(wc)
            tx,ty,tz=s['tie']
            for f in (s['old'],(tx,ty,tz-1),s['tie'],(tx,ty,tz+1)):
                _,d0=walk(oc,g0,f);_,d1=walk(wc,g1,f)
                need(all(d1.get(p)==v for p,v in d0.items()) and all(p[::2] in cols for p in d1.keys()-d0.keys()),'actual old local route changed')
            _,d=walk(wc,g1,s['tie'])
            checked=0;hazards=[]
            for X,Y,Z in d:
                if (X,Z) not in cols:continue
                for dx,dz in D8:
                    x0,z0=X+dx,Z+dz;checked+=1
                    if any((x0,Y+i,z0) in wc for i in (0,1)):continue
                    if not any((x0,h-1,z0) in wc for h in range(Y-3,Y+1)):hazards.append(((X,Y,Z),(x0,z0)))
            need(checked==r['actualFreeEdgeChecks'] and not hazards,'actual new reachable free edge unsafe')
            for f in r['beds']:
                bed,obs=map(tuple,(f['bed'],f['observer']));X,Y,Z=bed
                need(bed in d and obs in d and d[bed]==f['tieToBed'] and d[obs]==f['tieToObserver'],'actual bed route drift')
                need(all(w.get((x0,Y-1,z0))==f['bedSupport'] and all((x0,Y+i,z0) not in w for i in range(3)) for x0 in range(X-1,X+2) for z0 in range(Z-1,Z+2)),'native bed dry support/clearance drift')
                eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);tar=(X+.5,Y+.4,Z+.5)
                need(first_hit(w,eye,tar) is None,'native bed first-hit ray blocked')
                paths=[tuple(map(tuple,f[k])) for k in ('retreatA','retreatB')]
                need(paths[0][0]==paths[1][0]==obs and set(paths[0][1:]).isdisjoint(paths[1][1:]),'retreat route overlap')
                for path in paths:
                    need(all(p0 in d for p0 in path) and all(abs(a0[0]-b0[0])+abs(a0[2]-b0[2])==1 and abs(a0[1]-b0[1])<=1 for a0,b0 in zip(path,path[1:])),'retreat physical step mismatch')
            local[realm]={'exactPriorVoxelsInChangedPackets':prior_voxels,'nativeAddedBlocks':added_blocks,'newNativeColumns':len(cols),'actualEdgeProbes':checked,'beds':4}
        need(all(block(a,p)==block(b,p)=='minecraft:'+v for p,v in (COOK|QUAL).items()),'physical Cook/commercial cells changed')
    rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong signed waypoint inventory')
    g=CommercialRouteGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');rr=e[realm]
        feet={tuple(w['feet']) for w in r};targets=feet|{tuple(rr['oldTie'])}|{tuple(b['bed']) for b in rr['beds']}|{tuple(b['observer']) for b in rr['beds']}
        d=g.distances(home,targets)
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
        local[realm]['homeToTie']=d[tuple(rr['oldTie'])]
        local[realm]['homeToBeds']={b['family']:d[tuple(b['bed'])] for b in rr['beds']}
        local[realm]['homeToObservers']={b['family']:d[tuple(b['observer'])] for b in rr['beds']}
    return {'candidate':CANDIDATE,'parent':PARENT,'priorCompositionRetained':True,'unchangedRegions':len(old['regions'])-3,'preservedSignedDistances':42,'preservedPhysicalCookCells':14,'preservedCommercialCells':7,'newBeds':12,'realms':local,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof','mask','catalog'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
