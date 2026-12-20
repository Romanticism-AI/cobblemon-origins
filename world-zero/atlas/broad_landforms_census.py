"""Exact changed-region surface ownership census, independent of rendered colors."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'qa'),str(ROOT/'continental'),str(ROOT/'platform')]
from realm_access_atlas import surface,REGION,verify,MASK
from realm_footprint import bounded_read,owners
from progression_habitat_review_atlas import PIN,COUNTS
NEW='b35815b39eed2a41007274a382e69c3d24564593a16a5cc728e91356d5d573cc'

def counts_for(raw,name,cells):
    rx,rz=map(int,REGION.fullmatch(name).groups());top=surface(raw,rx,rz);cnt=Counter()
    for x,z in top:
        realm=next((k for k,mask in cells.get((x//16+rx*32,z//16+rz*32),{}).items() if mask[z%16]&(1<<(x%16))), 'neutral')
        cnt[realm]+=1
    return cnt

def run(old,new,mask):
    for p,h in ((old,PIN),(new,NEW),(mask,MASK)):verify(p,h)
    ownership,_=owners(bounded_read(mask));counts=Counter(COUNTS);changes={}
    with ZipFile(old) as a,ZipFile(new) as b:
        ar=json.loads(a.read('geometry-receipt.json'))['regions'];br=json.loads(b.read('geometry-receipt.json'))['regions'];assert set(ar)==set(br)
        for n in sorted(ar):
            if ar[n]['sha256']==br[n]['sha256']:continue
            before,after=counts_for(a.read(n),n,ownership),counts_for(b.read(n),n,ownership);counts.subtract(before);counts.update(after);changes[n]={'before':dict(before),'after':dict(after)}
    return {'candidate':NEW,'previous':PIN,'nativeColumns':dict(counts),'changedRegions':changes,'runtimeVerified':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('old','new','mask'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(run(a.old,a.new,a.mask),indent=2,sort_keys=True))
