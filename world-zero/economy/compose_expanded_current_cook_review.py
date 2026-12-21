"""Opaque expanded V1 + current 29 compatibility review, never a world installer."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
import json
from zipfile import ZipFile
import audit_current_regional_cook_geometry as audit
import compose_current_regional_cook as current
from stormfern_usable_repair_reserve import bundle, js, read, need

EXPANDED='d67a7924ec116208d0763af1972193473cb55b15b204f5917f9f71b8b0453ec7'
V1=audit.native.CANDIDATES['ashford-cave-final-v1']
WORLD='ORIGINS-Expanded-Rehearsal-OFF/'

def build(expanded,review,runtime,canonical,habitats,progression,geometry):
    ex=read(expanded.read_bytes(),EXPANDED);review_raw=review.read_bytes();rt=read(runtime.read_bytes(),current.CURRENT)
    nested=read(review_raw,audit.REVIEW);proof=json.loads(nested['Compatibility-Proof.json']);members=current.c.manifest(nested)
    need(members==proof['members'] and len(members)==29 and proof['currentCanonicalRuntime']==current.CURRENT and proof['defaultOff'] is True,'wrong current review')
    geom=json.loads(ex['Expanded-World-Review.json']);idx=json.loads(ex['World-Region-SHA256.json'])
    need(geom['geometry']==V1 and idx['source_geometry_sha256']==V1 and geom['runtimeSource']==current.CURRENT and geom['mountAuthorized'] is False and geom['allDefaultGatesUnarmed'] is True,'wrong expanded V1 review')
    need(audit.native.digest(geometry)==V1 and len(idx['regions'])==55,'exact V1 regions required')
    with ZipFile(geometry) as z:
        for name,sha in idx['regions'].items():
            need(current.c.sha(ex[WORLD+name])==sha and z.read(name)==ex[WORLD+name],'expanded terrain member changed')
    canonical_packs={Path(n).name:v for n,v in rt.items() if n.startswith('datapacks/') and n.endswith('.zip')}
    actual_packs={Path(n).name:v for n,v in ex.items() if n.startswith(WORLD+'datapacks/') and n.endswith('.zip')}
    need(len(canonical_packs)==18 and canonical_packs==actual_packs,'expanded current 18 authority payloads changed')
    need(rt['Trial-Verification.json']==ex['Canonical-Source-Verification.json'],'expanded source witness changed')
    level=ex[WORLD+'level.dat']; absolute=audit.audit(review,canonical,habitats,progression,geometry)
    need(absolute['allFixedTruthPreserved'] and absolute['status']=={'EXACT':1482} and absolute['fixedOccurrences']==1983,'current V1 absolute command truth changed')
    absraw=js(absolute)
    combined={'schema':'origins/expanded-geometry-current-regional-cook-review/1','expandedV1':EXPANDED,'geometry':V1,'currentCanonicalRuntime':current.CURRENT,'optionalReview':audit.REVIEW,
        'expandedCurrentPacks':{k:current.c.sha(v) for k,v in sorted(actual_packs.items())},'optionalReviewMembers':members,'optionalReviewPacksNotMounted':29,
        'sourceLevelDatSha256':current.c.sha(level),'sourceMetadataSha256':current.c.sha(rt['Trial-Verification.json']), 'regionsUnchanged':55,
        'absoluteAuditSha256':current.c.sha(absraw),'absoluteFixedOccurrences':1983,'absoluteUniqueBySource':1482,'unresolvedRelativeOccurrences':absolute['relativeOccurrences'],
        'originalExpandedZipUnchanged':True,'originalLevelDatUnchanged':True,'optionalArchiveKeptOutsideWorld':True,'runtimeActivated':False,'mountAuthorized':False,'nativePlayed':False,'visualApproval':False,
        'notAPlayableRelease':True}
    files={'SOURCE_REVIEW/ORIGINS-Expanded-Three-Realm-OFF.zip':expanded.read_bytes(),'OPTIONAL_REVIEW/current-regional-cook-29-OFF.zip':review_raw,
        'PROOFS/Canonical-Source-Verification.json':rt['Trial-Verification.json'],'PROOFS/All-29-Absolute-Block-Audit.json':absraw,
        'Combined-Review.json':js(combined), 'README.txt':b'OFF review archive only. Current 18-pack expanded source is opaque and unchanged. Separate 29-pack optional candidate is NOT mounted. Never extract one into the other or start a server.\n'}
    return bundle(files),combined

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('expanded','review','runtime','canonical','habitats','progression','geometry','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw,proof=build(*(getattr(a,k) for k in ('expanded','review','runtime','canonical','habitats','progression','geometry')))
    with a.out.open('xb') as fp:fp.write(raw)
    print(json.dumps({'archive':current.c.sha(raw),**proof},sort_keys=True))
