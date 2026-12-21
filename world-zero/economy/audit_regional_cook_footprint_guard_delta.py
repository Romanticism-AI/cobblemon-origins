"""Classify exactly intended planted-site block-condition state changes."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile
import json
import author_regional_cook_footprints as f
import audit_current_regional_cook_geometry as a
from verify_regional_cook_footprint_routes import CANDIDATE,SAFE,NOOK,V3_NOOK


def audit(review,base,candidate):
    pin=a.native.digest(candidate);base_pin=a.native.digest(base);f.need((base_pin==f.V1 and pin in (CANDIDATE,SAFE,NOOK)) or (base_pin==a.V3 and pin==V3_NOOK),'exact matched unplanted and planted geometry required')
    catalog=(tuple(f.expansion.ORIGINALS.values())+f.expansion.RELOCATED_SITES) if pin in (NOOK,V3_NOOK) else f.SITES
    expected={pt:m for s in catalog if pin!=SAFE or s.key in f.SAFE_KEYS for pt,m in f.expansion.footprint(s).items()};n=len(expected);f.need(n==(12 if pin==SAFE else 14),'wrong site count')
    fixed,relative,_=a.extract(review.read_bytes(),relocated=pin in (NOOK,V3_NOOK));changes=[];counts=Counter()
    with ZipFile(base) as old,ZipFile(candidate) as new:
        source=a.native.reader(old);names=set(new.namelist())
        @lru_cache(maxsize=4)
        def region(name):return f.records(new.read(name)) if name in names else None
        @lru_cache(maxsize=48)
        def chunk(cx,cz):
            r=region(f'region/r.{cx//32}.{cz//32}.mca');q=None if r is None else r.get(f.chunk_key(cx,cz))
            return None if q is None else f.decode(f.payload(q),cx,cz,cooked=True)
        def target(pos):
            x,y,z=pos;c=chunk(x//16,z//16);return None if c is None else c.get((x%16,y,z%16),'minecraft:air')
        for (src,kind,pos,block),refs in sorted(fixed.items()):
            x,y=source(pos),target(pos);u,v=a.truth(kind,block,x),a.truth(kind,block,y)
            if x!=y:
                f.need(pos in expected and x=='minecraft:air' and y=='minecraft:'+expected[pos] and u!=v,'unintended geometry predicate delta')
                f.need(all(any(s in r for s in ('ORIGINS-Rushwater-Siltbud-Cook','ORIGINS-Ember-Scrape-Sootcap-Cook','ORIGINS-Regional-Cook-Expansion')) for r in refs),'non-Cook predicate altered')
                changes.append(dict(at=pos,source=x,target=y,expected=block,kind=kind,sourceTruth=u,targetTruth=v,refs=refs));counts['intentional']+=1
            else:
                f.need(x is not None and u==v,'unknown or altered unrelated material');counts['exact']+=1
    f.need(counts=={'exact':1482-3*n,'intentional':3*n} and sum(len(c['refs']) for c in changes)==4*n and len({c['at'] for c in changes})==n,'wrong authored condition delta')
    return {'schema':'origins/regional-cook-footprint-intended-guard-delta/1','source':base_pin,'target':pin,'sourceReview':a.NOOK_REVIEW if pin in (NOOK,V3_NOOK) else a.REVIEW,'status':dict(counts),'fixedOccurrences':1983,'changedOccurrences':4*n,'changedTruths':dict(Counter(f'{x["sourceTruth"]}->{x["targetTruth"]}' for x in changes)),'residentResourceCells':n,'unrelatedConditionsAltered':0,'changes':changes,'unchangedRelativeUnverified':len(relative),'runtimeActivated':False,'nativePlayersObserved':False,'mountAuthorized':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('review','base','candidate','out'):p.add_argument(k,type=Path)
    r=p.parse_args();proof=audit(r.review,r.base,r.candidate)
    with r.out.open('x') as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
    print(json.dumps({k:v for k,v in proof.items() if k!='changes'},sort_keys=True))
