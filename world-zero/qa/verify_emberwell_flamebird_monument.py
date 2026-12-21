"""Independent native Flamebird and all 42 commercial-aware global routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
from math import atan2,degrees,hypot
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife')]
from emberwell_flamebird_monument import PARENT,REGION,MASK,design,load,records,need,mat
from emberwell_flamebird_monument_v2 import design as design2
from emberwell_cistern_throat import exact_walk
from galespine_lee_spall import first_hit
from sparse_world import parse_masks
from verify_stormlee_stormbird_monument import CommercialRouteGraph,COOK,QUAL,block,PROOF
from compare_landscape_routes import CENTRAL
PINS={'28bec64ffd08d4b980a626ebe3acd330ce553df37a81093ab1bd77b75404f6e0':('emberwellFlamebirdMonument',design,((-911,128,705),(-883,130,706),(-894,131,706),(-903,125,704),(-899,125,703))),
      'b4b96dfab951287ed2c6e4c68cd1a9d0e243102967c6bafe33b51ac81813e35b':('emberwellFlamebirdMonumentV2',design2,((-911,130,705),(-883,132,706),(-894,131,706),(-903,125,704),(-899,125,703)))}
OBS=((-896,104,673),(-896,104,665),(-883,104,665),(-896,101,640))
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,mask):
    CANDIDATE=digest(review);need(CANDIDATE in PINS,'wrong exact review')
    composition,author,FOCI=PINS[CANDIDATE]
    need(tuple(map(digest,(base,proof,mask)))==(PARENT,PROOF,MASK),'wrong exact input archives')
    m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres']
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'region inventory changed')
        inherited=dict(new['composition']);e=inherited.pop(composition)
        need(inherited==old['composition'],'earlier composition overwritten')
        for r in old['regions']:
            if r!=REGION:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()==after.keys() and x[4096:8192]==y[4096:8192],'native packet inventory/timestamp changed')
        edits={i for i,v in after.items() if before.get(i)!=v}
        need(sorted(edits)==e['changedPackets'],'wrong actual edit packets')
        old_world,new_world=load(before),load(after);expected,changed,local=author(old_world,m)
        need(expected==new_world and all(e[k]==v for k,v in json.loads(json.dumps(local)).items()),'native geometry/receipt differs')
        need(old_world.keys()<=new_world.keys(),'old native occupied geometry removed')
        replacements={p for p,v in old_world.items() if new_world[p]!=v}
        if composition.endswith('V2'):
            need(len(replacements)==e['materialReplacements']==86 and all(-903<=x<=-889 and 679<=z<=689 and y in (105,106,107) for x,y,z in replacements),'old material changes beyond deliberate wall')
        else:need(not replacements,'old material changed')
        added=len(new_world.keys()-old_world.keys());need(added==e['newNativeBlocks'],'native edit census mismatch')
        g0,g1=exact_walk(old_world),exact_walk(new_world)
        need(g0==g1 and len(g0)==e['oldStances'],'native local old collision route changed')
        need(all(block(a,p)==block(b,p)==mat(v) for p,v in (COOK|QUAL).items()),'physical Cook/commercial guard changed')
        eyes=[]
        for f in OBS:
            need(f in g0,'actual old observer stance missing')
            eye=(f[0]+.5,f[1]+1.62,f[2]+.5)
            need(all(first_hit(new_world,eye,tuple(v+.5 for v in t))==t for t in FOCI),'exact sculpt witness occluded')
            eyes.append({'feet':f,'homeDryEdges':g0[f],'visibleFoci':5,'upwardAngleDegrees':round(degrees(atan2(121-eye[1],hypot(-895.5-eye[0],706.5-eye[2]))),2)})
        tail=False
        if composition.endswith('V2'):
            f=OBS[2];eye=(f[0]+.5,f[1]+1.62,f[2]+.5);t=(-877,124,705)
            need(first_hit(new_world,eye,tuple(v+.5 for v in t))==t,'actual side plume visible ray absent')
            tail={'feet':f,'target':t,'visible':True}
    rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong signed waypoint inventory')
    g=CommercialRouteGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    return {'candidate':CANDIDATE,'parent':PARENT,'priorCompositionRetained':True,'unchangedRegions':len(old['regions'])-1,'addedNativeBlocks':added,'oldOccupiedPreserved':True,'materialReplacements':len(replacements),'actualSideTailRay':tail,'preservedSignedDistances':42,'preservedPhysicalCookCells':14,'preservedCommercialCells':7,'oldLocalStances':len(g0),'actualFlamebirdRays':eyes,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof','mask'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
