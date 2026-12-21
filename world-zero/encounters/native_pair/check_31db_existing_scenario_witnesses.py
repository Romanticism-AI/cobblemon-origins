"""Explicit later map comparison only. Never add 31db to approved map scopes."""
from argparse import ArgumentParser
from functools import lru_cache
import json, re,sys
from pathlib import Path
from zipfile import ZipFile
from verify_guardian_multi_full_map import MAPS,sha,need
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk
BASE=MAPS['V3-PHYSICAL-STARTERS']
LATER='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
REGION=re.compile(r'region/r\.-?\d+\.-?\d+\.mca')
PINS={
 'guardian_multi_arenas-full-v3-physical-starters.json':'c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be',
 'reedglass-optional-pair-02c.json':'0e0cf510df76b1b21aaa8345e6b28f29e8e19e18c5493a15440c63149e1ad907',
 'reedglass-canonical-solo-02c.json':'9f0776ea64c6d14f9237a7126ff4c5a960b17e99d61cd0837b9c279d758542c8',
}
def compare(base,later):
    need(sha(base.read_bytes())==BASE and sha(later.read_bytes())==LATER,'exact independent original/later archives required')
    root=Path(__file__).parent;rows=[]
    for filename,digest in PINS.items():
        raw=(root/filename).read_bytes();need(sha(raw)==digest,'original manifest changed')
        p=json.loads(raw)
        if 'rows' in p:rows.extend((filename,r['site'],r['region'],r['regionSha256'],r['witnesses']) for r in p['rows'])
        else:rows.append((filename,'reedglass-optional' if 'optional' in filename else 'reedglass-solo','r.2.1.mca',p['regionSha256'],p['witnesses']))
    def names(z):
        n=z.namelist();need(len(n)==len(set(n)),'ambiguous archive')
        return sorted(f for f in n if REGION.fullmatch(f))
    result=[]
    with ZipFile(base) as a,ZipFile(later) as b:
        old=names(a);new=names(b)
        need(old==new and len(old)==55,'region inventory differs')
        old_h={n:sha(a.read(n)) for n in old};new_h={n:sha(b.read(n)) for n in new}
        changes=[dict(region=n,prior=old_h[n],later=new_h[n]) for n in old if old_h[n]!=new_h[n]]
        @lru_cache(None)
        def region(z,name):return records(z.read('region/'+name))
        @lru_cache(None)
        def chunk(z,name,cx,cz):
            p=region(z,name).get(chunk_key(cx,cz));return parse_chunk(payload(p),cx,cz) if p else None
        def read(z,name,x,y,zz):
            c=chunk(z,name,x//16,zz//16);return None if c is None else c.get((x%16,y,zz%16),'minecraft:air')
        for file,site,name,pin,witnesses in rows:
            ref='region/'+name;need(old_h[ref]==pin,'old manifest region pin mismatch')
            seen=set();diff=[]
            for x,y,z,expected in witnesses:
                at=(x,y,z);need(at not in seen,'duplicate witness');seen.add(at)
                need(read(a,name,x,y,z)==expected,'old native witness mismatch')
                observed=read(b,name,x,y,z)
                if expected!=observed:diff.append(dict(at=at,prior=expected,later=observed))
            result.append(dict(file=file,site=site,region=name,priorRegionSha256=old_h[ref],laterRegionSha256=new_h[ref],
                               regionBytesIdentical=old_h[ref]==new_h[ref],total=len(witnesses),unchanged=len(witnesses)-len(diff),differences=diff))
    inventory=lambda table:sha(''.join(f'{n}:{h}\n' for n,h in sorted(table.items())).encode())
    return dict(schema='origins/independent-31db-existing-guardian-witness-comparison/1',priorMapSha256=BASE,laterMapSha256=LATER,
                originalManifestSha256=PINS,priorRegionInventory=inventory(old_h),laterRegionInventory=inventory(new_h),
                regionCount=len(old),changedRegions=changes,sites=result,explicitSeparateApprovalRequired=True,
                repinned=False,activation=False,approval=False,nativeRuntime=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','later','out'):p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args();raw=json.dumps(compare(a.base,a.later),sort_keys=True,separators=(',',':')).encode()+b'\n'
    with a.out.open('xb') as f:f.write(raw)
    print(sha(raw))
