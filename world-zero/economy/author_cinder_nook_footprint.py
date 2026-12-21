"""Add only a dead-end isomorphic Cinder Nook plant to exact safe-six map."""
from argparse import ArgumentParser
from collections import defaultdict
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import json
import author_regional_cook_footprints as f
import compose_cinder_nook_review as composition
from verify_regional_cook_footprint_routes import SAFE
from stormfern_usable_repair_reserve import read,need

REVIEW='911ec3a8538c33ddd59457353513f263d9326c0d8831822be959afbfa3ec7a63'
NOOK=next(s for s in f.expansion.RELOCATED_SITES if s.key=='cinder_road')
PRIOR=next(s for s in f.SITES if s.key=='cinder_road')
ADJ=((1,0),(-1,0),(0,1),(0,-1))


def isomorphic(source):
    cols=defaultdict(set)
    for (x,y,z),m in source.items():
        if m not in ('short_grass','fern','brown_mushroom'):cols[x,z].add(y)
    x,y,z=NOOK.host;before=cols[x,z];after=before|{y-1}
    def feet(v):return {y+1 for y in v if y+1 not in v and y+2 not in v}
    def edges(v):
        out=set()
        for dx,dz in ADJ:
            a,b=x+dx,z+dz;w=cols[a,b]
            for h in feet(v):
                for t in feet(w):
                    if abs(t-h)<=1 and not (t>h and h+2 in v) and not (t<h and t+2 in w):out.add(((x,h,z),(a,t,b)))
        return out
    b,e=feet(before),edges(before);a,n=feet(after),edges(after)
    old,new=(x,y-1,z),(x,y,z);mapping=lambda p:new if p==old else p
    need(a==(b-{old[1]})|{new[1]} and { (mapping(u),v) for u,v in e}==n,'relocation would alter native adjacency')
    need(sum(u==old for u,_ in e)==sum(u==new for u,_ in n)==1,'not a genuine degree-one sheltered nook')
    return {'oldHostFoot':old,'newHostFoot':new,'nativeIncidentEdgesOld':sorted(e),'nativeIncidentEdgesNew':sorted(n),'oneMappedVertex':True,'allOtherVerticesAndAdjacencyPreserved':True}

def build(safe,review):
    need((f.expansion.h(safe),f.expansion.h(review))==(SAFE,REVIEW),'exact safe six source and relocated 29 review required')
    outer=read(review,REVIEW);proof=json.loads(outer['Compatibility-Proof.json']);need(proof['cinderNookRelocation']['newExpansion']==composition.NEW,'wrong relocated runtime peer')
    ex=read(outer[f.current.c.REVIEW+composition.MEMBER],composition.NEW);source=json.loads(ex[composition.META])['sourceEvidence'];need(source['relocation']==f.expansion.RELOCATION,'wrong nook source proof')
    local=f.read_area(safe,f.expansion.AREAS[3],True);expected=f.expansion.expected(NOOK);foot=f.expansion.footprint(NOOK)
    need(all(local.get(p,'air')==m for p,m in expected.items()) and not(local.keys()&foot.keys()),'new nook expected substrate or stance changed')
    need(all(p not in local for p in f.expansion.footprint(PRIOR)),'old blocked road must remain air')
    edge=isomorphic(local);protected={tuple(a) for a in source['realms']['3']['protectedPoints']}
    need(edge['oldHostFoot'] not in protected and edge['newHostFoot'] not in protected,'mapped vertex was a protected waypoint')
    x,y,z=NOOK.host;region=f'region/r.{x//512}.{z//512}.mca'
    with ZipFile(BytesIO(safe)) as s:
        meta=json.loads(s.read('geometry-receipt.json'));members=meta['regions'];blobs={n:s.read(n) for n in members};need(len(blobs)==55 and all(f.expansion.h(v)==members[n]['sha256'] for n,v in blobs.items()),'safe-six region checksum mismatch')
    revised,chunks=f.rewrite(blobs[region],foot);need(len(chunks)==1,'nook touches multiple chunks')
    members[region]={**members[region],'dry_blocks':members[region]['dry_blocks']+2,'sha256':f.expansion.h(revised)};meta['dry_blocks']+=2
    meta['composition']={'parentSafeSix':SAFE,'sourceReview':REVIEW,'priorV1':f.V1,'cinderNookFootprint':list(foot.items()),'cinderRoadRemainsAir':True,'addedDryBlocks':2,'oldOccupiedBlocksChanged':0,'nativeRuntimeVerified':False,'visualApproval':False}
    out=BytesIO()
    with ZipFile(out,'w') as s:
        def write(k,v):s.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        for n,b in sorted(blobs.items()):write(n,revised if n==region else b)
        write('geometry-receipt.json',json.dumps(meta,sort_keys=True).encode());write('README.txt',b'OFF Cinder Nook geometry on exact safe-six Cook candidate; no entities, install, player or authority.')
    result=out.getvalue();checks={}
    for realm,area in f.expansion.AREAS.items():
        before=f.read_area(safe,area,True);after=f.read_area(result,area,True)
        need(after==before|(foot if realm==3 else {}),'nook changes other local native geometry')
        data=source['realms'][str(realm)];points=[tuple(p) for p in data['allMeasuredPoints']];actual=f.expansion.dry_pairs(realm,after,points)
        expected_pairs=[(tuple(x),tuple(y),v) for x,y,v in data['dryDistancePairs']];need(actual==expected_pairs,'relocated local actual route projection differs')
        checks[str(realm)]={'exactLocalDistancePairs':len(actual),'matchesQualifiedRelocationProof':True}
    witness={'schema':'origins/regional-cook-cinder-nook-physical-off/1','baseSafeSix':SAFE,'baseOriginalV1':f.V1,'sourceReview':REVIEW,'archive':f.expansion.h(result),'changedRegion':region,'unchangedRegions':54,'touchedChunk':chunks[0],
        'addedDryBlocks':2,'totalCookPhysicalCells':14,'totalCookSites':7,'oldOccupiedBlocksChanged':0,'terrainChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],'oldCinderRoadRemainsAir':True,'newSite':{'host':NOOK.host,'stand':NOOK.stand,'footprint':list(foot.items())},
        'nativeGraphIsomorphism':edge,'localRoutes':checks,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False,'mountAuthorized':False}
    return result,witness

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('safe','review','out','proof'):p.add_argument(k,type=Path)
    r=p.parse_args();raw,proof=build(r.safe.read_bytes(),r.review.read_bytes())
    with r.out.open('xb') as f1:f1.write(raw)
    with r.proof.open('x') as f1:json.dump(proof,f1,indent=2,sort_keys=True);f1.write('\n')
    print(json.dumps({k:v for k,v in proof.items() if k!='touchedChunk'},sort_keys=True))
