"""F004 combined map compatibility, proof only; never installs an admission host."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json
from verify_leegrass_final_meadow import PHYSICAL_CANDIDATE,raw_states,need
from leegrass_final_meadow import REGION,records,load,check

COMBINED='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
PARENT='9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b'
REGION_PIN='1ceb4123cdc3f199a30c55bcfb20c1f1124e36e42bdef57f86631d9e595ced37'
MOLTRES='region/r.-2.1.mca'
def digest(x):return sha256(x).hexdigest()
def verify(parent,physical,combined):
    need(tuple(digest(p.read_bytes()) for p in (parent,physical,combined))==(PARENT,PHYSICAL_CANDIDATE,COMBINED),'wrong independent exact archives')
    with ZipFile(parent) as a,ZipFile(physical) as b,ZipFile(combined) as c:
        old=json.loads(a.read('geometry-receipt.json'));one=json.loads(b.read('geometry-receipt.json'));two=json.loads(c.read('geometry-receipt.json'))
        need(old['regions'].keys()==one['regions'].keys()==two['regions'].keys(),'mixed native region inventory')
        need({r for r in one['regions'] if b.read(r)!=c.read(r)}=={MOLTRES},'unexpected change from F004 physical archive')
        local=b.read(REGION);need(local==c.read(REGION) and digest(local)==REGION_PIN,'mixed F004 native region')
        need(two['composition']['independentSources']['leegrass']['archive']==PHYSICAL_CANDIDATE,'missing exact composition lineage')
        before,after=records(a.read(REGION)),records(local);retained=0
        for i in after:
            if before.get(i)==after[i]:continue
            earlier=raw_states(before[i]) if i in before else {};later=raw_states(after[i])
            need(all(later.get(p)==v for p,v in earlier.items()),'old raw material/properties changed')
            retained+=len(earlier)
        ow,nw=load(before),load(after);add={p:v for p,v in nw.items() if p not in ow}
        need(all(nw.get(p)==v for p,v in ow.items()),'old F004 voxel altered')
        witness=check(ow,add,{p[::2] for p in add})
    return {'combined':COMBINED,'physicalLeaf':PHYSICAL_CANDIDATE,'physicalParent':PARENT,'region':REGION_PIN,'independentOnlyOtherRegionChanged':MOLTRES,'unchangedRegionBytesFromPhysicalLeaf':54,'retainedExactRawBlockStateEntries':retained,'nativeScopeIndependentApprovalRequired':True,'approvedHost':False,'installed':False,'nativePlayer':False,'visualApproval':False,'witness':witness}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','physical','combined'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
