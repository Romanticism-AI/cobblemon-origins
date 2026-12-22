"""Exact, geometry-only recovery from retained V3 bytes plus canonical source.
Does NOT reconstruct runtime packs, a V1 gameplay proof, or a staged save.
"""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json, sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','continental','qa','platform')]
import author_cinder_nook_v3 as v3
import author_regional_cook_footprints as f
import author_cinder_nook_footprint as n
from verify_regional_cook_footprint_routes import NOOK

EXPECTED='9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b'
def digest(b):return sha256(b).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)

def recover(base,out):
    raw=base.read_bytes()
    need(digest(raw)==v3.V3,'exact retained V3 terrain archive required')
    meta,regions=v3.unpack(raw);patches=defaultdict(dict);seen=set()
    for realm,area in f.expansion.AREAS.items():
        old=f.read_area(raw,area,False)
        for site in (s for s in v3.SITES if s.realm==realm):
            expected=f.expansion.expected(site);foot=f.expansion.footprint(site)
            need(all(old.get(p,'air')==m for p,m in expected.items()) and not old.keys()&foot.keys(),'exact site footing changed')
            need(site.key not in seen,'duplicate source site');seen.add(site.key)
            for p,m in foot.items():
                rn=f'region/r.{p[0]//512}.{p[2]//512}.mca'
                need(p not in patches[rn],'overlapping footprint');patches[rn][p]=m
    need(len(seen)==7 and sum(map(len,patches.values()))==14,'wrong canonical site census')
    need(v3.CAVE not in patches,'Cook footprints altered V3 cave')
    updated={};witnesses=[]
    for rn,patch in patches.items():
        revised,witness=f.rewrite(regions[rn],patch);updated[rn]=revised;witnesses.extend(witness)
        meta['regions'][rn]={**meta['regions'][rn],'dry_blocks':meta['regions'][rn]['dry_blocks']+len(patch),'sha256':digest(revised)}
    need(len(witnesses)==7,'wrong changed native packet count')
    # Preserve the exact historical composition metadata solely to reproduce the
    # independently pinned geometry archive. No runtime or prior V1 receipt is
    # regenerated or newly verified by this recovery.
    meta['dry_blocks']+=14
    meta['composition']={'parentV3':v3.V3,'priorApprovedV1Geometry':NOOK,'priorV1GlobalRouteProof':v3.V1_GLOBAL,
        'sourceReview':n.REVIEW,'directNativeEncoding':True,'resourceRegionsDisjointFromV3Cave':True,'addedDryBlocks':14,
        'oldOccupiedBlocksChanged':0,'nativeRuntimeVerified':False,'visualApproval':False}
    with ZipFile(out,'x') as z:
        def write(k,v):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
        for name,old in sorted(regions.items()):write(name,updated.get(name,old))
        write('geometry-receipt.json',json.dumps(meta,sort_keys=True).encode())
        write('README.txt',b'OFF direct V3 + seven Cinder Nook Cook footprint geometry. V3 visual HOLD, no runtime or authority.')
    need(digest(out.read_bytes())==EXPECTED,'recovered archive differs from independently recorded historical hash')
    proof={'schema':'origins/geometry-only-v3-recovery/1','source':v3.V3,'archive':EXPECTED,'newAddedCells':14,
           'changedPackets':witnesses,'exactHistoricalGeometry':True,'runtimePacksRecovered':False,'nativeClient':False,'runtimeActivated':False}
    return proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','out'):p.add_argument(k,type=Path)
    print(json.dumps(recover(**vars(p.parse_args())),sort_keys=True,indent=2))
