"""Direct exact V3 + seven relocated Cook footprint successor; no blind union."""
from argparse import ArgumentParser
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
import author_regional_cook_footprints as f
import author_cinder_nook_footprint as n
import compose_cinder_nook_review as c
from verify_regional_cook_footprint_routes import NOOK
from stormfern_usable_repair_reserve import read,need

V3='f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a'
V1_GLOBAL='fc01cf81d8c1bf8a61af516cd1edc91d2b8667d6e683329d6bf733385e2c6c6a'
CAVE='region/r.-4.1.mca'
SITES=tuple(f.expansion.ORIGINALS.values())+f.expansion.RELOCATED_SITES


def unpack(raw):
    with ZipFile(BytesIO(raw)) as z:
        receipt=json.loads(z.read('geometry-receipt.json'));members=receipt['regions'];out={k:z.read(k) for k in members}
        need(len(out)==55 and set(z.namelist())==set(out)|{'README.txt','geometry-receipt.json'} and all(f.expansion.h(v)==members[k]['sha256'] for k,v in out.items()),'wrong exact region contents')
        return receipt,out

def build(v3,v1,v1_nook,review,v1_global):
    need(tuple(f.expansion.h(x) for x in (v3,v1,v1_nook,review,v1_global))==(V3,f.V1,NOOK,n.REVIEW,V1_GLOBAL),'exact V3 and validated V1 relocation lineage required')
    route=json.loads(v1_global);need(route['geometry']==NOOK and route['allSignedDistancesPreserved'] is True and route['preservedSignedDistances']==42,'V1 relocation route approval missing')
    r3,b3=unpack(v3);r1,b1=unpack(v1);rn,bn=unpack(v1_nook)
    need(set(b3)==set(b1)==set(bn) and {k for k in b3 if b3[k]!=b1[k]}=={CAVE},'unexpected V3 terrain delta')
    need(r3['terrain_chunks']==r1['terrain_chunks']==rn['terrain_chunks']==16723 and r3['dry_blocks']==r1['dry_blocks']+74 and rn['dry_blocks']==r1['dry_blocks']+14,'predecessor cell census mismatch')
    outer=read(review,n.REVIEW);exp=read(outer[f.current.c.REVIEW+c.MEMBER],c.NEW);evidence=json.loads(exp[c.META])['sourceEvidence'];need(evidence['relocation']==f.expansion.RELOCATION,'wrong relocated source proof')
    patches=defaultdict(dict);localProof={}
    for realm,area in f.expansion.AREAS.items():
        source=f.read_area(v3,area,False);prior=f.read_area(v1,area,False);planted=f.read_area(v1_nook,area,True)
        need(source==prior and f.linked.packet_scope(v3,area)==f.linked.packet_scope(v1,area),'V3 edited Cook local native chunks')
        changes={}
        for site in (s for s in SITES if s.realm==realm):
            expected=f.expansion.expected(site);foot=f.expansion.footprint(site);need(all(source.get(p,'air')==m for p,m in expected.items()) and not(source.keys()&foot.keys()),'V3 site geometry changed')
            for p,m in foot.items():need(p not in changes,'overlapping sites');changes[p]=m;patches[f'region/r.{p[0]//512}.{p[2]//512}.mca'][p]=m
        need(planted==source|changes,'V1 relocated native witness differs from direct V3 additions')
        localProof[str(realm)]={'sourceNativeCellsExact':len(source),'newFootprintCells':len(changes),'sourceRawLocalPacketsExact':True}
    need(sum(map(len,patches.values()))==14 and CAVE not in patches,'Cook overlaps V3 cave repair')
    need(set(patches)=={k for k in bn if bn[k]!=b1[k]},'V1 proved resource region mismatch')
    updated={};chunks=[]
    for name,patch in patches.items():
        need(b3[name]==b1[name],'V3 affected Cook resource region source changed')
        # Directly write current V3 region's own packet table, not copy V1
        # output. Then require the independently proved output byte parity.
        raw,witness=f.rewrite(b3[name],patch);need(raw==bn[name],'direct V3 authored resource region differs from proved V1 encoding')
        updated[name]=raw;chunks.extend(witness)
        r3['regions'][name]={**r3['regions'][name],'dry_blocks':r3['regions'][name]['dry_blocks']+len(patch),'sha256':f.expansion.h(raw)}
    need(len(chunks)==7,'unexpected touched chunks')
    r3['dry_blocks']+=14;r3['composition']={'parentV3':V3,'priorApprovedV1Geometry':NOOK,'priorV1GlobalRouteProof':V1_GLOBAL,'sourceReview':n.REVIEW,'directNativeEncoding':True,'resourceRegionsDisjointFromV3Cave':True,'addedDryBlocks':14,'oldOccupiedBlocksChanged':0,'nativeRuntimeVerified':False,'visualApproval':False}
    out=BytesIO()
    with ZipFile(out,'w') as z:
        def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        for name,raw in sorted(b3.items()):write(name,updated.get(name,raw))
        write('geometry-receipt.json',json.dumps(r3,sort_keys=True).encode());write('README.txt',b'OFF direct V3 + seven Cinder Nook Cook footprint geometry. V3 visual HOLD, no runtime or authority.')
    result=out.getvalue();rr,rb=unpack(result)
    need({k for k in rb if rb[k]!=b3[k]}==set(patches) and rb[CAVE]==b3[CAVE],'unrelated V3 region changed')
    for realm,area in f.expansion.AREAS.items():
        after=f.read_area(result,area,True);need(after==f.read_area(v1_nook,area,True),'local V3 Cook readback differs')
        data=evidence['realms'][str(realm)];pts=[tuple(p) for p in data['allMeasuredPoints']];actual=f.expansion.dry_pairs(realm,after,pts);expected=[(tuple(a),tuple(b),v) for a,b,v in data['dryDistancePairs']]
        need(actual==expected,'V3 direct local route proof differs');localProof[str(realm)]['exactLocalDistancePairs']=len(actual)
    proof={'schema':'origins/ashford-v3-cinder-nook-direct-geometry-off/1','baseV3':V3,'baseV1':f.V1,'provedV1NookGeometry':NOOK,'v1GlobalProof':V1_GLOBAL,'sourceReview':n.REVIEW,'archive':f.expansion.h(result),
         'v3ChangedRegionPreserved':CAVE,'v3CaveRegionSha256Unchanged':f.expansion.h(rb[CAVE]),'sourceCookRegionsDisjointFromV3Cave':True,'directCookRegionsByteEqualV1Proof':sorted(updated),'unchangedV3Regions':52,'touchedChunks':chunks,'nativeCellsAdded':14,'oldOccupiedCellsChanged':0,'terrainChunks':rr['terrain_chunks'],'dryBlocks':rr['dry_blocks'],'localProof':localProof,'visualApproval':False,'runtimeActivated':False,'mountAuthorized':False,'nativePlayed':False}
    return result,proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('v3','v1','v1_nook','review','v1_global','out','proof'):p.add_argument(k,type=Path)
    a=p.parse_args();raw,proof=build(*(getattr(a,k).read_bytes() for k in ('v3','v1','v1_nook','review','v1_global')))
    with a.out.open('xb') as f1:f1.write(raw)
    with a.proof.open('x') as f1:json.dump(proof,f1,sort_keys=True,indent=2);f1.write('\n')
    print(json.dumps({k:v for k,v in proof.items() if k!='touchedChunks'},sort_keys=True))
