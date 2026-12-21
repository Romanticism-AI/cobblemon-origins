"""Compact complete physical V3 geometry + separate optional 29-pack review."""
from argparse import ArgumentParser
from pathlib import Path
import json
import author_cinder_nook_v3 as v
import compose_current_regional_cook as current
from verify_regional_cook_footprint_routes import V3_NOOK
from stormfern_usable_repair_reserve import read,bundle,js,need

EXPANDED='0e86d5d87f3493527b938a975ca4de819925aff11f38e06bb2e1a78697fe000b'
DIRECT='7f906355a85a01926a7b6455fd8d0f05fbbf783473cfbf2495cb10c8f660b30b'
UNPLANTED='3375f41868a026a18d150e38f695fed09e74153098e066e6b45b24d853123e71'
DELTA='d0ef0bff275dafaca32c3ea9c3cdae4f7ef2e02589fe207f9a5caf63ca0db6db'
GLOBAL='7ce63be19a5d8ddd86476c203d49717510b5158c167689d759a231624ad184f3'
PARSER='0b44d8d1796853ab0753e68c368522a2dfad6598112bac96fd90caa0c7f6076a'
WORLD='ORIGINS-Expanded-Rehearsal-OFF/'


def build(expanded,canonical,geometry,review,direct,unplanted,delta,routes,parser):
    pins=tuple(v.f.expansion.h(x) for x in (expanded,canonical,geometry,review,direct,unplanted,delta,routes,parser))
    need(pins==(EXPANDED,current.CURRENT,V3_NOOK,v.n.REVIEW,DIRECT,UNPLANTED,DELTA,GLOBAL,PARSER),'exact V3 review components required')
    src=read(expanded,EXPANDED);rt=read(canonical,current.CURRENT);rr=read(review,v.n.REVIEW)
    source_world=json.loads(src['Expanded-World-Review.json']);source_regions=json.loads(src['World-Region-SHA256.json']);members=current.c.manifest(rr)
    need(source_world['geometry']==v.V3 and source_world['runtimeSource']==current.CURRENT and source_world['mountAuthorized'] is False and source_world['allDefaultGatesUnarmed'] is True and len(members)==29,'wrong expanded source or optional review')
    sourcepacks={Path(n).name:b for n,b in src.items() if n.startswith(WORLD+'datapacks/') and n.endswith('.zip')};canonpacks={Path(n).name:b for n,b in rt.items() if n.startswith('datapacks/') and n.endswith('.zip')}
    need(sourcepacks==canonpacks and len(sourcepacks)==18 and src['Canonical-Source-Verification.json']==rt['Trial-Verification.json'],'original current source 18 authority drift')
    need(members[current.ROOM]==current.c.sha(sourcepacks[current.ROOM]),'latest exact Room Authority lost')
    g,blobs=v.unpack(geometry);oldidx=source_regions['regions'];need(len(oldidx)==len(blobs)==55 and oldidx.keys()==blobs.keys(),'source geometry region inventory changed')
    need(all(current.c.sha(src[WORLD+k])==pin for k,pin in oldidx.items()),'wrong expanded source native bytes')
    authored={k for k in blobs if current.c.sha(blobs[k])!=oldidx[k]};d=json.loads(direct)
    need(authored==set(d['directCookRegionsByteEqualV1Proof']) and len(authored)==3 and v.CAVE not in authored and g['dry_blocks']==48551054,'unintended physical V3 delta')
    u,a,r,p=map(json.loads,(unplanted,delta,routes,parser))
    need(u['sourceReview']==v.n.REVIEW and u['targetGeometry']==v.V3 and u['status']=={'EXACT':1482} and u['allFixedTruthPreserved'] is True,'unplanted absolute proof wrong')
    need(a['sourceReview']==v.n.REVIEW and a['target']==V3_NOOK and a['status']=={'exact':1440,'intentional':42} and a['unrelatedConditionsAltered']==0,'planted guard delta wrong')
    need(r['geometry']==V3_NOOK and r['allSignedDistancesPreserved'] is True and r['preservedSignedDistances']==42,'global route proof wrong')
    need(p['archive']==v.n.REVIEW and p['verifiedParser']['rejected']==0,'optional parser proof wrong')
    proof={'schema':'origins/expanded-v3-cinder-nook-complete-review/1','sourceExpandedV3':EXPANDED,'sourceGeometryV3':v.V3,'sourceCanonicalRuntime':current.CURRENT,
           'completePhysicalGeometry':V3_NOOK,'optionalRegional29Review':v.n.REVIEW,'source18CanonicalPacks':{k:current.c.sha(b) for k,b in sorted(canonpacks.items())},'optional29Packs':members,
           'sourceLevelDatSha256':current.c.sha(src[WORLD+'level.dat']),'sourceMetadataSha256':current.c.sha(rt['Trial-Verification.json']),'sourceWorldReviewSha256':current.c.sha(src['Expanded-World-Review.json']),
           'regions':55,'physicalResourceSites':7,'addedNativeCells':14,'unchangedV3Regions':52,'preservedV3CaveRegion':v.CAVE,'preservedSignedDistances':42,'absoluteGuardDeltaIntentional':42,'absoluteGuardUnchanged':1440,
           'nativeGeometryCodec':{'chunks':16723,'sections':35555,'dryBlocks':48551054},'sourceExpandedArchiveReferencedNotDuplicated':True,'noLevelDatOrDatapacksExtracted':True,'optionalPackMountAuthorized':False,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False,'notAPlayableRelease':True}
    files={'GEOMETRY_REVIEW/ORIGINS-V3-Cinder-Nook-Geometry-OFF.zip':geometry,'OPTIONAL_REVIEW/ORIGINS-Regional-Cinder-Nook-29-OFF.zip':review,
        'SOURCE_PROOFS/Canonical-Source-Verification.json':rt['Trial-Verification.json'],'SOURCE_PROOFS/Expanded-World-Review.json':src['Expanded-World-Review.json'],'SOURCE_PROOFS/World-Region-SHA256.json':src['World-Region-SHA256.json'],
        'PROOFS/Direct-Geometry.json':direct,'PROOFS/Unplanted-All-29-Absolute.json':unplanted,'PROOFS/Physical-Guard-Delta.json':delta,'PROOFS/Global-42-Routes.json':routes,'PROOFS/Optional-29-Parser.json':parser,
        'Combined-Review.json':js(proof),'README.txt':b'OFF review only: complete physical V3 geometry and separate optional 29-pack review. Source expanded V3 and 18 canonical metadata remain unchanged. No level.dat, install, enablement or native gameplay authorization. V3 visual HOLD.\n'}
    return bundle(files),proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('expanded','canonical','geometry','review','direct','unplanted','delta','routes','parser','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw,proof=build(*(getattr(a,k).read_bytes() for k in ('expanded','canonical','geometry','review','direct','unplanted','delta','routes','parser')))
    with a.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':current.c.sha(raw),**proof},sort_keys=True))
