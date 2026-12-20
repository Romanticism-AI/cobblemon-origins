"""Join the additive Zapdos prefreight East Shoulder to the late-moraine/haul review."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='89fe1507fb4d107a55329985e7b7c6ca72f92310b151e06970981a09607a39f5'
LOCAL='71866b72566089e4e890e3b63f3cbeeb0ea54ad8f7ba993329b2978c528e7d98'
REGION='region/r.2.0.mca'
PARENT_REGION='1720f2ee1037248a58862fe2beb3f8ce3a7768ff23bb58d8d381942d9dafe8b6'
LOCAL_REGION='10f9820f04d20b55f9486e926d0cf0b218e388197af33fce29365808825b6d08'

def compose(base,local,out):
    verify(base,BASE);verify(local,LOCAL)
    with ZipFile(base) as b,ZipFile(local) as l:
        m=json.loads(b.read('geometry-receipt.json'));rows=m['regions']
        need(sha(b.read(REGION))==PARENT_REGION and sha(l.read(REGION))==LOCAL_REGION,'Exact predecessor or review region changed')
        before,after=records(b.read(REGION)),records(l.read(REGION));need(before.keys()<=after.keys(),'old chunks removed')
        changed={i:p for i,p in after.items() if p!=before.get(i)}; added=0;newcols=set()
        for i,p in changed.items():
            cx,cz=2*32+i%32,i//32
            def vox(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            old=vox(before[i]) if i in before else {};new=vox(p);need(all(new.get(k)==v for k,v in old.items()),'old material/geometry changed')
            a=new.keys()-old.keys();added+=len(a);newcols.update((cx*16+x,cz*16+z) for x,_,z in a)
        need(len(changed)==19 and len(after.keys()-before.keys())==12 and added==40341 and len(newcols)==2367,'exact additive counts changed')
        row=json.loads(l.read('geometry-receipt.json'))['regions'][REGION]
        need(row['sha256']==LOCAL_REGION and row['chunks']==rows[REGION]['chunks']+12 and row['dry_blocks']==rows[REGION]['dry_blocks']+added,'regional receipt mismatch')
        rows[REGION]=row;m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values());m['terrain_chunks']=sum(x['chunks'] for x in rows.values())
        proof={'parent':BASE,'local':LOCAL,'region':REGION,'changedPackets':len(changed),'newPackets':12,'newColumns':len(newcols),'addedDryVoxels':added,'oldMaterialChanges':0,'unchangedRegions':len(rows)-1,'runtimeVerified':False,'visualApproval':False}
        m['composition']=proof
        with ZipFile(out,'x') as z:
            for n in sorted(rows):zip_item(z,n,l.read(n) if n==REGION else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Zapdos East Shoulder regional composition; no install, spawns, gameplay or visual approval.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','local','out'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.local,a.out),sort_keys=True,indent=2))
