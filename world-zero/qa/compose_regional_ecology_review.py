"""Add two independent native dry regional habitat treatments to the nine-room review."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records
from rimefold_basin import zip_item

BASE='30a30fd05f54269ffa97a20359f6ec8fefc380124fc1ea907f519615adbcec74'
ANCESTOR='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
FRONTS={
 'charwake':('a48544e0c6ba8ba62c0f759a3b64f0a5a6c8c58116c860d4ba436cfc209e6b5c','region/r.-1.3.mca',87431),
 'stormbent':('fbe12f8c950751e062a43787d4010742e12bdb7c6aa696012fb805344ad59959','region/r.3.-3.mca',-35610),
}
def sha(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def verify(p,pin):need(sha(p.read_bytes())==pin,'Unexpected exact candidate '+p.name)
def compose(base,ancestor,fronts,out):
    verify(base,BASE);verify(ancestor,ANCESTOR)
    need(set(fronts)==set(FRONTS),'Wrong independent front set')
    with ZipFile(base) as b,ZipFile(ancestor) as old:
        m=json.loads(b.read('geometry-receipt.json'));regions=m['regions'];changed={};stats={}
        for k,(pin,n,delta) in FRONTS.items():
            verify(fronts[k],pin)
            with ZipFile(fronts[k]) as z:
                rm=json.loads(z.read('geometry-receipt.json'))['regions']
                need(set(rm)==set(regions),'Unexpected region inventory')
                need({p for p in regions if old.read(p)!=z.read(p)}=={n},'Unexpected nonlocal change')
                new=z.read(n)
            before=b.read(n)
            need(n not in changed and before==old.read(n),'Regional edit overlaps reviewed rooms')
            need(sha(new)==rm[n]['sha256'] and rm[n]['dry_blocks']-regions[n]['dry_blocks']==delta
                 and records(before).keys()==records(new).keys(),'Unexpected exact native delta')
            regions[n]=rm[n];changed[n]=new
            stats[k]={'archive':pin,'region':n,'newRegion':sha(new),'deltaDryVoxels':delta}
        m['dry_blocks']=sum(v['dry_blocks'] for v in regions.values())
        m['composition']={'parent':BASE,'regionalEcology':stats,'visualApproval':False,'runtimeVerified':False,'liquidActivated':False}
        with ZipFile(out,'x') as z:
            for n in sorted(regions):zip_item(z,n,changed[n] if n in changed else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF regional authored dry ecology and nine-dungeon identity review. Not a playable save.\n')
    return {'archive':sha(out.read_bytes()),'regions':len(regions),'unchangedRegions':len(regions)-len(changed),
            'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],'fronts':stats,'visualApproval':False,'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','ancestor','charwake','stormbent','out'):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.ancestor,{k:getattr(a,k) for k in FRONTS},a.out),indent=2,sort_keys=True))
