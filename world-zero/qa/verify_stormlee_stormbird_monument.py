"""Independent native archive/lineage and all 42 signed dry distances."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife')]
from stormlee_stormbird_monument import PARENT,REGION,load,records,design,need,MASK,OPTS
from stormlee_stormbird_monument_v1 import design as design1
from stormlee_stormbird_monument_v3 import design as design3
from stormlee_weather_feather import exact_walk,ALTAR,EXIT
from gzip import decompress
from sparse_world import parse_masks
from offline_anvil import parse_chunk
from galespine_lee_spall import payload,first_hit
from math import degrees,atan2,hypot
from compact_realm_access_routes import REGION as REGION_PATTERN,OFF,PASSABLE
from array import array
from verify_fulgar_final_training_terrace import COOK
from galespine_lee_spall import records
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
PROOF='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
PINS={'2d46b4490162bc4ec8d78fc9c58d42f4fc3673a9764edf89d9c9351282881c6a':('stormleeStormbirdMonument',design1),
      'c7c68739ad4b70f6a79351fd90c34db25945f5cdcfe34ede4e1cd555325afde9':('stormleeStormbirdMonumentV2',design),
      'bf3098f07afcc9bbb907220af7b1f77bb073725096a6c1583677c28da2b02b4c':('stormleeStormbirdMonumentV3',design3)}
QUAL={(-1682,117,-1656):'copper_ore',(-1680,117,-1656):'iron_ore',(-1679,117,-1657):'copper_ore',
      (-1677,117,-1657):'iron_ore',(-1677,117,-1655):'smithing_table',(-1671,118,-1655):'iron_ore',(-1671,118,-1653):'copper_ore'}
def block(archive,p):
    x,y,z=p;cx,cz=x//16,z//16
    r=records(archive.read(f'region/r.{cx//32}.{cz//32}.mca'))
    return parse_chunk(payload(r[cx%32+32*(cz%32)]),cx,cz,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,extra_dry={'moss_block'}).get((x%16,y,z%16))
class CommercialRouteGraph(PooledNativeRouteGraph):
    def __init__(self,archive,expected):
        need(digest(archive)==expected,'exact reviewed Cook-aware ancestor or candidate')
        self.masks=[0];self.feet=[0];self.chunks={};unique={0:0}
        flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                match=REGION_PATTERN.fullmatch(name)
                if not match:continue
                rx,rz=map(int,match.groups())
                for i,packet in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,extra_dry={'moss_block'});masks=[0]*256
                    for (x,y,t),m in vox.items():
                        if m not in flora:masks[x+16*t]|=1<<(y+OFF)
                    ids=array('I')
                    for m in masks:
                        v=unique.get(m)
                        if v is None:
                            v=len(self.masks);unique[m]=v;self.masks.append(m);self.feet.append((m<<1)&~m&~(m>>1))
                        ids.append(v)
                    self.chunks[cx,cz]=ids

def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof,mask):
    CANDIDATE=digest(review);need(CANDIDATE in PINS and digest(mask)==MASK,'wrong exact mask/candidate')
    composition,author=PINS[CANDIDATE];m=parse_masks(json.loads(decompress(mask.read_bytes())))['zapdos']
    need((digest(base),digest(review),digest(proof))==(PARENT,CANDIDATE,PROOF),'wrong exact inputs')
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'region inventory changed')
        inherited=dict(new['composition']);e=inherited.pop(composition)
        need(inherited==old['composition'],'earlier composition evidence overwritten')
        for r in old['regions']:
            if r!=REGION:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated native region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()<=after.keys() and x[4096:8192]==y[4096:8192],'native packet removed or timestamp changed')
        edits={i for i,v in after.items() if before.get(i)!=v}
        need(sorted(edits)==e['changedPackets'],'changed packet identity differs')
        old_world=load(before);new_world=load(after)
        expected,changes,local_review=author(old_world,m)
        need(expected==new_world,'native architecture does not match authored scope')
        need(all(e[k]==v for k,v in json.loads(json.dumps(local_review)).items()),'native local review differs')
        added=len(new_world.keys()-old_world.keys());removed=len(old_world.keys()-new_world.keys())
        changed=sum(old_world[p]!=new_world[p] for p in old_world.keys()&new_world.keys())
        need((added,removed,changed)==(e['newNativeBlocks'],e['removedNativeBlocks'],e['materialReplacements']),'native edit census changed')
        need(exact_walk(old_world)==exact_walk(new_world),'actual decoded old walk graph changed')
        arrival=[]
        if composition.endswith(('V2','V3')):
            g0=exact_walk(old_world);foci=((657,100,263),(687,100,264),(675,99,268),(683,98,267),(669,107,265)) if composition.endswith('V2') else ((652,104,263),(691,105,262),(675,99,268),(681,100,267),(671,108,263))
            for f,expected in (((671,79,292),3),((670,79,296),8),((666,82,351),67)):
                need(g0[f]==expected,'old actual arrival stance changed')
                x,y,z=f;eye=x+.5,y+1.62,z+.5
                need(all(first_hit(new_world,eye,tuple(v+.5 for v in t))==t for t in foci),'real arrival bird ray missing')
                arrival.append({'feet':f,'homeDryEdges':expected,'upwardAngleDegrees':round(degrees(atan2(96-eye[1],hypot(672.5-eye[0],262.5-eye[2]))),2),'visibleFoci':5})
        need(all(block(a,p)==block(b,p)=='minecraft:'+v for p,v in (COOK|QUAL).items()),'physical resource/qualification guard changed')
    data=json.loads(proof.read_bytes());rows=data['candidateWaypoints']
    need(len(rows)==21 and len({tuple(w['feet']) for w in rows})==21,'wrong signed waypoint inventory')
    g=CommercialRouteGraph(review,CANDIDATE);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    return {'candidate':CANDIDATE,'parent':PARENT,'priorCompositionRetained':True,'unchangedRegions':len(old['regions'])-1,'addedNativeBlocks':added,'removedNativeBlocks':removed,'materialReplacements':changed,'preservedSignedDistances':42,'preservedPhysicalCookCells':14,'preservedCommercialCells':7,'oldLocalStances':len(exact_walk(old_world)),'actualArrivalReveal':arrival,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof','mask'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
