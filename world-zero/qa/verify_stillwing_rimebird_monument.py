"""Independent native Rimebird variants and all 42 commercial-aware global routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
from math import atan2,degrees,hypot
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife','articuno')]
from stillwing_rimebird_monument import PARENT,REGION,MASK,LIMITS,design,read,records,need,mat
from stillwing_rimebird_monument_v2 import design as design2
from stillwing_thaw_ledger import graph
from galespine_lee_spall import first_hit
from sparse_world import parse_masks
from verify_stormlee_stormbird_monument import CommercialRouteGraph,COOK,QUAL,block,PROOF
from compare_landscape_routes import CENTRAL
PINS={
 'f738f041b9a1717a8de7c65cdd143f87cd15452275ad137bc61bd9fbfae7be26':('stillwingRimebirdMonument',design),
 '4f14249ad37f16290b6871271f674c1b8540bbedb966e59f3a50ce34d43c18b8':('stillwingRimebirdMonumentV2',design2),
}
# Actual decoded visible surfaces, not speculative source targets.
F1={
 (-1176,116,-502):((-1149,144,-503),(-1150,138,-476),(-1157,135,-492),(-1155,136,-490)),
 (-1177,116,-499):((-1149,145,-503),(-1150,138,-476),(-1157,135,-492),(-1155,136,-490)),
 (-1189,116,-508):((-1149,145,-503),(-1150,138,-476),(-1157,135,-492),(-1155,136,-490),(-1150,142,-489)),
 (-1135,111,-482):((-1148,138,-508),(-1148,136,-472),(-1131,131,-479)),
}
F2={
 (-1176,116,-501):((-1148,145,-496),(-1149,138,-469),(-1149,142,-482),(-1156,135,-485),(-1154,136,-483)),
 (-1199,116,-509):((-1148,145,-496),(-1149,138,-469),(-1149,142,-482),(-1156,135,-485),(-1154,136,-483)),
 (-1176,116,-502):((-1148,145,-496),(-1149,138,-469),(-1149,142,-482),(-1156,135,-485)),
 (-1177,116,-499):((-1148,145,-496),(-1149,138,-469),(-1149,142,-482),(-1156,135,-485),(-1154,136,-483)),
 (-1189,116,-508):((-1148,145,-496),(-1149,138,-469),(-1149,142,-482),(-1156,135,-485)),
 (-1135,111,-482):((-1147,138,-494),(-1146,136,-465),(-1148,142,-482),(-1130,131,-472)),
}
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,mask):
    CANDIDATE=digest(review);need(CANDIDATE in PINS,'wrong exact candidate')
    composition,author=PINS[CANDIDATE]
    need(tuple(map(digest,(base,proof,mask)))==(PARENT,PROOF,MASK),'wrong exact input archives')
    m=parse_masks(json.loads(decompress(mask.read_bytes())))['articuno'];foci=F2 if composition.endswith('V2') else F1
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'region inventory changed')
        inherited=dict(new['composition']);e=inherited.pop(composition)
        need(inherited==old['composition'],'earlier composition overwritten')
        for r in old['regions']:
            if r!=REGION:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()<=after.keys() and x[4096:8192]==y[4096:8192],'native packet inventory/timestamp changed')
        edits={i for i,v in after.items() if before.get(i)!=v}
        need(sorted(edits)==e['changedPackets'],'wrong actual edit packets')
        old_world,new_world=read(before,LIMITS),read(after,LIMITS);expected,changed,local=author(old_world,m)
        need(expected==new_world and all(e[k]==v for k,v in json.loads(json.dumps(local)).items()),'native geometry/receipt differs')
        need(old_world.keys()<=new_world.keys(),'old occupied geometry removed')
        replacements={p for p,v in old_world.items() if new_world[p]!=v}
        if composition.endswith('V2'):
            need(len(replacements)==e['materialReplacements']==30 and all(-1164<=x<=-1161 and -510<=z<=-493 and 118<=y<=128 for x,y,z in replacements),'old material edits beyond deliberate portal facade')
        else:need(not replacements,'old material changed')
        added=len(new_world.keys()-old_world.keys());need(added==e['newNativeBlocks'],'native edit census mismatch')
        g0,g1=graph(old_world),graph(new_world)
        need(g0==g1 and len(g0)==e['oldStances'],'native local old collision route changed')
        need(all(block(a,p)==block(b,p)==mat(v) for p,v in (COOK|QUAL).items()),'physical Cook/commercial guard changed')
        eyes=[]
        center=(-1148.5,133,-479.5) if composition.endswith('V2') else (-1149.5,133,-486.5)
        for f,targets in foci.items():
            need(f in g0,'actual old observer stance missing')
            eye=(f[0]+.5,f[1]+1.62,f[2]+.5)
            need(all(first_hit(new_world,eye,tuple(v+.5 for v in t))==t for t in targets),'actual sculpt first-hit sightline absent')
            eyes.append({'feet':f,'homeDryEdges':g0[f],'visibleFoci':len(targets),'targets':targets,'upwardAngleDegrees':round(degrees(atan2(center[1]-eye[1],hypot(center[0]-eye[0],center[2]-eye[2]))),2)})
    rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong signed waypoint inventory')
    g=CommercialRouteGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    return {'candidate':CANDIDATE,'parent':PARENT,'priorCompositionRetained':True,'unchangedRegions':len(old['regions'])-1,'addedNativeBlocks':added,'materialReplacements':len(replacements),'oldOccupiedPreserved':True,'preservedSignedDistances':42,'preservedPhysicalCookCells':14,'preservedCommercialCells':7,'oldLocalStances':len(g0),'actualRimebirdRays':eyes,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof','mask'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
