"""Independent exact native missing-packet correction and all 42 dry routes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from gzip import decompress
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife','articuno')]
from emberthorn_southeast_envelope import PARENT,MASK,REGION,BOUNDS,MISSING,design,read,decode,records,need
from sparse_world import parse_masks
from verify_stormlee_stormbird_monument import COOK,QUAL,block,PROOF
from compact_realm_access_routes import REGION as REGION_PATTERN,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from galespine_lee_spall import payload
from offline_anvil import parse_chunk
from array import array
from compare_landscape_routes import CENTRAL
CANDIDATE='ac0923d79a4c1f5af1019da5c9eaa17c25b360495bae960803ae9f9122048787'
class GatheringSuccessorGraph(PooledNativeRouteGraph):
    def __init__(self,archive,expected):
        need(digest(archive)==expected,'wrong exact combined successor')
        self.masks=[0];self.feet=[0];self.chunks={};unique={0:0};flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                m=REGION_PATTERN.fullmatch(name)
                if not m:continue
                rx,rz=map(int,m.groups())
                for i,p in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(p),cx,cz,extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=(rx,rz) in {(-4,-4),(-2,1),(-3,1)},stormfern_hosts=(rx,rz)==(1,1))
                    masks=[0]*256
                    for (x,y,z0),v in vox.items():
                        if v not in flora:masks[x+16*z0]|=1<<(y+OFF)
                    ids=array('I')
                    for v in masks:
                        a=unique.get(v)
                        if a is None:a=len(self.masks);unique[v]=a;self.masks.append(v);self.feet.append((v<<1)&~v&~(v>>1))
                        ids.append(a)
                    self.chunks[cx,cz]=ids
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,mask):
    need(tuple(map(digest,(base,review,proof,mask)))==(PARENT,CANDIDATE,PROOF,MASK),'wrong exact inputs')
    m=parse_masks(json.loads(decompress(mask.read_bytes())))['moltres']
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        inherited=dict(new['composition']);r=inherited.pop('emberthornSoutheastEnvelope')
        need(inherited==old['composition'] and old['regions'].keys()==new['regions'].keys(),'earlier exact composition changed')
        for n in old['regions']:
            if n!=REGION:need(old['regions'][n]==new['regions'][n] and a.read(n)==b.read(n),'unrelated native region changed')
        x,y=a.read(REGION),b.read(REGION);p,q=records(x),records(y)
        missing=MISSING[0]%32+32*(MISSING[1]%32)
        need(q.keys()-p.keys()=={missing} and p.keys()<=q.keys() and x[4096:8192]==y[4096:8192],'unexpected packet/timestamp drift')
        edits={i for i,v in q.items() if p.get(i)!=v};need(sorted(edits)==r['changedPackets'],'native edit census mismatch')
        prior=0;added=0
        for i in edits:
            u=decode(REGION,i,p[i]) if i in p else {};v=decode(REGION,i,q[i])
            need(u.keys()<=v.keys() and all(v[k]==m for k,m in u.items()),'old native material changed')
            prior+=len(u);added+=len(v)-len(u)
        o,w=read(REGION,x,BOUNDS),read(REGION,y,BOUNDS)
        beds=old['composition']['sanctuaryPriorComposition']['threeRealmStarterHuntAcreage']['moltres']['beds']
        expected,local=design(o,m,beds)
        need(w==o|expected and added==r['newNativeBlocks'] and all(r[k]==v for k,v in json.loads(json.dumps(local)).items()),'native geometry/receipt drift')
        need(all(block(a,p)==block(b,p)=='minecraft:'+v for p,v in (COOK|QUAL).items()),'old physical Cook/commercial cells changed')
        allbeds=old['composition']['sanctuaryPriorComposition']['threeRealmStarterHuntAcreage']
        packet_occurrences=0
        for realm,site in allbeds.items():
            for f in site['beds']:
                X,Y,Z=f['bed']
                for cx in range((X-8)//16,(X+8)//16+1):
                    for cz in range((Z-8)//16,(Z+8)//16+1):
                        n=f'region/r.{cx//32}.{cz//32}.mca'
                        need(n in b.namelist() and cx%32+32*(cz%32) in records(b.read(n)),'starter bed envelope still missing '+realm+str((cx,cz)))
                        packet_occurrences+=1
    rows=json.loads(proof.read_bytes())['candidateWaypoints'];need(len(rows)==21,'wrong signed waypoint inventory')
    g=GatheringSuccessorGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        rr=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in rr if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in rr})
        for w in rr:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    return {'candidate':CANDIDATE,'parent':PARENT,'exactPriorVoxelsInChangedPackets':prior,'newNativeBlocks':added,'oldStancesExact':r['oldStancesExact'],'newStances':0,'restoredPacket':MISSING,'starterEnvelopePacketOccurrences':packet_occurrences,'preservedSignedDistances':42,'preservedPhysicalCookCells':14,'preservedCommercialCells':7,'unchangedRegions':len(old['regions'])-1,'priorCompositionExact':True,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof','mask'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
