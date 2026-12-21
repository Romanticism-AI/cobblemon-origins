"""Independent native archive/lineage and all 42 signed dry distances."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife')]
from stormlee_rainweir import rebuild,zip_item
from whiteout_final_frozen_seep_v2 import PARENT,REGION,CANDIDATE,decode,need,OPTS,ROAD,BED,STAND,NORTH,SOUTH,NEEDLEWIND,CALCITE
from dove_gully_native_join import stance_graph,walk
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from compact_realm_access_routes import REGION as REGION_PATTERN,OFF,PASSABLE
from array import array
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
PROOF='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
# Native Cook-aware pooled route graph, matching the canonical physical
# Cook verifier: brown mushroom non-solid, podzol solid.
class CookRouteGraph(PooledNativeRouteGraph):
    def __init__(self,archive):
        need(digest(archive) in (PARENT,CANDIDATE),'exact reviewed Cook-aware ancestor or candidate')
        self.masks=[0];self.feet=[0];self.chunks={};unique={0:0}
        flora=PASSABLE|{'minecraft:brown_mushroom'}
        with ZipFile(archive) as z:
            for name in z.namelist():
                match=REGION_PATTERN.fullmatch(name)
                if not match:continue
                rx,rz=map(int,match.groups())
                for i,packet in records(z.read(name)).items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    vox=parse_chunk(payload(packet),cx,cz,**OPTS);masks=[0]*256
                    for (x,y,t),m in vox.items():
                        if m not in flora:masks[x+16*t]|=1<<(y+OFF)
                    ids=array('I')
                    for m in masks:
                        v=unique.get(m)
                        if v is None:
                            v=len(self.masks);unique[m]=v;self.masks.append(m);self.feet.append((m<<1)&~m&~(m>>1))
                        ids.append(v)
                    self.chunks[cx,cz]=ids

# These fourteen actual physical cells were independently decoded from
# exact f410 -> 9156 native delta, not inferred from labels.
COOK={
(-1015,86,631):'podzol',(-1015,87,631):'brown_mushroom',(-963,98,592):'podzol',(-963,99,592):'brown_mushroom',
(-1029,89,624):'podzol',(-1029,90,624):'brown_mushroom',(-1027,92,590):'podzol',(-1027,93,590):'brown_mushroom',
(941,66,613):'moss_block',(941,67,613):'fern',(928,69,607):'moss_block',(928,70,607):'fern',
(945,68,596):'moss_block',(945,69,596):'fern'}
def plant(z,p):
    x,y,t=p;cx,cz=x//16,t//16
    raw=records(z.read(f'region/r.{cx//32}.{cz//32}.mca'))
    return parse_chunk(payload(raw[cx%32+32*(cz%32)]),cx,cz,**OPTS).get((x%16,y,t%16))
def digest(p):return sha256(p.read_bytes()).hexdigest()
def verify(base,review,proof):
    need((digest(base),digest(review),digest(proof))==(PARENT,CANDIDATE,PROOF),'wrong exact inputs')
    with ZipFile(base) as a,ZipFile(review) as b:
        old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'))
        need(old['regions'].keys()==new['regions'].keys(),'region inventory changed')
        inherited=dict(new['composition']);e=inherited.pop('whiteoutFinalFrozenSeepV2')
        need(inherited==old['composition'],'earlier composition evidence overwritten')
        for r in old['regions']:
            if r!=REGION:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated native region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()<=after.keys() and x[4096:8192]==y[4096:8192],'native packet removed or timestamp changed')
        edits={i for i,v in after.items() if before.get(i)!=v}
        need(sorted(edits)==e['changedPackets'],'changed packet identity differs')
        added=0;cols=set();prior_count=0
        for i in sorted(edits):
            cx,cz=-96+i%32,-160+i//32
            p=decode(i,before[i]) if i in before else {};q=decode(i,after[i])
            need(p.keys()<=q.keys() and all(q[k]==v for k,v in p.items()),'old native material changed')
            more=q.keys()-p.keys();added+=len(more);cols.update((cx*16+x,cz*16+z) for x,_,z in more);prior_count+=len(p)
        need(added==e['addedNativeBlocks'] and len(cols)==e['newNativeColumns'],'native geometry census changed')
        # Independently decode the actual legal new world and re-check
        # every free-edge safety probe from reachable new stances.
        def local_world(packets):
            w={}
            for i,p in packets.items():
                cx,cz=-96+i%32,-160+i//32
                if not -96<=cx<=-83 or not -151<=cz<=-139:continue
                for (x,y,z),m in decode(i,p).items():
                    X,Z=cx*16+x,cz*16+z
                    if -1520<=X<=-1320 and -2410<=Z<=-2220:w[X,y,Z]=m.removeprefix('minecraft:')
            return w
        old_local,new_local=local_world(before),local_world(after)
        g0,g1=stance_graph(old_local),stance_graph(new_local)
        for origin in (ROAD,NORTH,SOUTH):
            _,d0=walk(old_local,g0,origin);_,d1=walk(new_local,g1,origin)
            need(all(d1.get(p)==v for p,v in d0.items()) and all(p[::2] in cols for p in d1.keys()-d0.keys()),'native old stance changed or old unreachable area joined')
        _,d=walk(new_local,g1,ROAD);checked=0;hazards=[]
        for x,y,z in d:
            if (x,z) not in cols:continue
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                X,Z=x+dx,z+dz;checked+=1
                if any((X,y+i,Z) in new_local for i in (0,1)):continue
                if not any((X,h0-1,Z) in new_local for h0 in range(y-3,y+1)):hazards.append(((x,y,z),(X,Z)))
        need(checked==e['newReachableEdgeChecks'] and not hazards,'actual native unsupported drop')
        need(all(plant(a,p)==plant(b,p)=='minecraft:'+m for p,m in COOK.items()),'physical Cook cell changed')
    data=json.loads(proof.read_bytes());rows=data['candidateWaypoints']
    need(len(rows)==21 and len({tuple(w['feet']) for w in rows})==21,'wrong signed waypoint inventory')
    baseline_graph=CookRouteGraph(base)
    before_mid=baseline_graph.distances(NEEDLEWIND,{CALCITE,ROAD})
    del baseline_graph
    g=CookRouteGraph(review);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    after_mid=g.distances(NEEDLEWIND,{CALCITE,ROAD,BED,STAND});from_haul=g.distances(CALCITE,{ROAD,BED,STAND});need(all(after_mid[p]==v for p,v in before_mid.items()),'direct existing Needlewind→Calcite/road route changed')
    need(350<=after_mid[BED]<=900 and 350<=from_haul[BED]<=850,'L8 habitat not in actual late gap')
    return {'actualNativeEdgeChecks':checked,'actualNativeUnsupportedDropOverThree':len(hazards),'preservedPhysicalCookCells':14,'oldDirectNeedlewindToCalcite':before_mid[CALCITE],'needlewindToRoad':before_mid[ROAD],'needlewindToBed':after_mid[BED],'calciteToBed':from_haul[BED],'needlewindToObserver':after_mid[STAND],'calciteToObserver':from_haul[STAND],'candidate':CANDIDATE,'parent':PARENT,'priorCompositionRetained':True,'unchangedRegions':len(old['regions'])-1,'exactOldVoxelsInChangedPackets':prior_count,
            'addedNativeBlocks':added,'newColumns':len(cols),'preservedSignedDistances':42,'nativePlayer':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
