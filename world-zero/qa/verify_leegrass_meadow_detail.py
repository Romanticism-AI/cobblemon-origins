"""Independent exact additive plant/canopy witness for Leegrass visual successor."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from collections import Counter
from zipfile import ZipFile
import json
from verify_leegrass_final_meadow import raw_states
from leegrass_final_meadow import REGION,HOME,records,load,model,walk,need
from verify_leegrass_combined_scope import COMBINED,REGION_PIN
CANDIDATE='b6cf3a43cfde35c5cdc5aa5519b376979ecd1a847ee4c3f74fba346649b3c8c2'
NEW_REGION='873ff31a55667a6ee8bddf30cc5fbb08a08f87e10dfbd397b72601ae1de86919'
def digest(v):return sha256(v).hexdigest()
def verify(source,candidate):
    need(digest(source.read_bytes())==COMBINED and digest(candidate.read_bytes())==CANDIDATE,'wrong exact visual scope')
    with ZipFile(source) as a,ZipFile(candidate) as b:
        one=json.loads(a.read('geometry-receipt.json'));two=json.loads(b.read('geometry-receipt.json'))
        need(one['regions'].keys()==two['regions'].keys(),'region set changed')
        need({r for r in one['regions'] if a.read(r)!=b.read(r)}=={REGION},'unrelated region changed')
        previous,new=a.read(REGION),b.read(REGION)
        need((digest(previous),digest(new))==(REGION_PIN,NEW_REGION),'wrong region')
        before,after=records(previous),records(new)
        need(before.keys()==after.keys(),'unexpected chunk creation/removal')
        changes=Counter();retained=0
        for i in before:
            if before[i]==after[i]:continue
            x,y=raw_states(before[i]),raw_states(after[i])
            need(all(y.get(p)==v for p,v in x.items()),'raw previous native state changed')
            retained+=len(x)
            changes.update(v['Name'] for p,v in y.items() if p not in x)
        need(changes=={'minecraft:short_grass':61,'minecraft:fern':48,'minecraft:spruce_leaves':39},'unexpected detail inventory')
        ow,og=model(load(before));nw,ng=model(load(after))
        _,before_d=walk(ow,og,HOME);_,after_d=walk(nw,ng,HOME)
        need(all(after_d.get(p)==d for p,d in before_d.items()) and len(before_d)==12048,'previous exact dry stance distance changed')
    return dict(source=COMBINED,candidate=CANDIDATE,region=NEW_REGION,retainedRawStateEntries=retained,unrelatedRegionBytes=54,addedNativeBlocks=sum(changes.values()),details=dict(changes),existingLocalDistancesPreserved=len(before_d),visualApproval=False,installed=False,liveNativePlayer=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('source','candidate'):p.add_argument(n,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),indent=2))
