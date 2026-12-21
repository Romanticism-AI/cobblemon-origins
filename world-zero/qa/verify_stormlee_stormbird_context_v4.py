"""Independent commercial-aware V4 native weather context and all 42 signed routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife')]
from stormlee_stormbird_context_v4 import PARENT,REGION,MASK,design,load,records,need,mat,FOCI,OBS
from stormlee_weather_feather import exact_walk
from galespine_lee_spall import first_hit
from sparse_world import parse_masks
from verify_stormlee_stormbird_monument import CommercialRouteGraph,COOK,QUAL,block,PROOF
from compare_landscape_routes import CENTRAL
CANDIDATE='57983821226b464980baa80af97886327d7f9cf308b37cc00ebd014dc989351e'
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,mask):
    need(tuple(map(digest,(base,review,proof,mask)))==(PARENT,CANDIDATE,PROOF,MASK),'wrong exact input archives')
    m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos']
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'region inventory changed')
        inherited=dict(new['composition']);e=inherited.pop('stormleeStormbirdContextV4')
        need(inherited==old['composition'],'earlier composition overwritten')
        for r in old['regions']:
            if r!=REGION:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()==after.keys() and x[4096:8192]==y[4096:8192],'native packet inventory/timestamp changed')
        edits={i for i,v in after.items() if before.get(i)!=v}
        need(sorted(edits)==e['changedPackets'],'wrong actual edit packets')
        old_world,new_world=load(before),load(after);expected,changed,local=design(old_world,m)
        need(expected==new_world and all(e[k]==v for k,v in json.loads(json.dumps(local)).items()),'native geometry/receipt differs')
        need(old_world.keys()<=new_world.keys(),'old occupied geometry removed')
        added=len(new_world.keys()-old_world.keys());replaced=sum(old_world[p]!=new_world[p] for p in old_world)
        need((added,replaced)==(e['newNativeBlocks'],e['materialReplacements']),'native edit census mismatch')
        need(all(new_world[p]==v for p,v in old_world.items() if p[2]<325 or p[2]>353),'prior Stormbird geometry or old service region changed')
        g0,g1=exact_walk(old_world),exact_walk(new_world)
        need(g0==g1 and len(g0)==e['oldStances'],'native local old collision route changed')
        need(all(block(a,p)==block(b,p)==mat(v) for p,v in (COOK|QUAL).items()),'physical Cook/commercial guard changed')
        for f in OBS:
            eye=(f[0]+.5,f[1]+1.62,f[2]+.5)
            need(all(first_hit(old_world,eye,tuple(v+.5 for v in t))==first_hit(new_world,eye,tuple(v+.5 for v in t))==t for t in FOCI),'exact V3 bird witness occluded')
    rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong signed waypoint inventory')
    g=CommercialRouteGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    return {'candidate':CANDIDATE,'parent':PARENT,'priorCompositionRetained':True,'unchangedRegions':len(old['regions'])-1,'addedNativeBlocks':added,'materialReplacements':replaced,'preservedSignedDistances':42,'preservedPhysicalCookCells':14,'preservedCommercialCells':7,'oldLocalStances':len(g0),'preservedStormbirdRays':15,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof','mask'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
