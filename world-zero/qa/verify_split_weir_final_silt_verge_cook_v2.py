"""Independent native archive/lineage and all 42 signed dry distances."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('','continental','platform','moltres','wildlife')]
from stormlee_rainweir import rebuild,zip_item
from split_weir_final_silt_verge_cook_v2 import PARENT,REGION,CANDIDATE,decode,need,OPTS,HOME,BED,STAND,NORTH,SOUTH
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
        need(digest(archive)==CANDIDATE,'exact reviewed Cook-aware candidate')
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
        inherited=dict(new['composition']);e=inherited.pop('splitWeirFinalSiltVergeCookV2')
        need(inherited==old['composition'],'earlier composition evidence overwritten')
        for r in old['regions']:
            if r!=REGION:need(old['regions'][r]==new['regions'][r] and a.read(r)==b.read(r),'unrelated native region changed')
        x,y=a.read(REGION),b.read(REGION);before,after=records(x),records(y)
        need(before.keys()<=after.keys() and x[4096:8192]==y[4096:8192],'native packet removed or timestamp changed')
        edits={i for i,v in after.items() if before.get(i)!=v}
        need(sorted(edits)==e['changedPackets'],'changed packet identity differs')
        added=0;cols=set();prior_count=0
        for i in sorted(edits):
            cx,cz=-64+i%32,32+i//32
            p=decode(i,before[i]) if i in before else {};q=decode(i,after[i])
            need(p.keys()<=q.keys() and all(q[k]==v for k,v in p.items()),'old native material changed')
            more=q.keys()-p.keys();added+=len(more);cols.update((cx*16+x,cz*16+z) for x,_,z in more);prior_count+=len(p)
        need(added==e['addedNativeBlocks'] and len(cols)==e['newNativeColumns'],'native geometry census changed')
        need(not edits&{163,224} and all(plant(a,p)==plant(b,p)=='minecraft:'+m for p,m in COOK.items()),'physical Cook cell/packet changed')
    data=json.loads(proof.read_bytes());rows=data['candidateWaypoints']
    need(len(rows)==21 and len({tuple(w['feet']) for w in rows})==21,'wrong signed waypoint inventory')
    g=CookRouteGraph(review);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
        for w in r:
            f=tuple(w['feet']);need((central[f],d[f])==(w['steps_from_archive'],w['steps_from_sanctuary']),'changed campaign route '+w['name'])
    local=g.distances(HOME,{BED,STAND,NORTH,SOUTH});need(local[BED]==73 and local[STAND]==65,'new L1 global home route changed')
    return {'preservedPhysicalCookCells':14,'globalCookAwareHomeToBed':local[BED],'globalCookAwareHomeToObserver':local[STAND],'candidate':CANDIDATE,'parent':PARENT,'priorCompositionRetained':True,'unchangedRegions':len(old['regions'])-1,'exactOldVoxelsInChangedPackets':prior_count,
            'addedNativeBlocks':added,'newColumns':len(cols),'preservedSignedDistances':42,'nativePlayer':False,'visualApproval':False}
def combined_codec(common,candidate,out):
    need(digest(common)=='f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a' and digest(candidate)==CANDIDATE,'exact shared ancestor and direct review required')
    result={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':0,'dry_blocks':0,'regions':{}}
    blobs={};add=0
    with ZipFile(common) as a,ZipFile(candidate) as b:
        names={n for n in a.namelist() if n.startswith('region/')}
        edits={n for n in names if a.read(n)!=b.read(n)}
        need(edits=={'region/r.-2.1.mca','region/r.-3.1.mca','region/r.1.1.mca'},'combined ancestor region inventory differs')
        for n in sorted(edits):
            old,new=records(a.read(n)),records(b.read(n));ids={i for i in old.keys()|new.keys() if old.get(i)!=new.get(i)}
            packets={i:new[i] for i in ids};count=0;rx,rz=map(int,n[9:-4].split('.'))
            for i in ids:
                cx,cz=rx*32+i%32,rz*32+i//32
                p=parse_chunk(payload(old[i]),cx,cz,**OPTS) if i in old else {}
                q=parse_chunk(payload(new[i]),cx,cz,**OPTS)
                need(p.keys()<=q.keys() and all(q[k]==v for k,v in p.items()),'combined ancestor occupied voxel changed')
                add+=len(q)-len(p);count+=len(q)
            blob=rebuild(b.read(n),packets);blobs[n]=blob
            result['regions'][n]={'chunks':len(ids),'dry_blocks':count,'sha256':sha256(blob).hexdigest()}
            result['terrain_chunks']+=len(ids);result['dry_blocks']+=count
    need(add==14667+14 and result['terrain_chunks']==18,'combined native cells or packet census differs')
    with ZipFile(out,'x') as z:
        for n,blob in sorted(blobs.items()):zip_item(z,n,blob)
        zip_item(z,'geometry-receipt.json',json.dumps(result,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF combined physical Cook + direct L1 changed-native-packet proof only.\n')
    need(digest(out)=='0e51d64e680be3ffaaba27e13736238d036eb7a30a6ec1a1361c9c7cf6628724','combined exact codec changed')
    return {'codec':digest(out),'actualCombinedAddedCells':add,'cookCells':14,'chunks':result['terrain_chunks'],'dryBlocks':result['dry_blocks']}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','review','proof'):p.add_argument(n,type=Path)
    p.add_argument('--common',type=Path);p.add_argument('--combined-codec',type=Path)
    a=p.parse_args()
    need(bool(a.common)==bool(a.combined_codec),'both shared ancestor and combined codec output required')
    r=verify(a.base,a.review,a.proof)
    if a.common:r['combinedCodec']=combined_codec(a.common,a.review,a.combined_codec)
    print(json.dumps(r,sort_keys=True,indent=2))
