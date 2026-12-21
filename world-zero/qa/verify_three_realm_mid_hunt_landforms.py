"""Independent actual mid-level native landforms, twelve profiles and all42 global routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife','articuno')]
from three_realm_mid_hunt_landforms import PARENT,MASK,CAT,SITES,design,read_world,frame,to_world_review,world_to_local,local_to_world,decode,records,need,collision,D8
from dove_gully_native_join import stance_graph,walk
from galespine_lee_spall import first_hit
from sparse_world import parse_masks
from verify_emberthorn_southeast_envelope import GatheringSuccessorGraph
from verify_stormlee_stormbird_monument import COOK,QUAL,block,PROOF
from compare_landscape_routes import CENTRAL
CANDIDATE='6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,mask,catalog,*,sites=SITES,parent_pin=PARENT,candidate_pin=CANDIDATE,receipt_key="threeRealmMidHuntLandforms"):
    need(tuple(map(digest,(base,review,proof,mask,catalog)))==(parent_pin,candidate_pin,PROOF,MASK,CAT),'wrong exact inputs')
    masks=parse_masks(json.loads(decompress(mask.read_bytes())));reg={r['id']:r for r in json.loads(catalog.read_text())['registry']}
    local={};packetmeta={}
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        inherited=dict(new['composition']);e=inherited.pop(receipt_key)
        need(inherited==old['composition'] and old['regions'].keys()==new['regions'].keys(),'earlier exact composition changed')
        for n in old['regions']:
            if n not in e['regions']:need(old['regions'][n]==new['regions'][n] and a.read(n)==b.read(n),'unrelated region changed')
        for n,s in e['regions'].items():
            x,y=a.read(n),b.read(n);p,q=records(x),records(y)
            need(p.keys()<=q.keys() and x[4096:8192]==y[4096:8192],'native inventory/timestamps changed')
            edits={i for i,v in q.items() if p.get(i)!=v};need(sorted(edits)==s['changedPackets'],'changed packet mismatch')
            prior=added=0
            for i in edits:
                u=decode(n,i,p[i]) if i in p else {};v=decode(n,i,q[i])
                need(u.keys()<=v.keys() and all(v[k]==m for k,m in u.items()),'old native voxel changed')
                prior+=len(u);added+=len(v)-len(u)
            need(prior==s['oldVoxelsInChangedPackets'] and added==s['added'],'native delta census mismatch')
            packetmeta[n]={'oldVoxels':prior,'added':added}
        for realm,site in sites.items():
            o,w=read_world(a,site),read_world(b,site);lo,m,cfg=frame(site,masks[realm],o)
            add,r=design(realm,cfg,lo,m,reg);expected={local_to_world(site,p):k for p,k in add.items()}
            rr=e['realms'][realm];r=to_world_review(site,r)
            need(w==o|expected and all(rr[k]==v for k,v in json.loads(json.dumps(r)).items() if k!='beds'),'native exact review differs')
            need(len(expected)==rr['newNativeBlocks'],'native additions mismatch')
            actual={world_to_local(site,p):v for p,v in w.items()};oc,wc=collision(lo),collision(actual)
            g0,g1=stance_graph(oc),stance_graph(wc)
            cols={p[::2] for p in add};x,y,z=cfg['tie']
            for f in (cfg['old'],(x,y,z-1),cfg['tie'],(x,y,z+1)):
                _,d0=walk(oc,g0,f);_,d1=walk(wc,g1,f)
                need(all(d1.get(p)==v for p,v in d0.items()) and all(p[::2] in cols for p in d1.keys()-d0.keys()),'actual old local route changed')
            _,d=walk(wc,g1,cfg['tie']);checked=0;bad=[]
            for X,Y,Z in d:
                if (X,Z) not in cols:continue
                for dx,dz in D8:
                    u,v=X+dx,Z+dz;checked+=1
                    if any((u,Y+i,v) in wc for i in (0,1)):continue
                    if not any((u,h-1,v) in wc for h in range(Y-3,Y+1)):bad.append(((X,Y,Z),(u,v)))
            need(checked==rr['actualFreeEdgeChecks'] and not bad,'actual new free-edge unsafe')
            envelopes=0
            for f in rr['beds']:
                X,Y,Z=f['bed'];obs=tuple(f['observer']);bed=(X,Y,Z)
                fb,fo=world_to_local(site,bed),world_to_local(site,obs);need(fb in d and fo in d and d[fb]==f['tieToBed'] and d[fo]==f['tieToObserver'],'bed route drift')
                need(all(w.get((x0,Y-1,z0))==f['bedSupport'] and all((x0,Y+i,z0) not in w for i in range(4)) for x0 in range(X-2,X+3) for z0 in range(Z-2,Z+3)),'actual 5x5 bed support/clearance drift')
                eye=(obs[0]+.5,obs[1]+1.62,obs[2]+.5);tar=(X+.5,Y+.4,Z+.5)
                need(first_hit(w,eye,tar) is None,'actual bed observer ray obstructed')
                paths=[tuple(map(tuple,f[k])) for k in ('retreatA','retreatB')]
                need(paths[0][0]==paths[1][0]==obs and set(paths[0][1:]).isdisjoint(paths[1][1:]),'retreat alias')
                for path in paths:
                    need(all(world_to_local(site,p0) in d for p0 in path) and all(abs(u[0]-v[0])+abs(u[2]-v[2])==1 and abs(u[1]-v[1])<=1 for u,v in zip(path,path[1:])),'retreat actual stance/edge mismatch')
                exp=[]
                for cx in range((X-8)//16,(X+8)//16+1):
                    for cz in range((Z-8)//16,(Z+8)//16+1):
                        n=f'region/r.{cx//32}.{cz//32}.mca';aaa=records(b.read(n));need(cx%32+32*(cz%32) in aaa,'missing actual +/-8 envelope');exp.append([cx,cz]);envelopes+=1
                need(exp==f['nativeEnvelopeChunks'],'envelope receipt mismatch')
            local[realm]={'newColumns':len(cols),'actualEdgeProbes':checked,'bedCount':len(rr['beds']),'nativeEnvelopeOccurrences':envelopes,'oldLocalRouteExact':True}
        need(all(block(a,p)==block(b,p)=='minecraft:'+v for p,v in (COOK|QUAL).items()),'physical Cook/commercial guard changed')
    rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong signed waypoint inventory')
    g=GatheringSuccessorGraph(review,candidate_pin);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');rr=e['realms'].get(realm)
        targets={tuple(w['feet']) for w in r}
        if rr:targets|={tuple(rr['oldTie'])}|{tuple(b['bed']) for b in rr['beds']}|{tuple(b['observer']) for b in rr['beds']}
        d=g.distances(home,targets)
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
        if rr:
            local[realm]['homeToTie']=d[tuple(rr['oldTie'])];local[realm]['homeToBeds']={b['family']:d[tuple(b['bed'])] for b in rr['beds']};local[realm]['homeToObservers']={b['family']:d[tuple(b['observer'])] for b in rr['beds']}
    return {'candidate':candidate_pin,'parent':parent_pin,'priorCompositionExact':True,'unchangedRegions':len(old['regions'])-len(packetmeta),'regions':packetmeta,'preservedSignedDistances':42,'preservedPhysicalCookCells':14,'preservedCommercialCells':7,'newBeds':sum(len(v['beds']) for v in e['realms'].values()),'realms':local,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof','mask','catalog'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
