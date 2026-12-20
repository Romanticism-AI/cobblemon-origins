"""Compose exact independent regional sanctuary architecture with current world."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records
from rimefold_basin import zip_item

BASE='0d34f8dfdb498e1dac276293070531994c6329c85c9865db61fbf52064844244'
ANCESTOR='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
SANCTUARIES={
 'emberwell':('89b6e9a4b8f1269ef3a7da8882e9e9d71bb57624c06d2129f147fd1efcc55a78','region/r.-2.1.mca',10726,6,2),
 'stormlee':('9eafb8c6e4a73593e2f8fb6739377f4fb5796d2d061954077be2a9d55925ae24','region/r.1.0.mca',7413,4,2),
 'stillwing':('5b24df9d15f2dfc98815f26eb8ee223570221df3861f6a2c38432c53f29233d1','region/r.-3.-1.mca',4767,2,8),
}
def sha(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def verify(p,pin):need(sha(p.read_bytes())==pin,'Unexpected exact candidate '+p.name)
def compose(base,ancestor,sanctuaries,out):
    verify(base,BASE);verify(ancestor,ANCESTOR)
    need(set(sanctuaries)==set(SANCTUARIES),'Wrong sanctuary set')
    with ZipFile(base) as b,ZipFile(ancestor) as old:
        m=json.loads(b.read('geometry-receipt.json'));regions=m['regions'];changed={};stats={}
        for k,(pin,n,delta,added,edited) in SANCTUARIES.items():
            verify(sanctuaries[k],pin)
            with ZipFile(sanctuaries[k]) as z:
                rm=json.loads(z.read('geometry-receipt.json'))['regions']
                need(set(rm)==set(regions),'Unexpected region inventory')
                need({p for p in regions if old.read(p)!=z.read(p)}=={n},'Unexpected nonsanctuary change')
                new=z.read(n)
            before=b.read(n)
            need(n not in changed and before==old.read(n),'Sanctuary edit overlaps current authored world')
            op,np=records(before),records(new)
            need(sha(new)==rm[n]['sha256'] and rm[n]['dry_blocks']-regions[n]['dry_blocks']==delta
                 and op.keys()<=np.keys() and len(np)-len(op)==added
                 and sum(op[i]!=np[i] for i in op)==edited and rm[n]['chunks']==len(np),'Unexpected exact native delta')
            regions[n]=rm[n];changed[n]=new
            stats[k]={'archive':pin,'region':n,'newRegion':sha(new),'deltaDryVoxels':delta,'addedChunks':added,'changedOldPackets':edited}
        m['dry_blocks']=sum(v['dry_blocks'] for v in regions.values())
        m['terrain_chunks']=sum(v['chunks'] for v in regions.values())
        m['composition']={'parent':BASE,'sanctuaries':stats,'visualApproval':False,'runtimeVerified':False,'respawnRelocated':False}
        with ZipFile(out,'x') as z:
            for n in sorted(regions):zip_item(z,n,changed[n] if n in changed else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF sanctuary architecture and authored native terrain review. Not a playable save.\n')
    return {'archive':sha(out.read_bytes()),'regions':len(regions),'unchangedRegions':len(regions)-len(changed),
            'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],'sanctuaries':stats,'visualApproval':False,'nativeClient':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','ancestor','out',*SANCTUARIES):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.ancestor,{k:getattr(a,k) for k in SANCTUARIES},a.out),indent=2,sort_keys=True))
