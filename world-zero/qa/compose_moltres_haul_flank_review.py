"""Join an independently proved, additive Moltres region to the late-moraine review."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='54cfb6834125548c5ce3dbebe56622b208dd87830b69e73d7e6e95eccd8088db'
LOCAL='519664886a81b8981f54f08bc3f0e3701846e9bab39a8719a3a7ca27f5345a8e'
REGION='region/r.-4.3.mca'
PARENT_REGION='1b568053526662505105c16072d03e0ae91d7f067c196aed263bab3a6c4e962f'
LOCAL_REGION='eeca005e66f6e4faa4bb9d5f420d8751be642c7852dc337c938bf84c7d2dbac6'

def compose(base,local,out):
    verify(base,BASE);verify(local,LOCAL)
    with ZipFile(base) as b,ZipFile(local) as l:
        m=json.loads(b.read('geometry-receipt.json'));rows=m['regions']
        need(sha(b.read(REGION))==PARENT_REGION and sha(l.read(REGION))==LOCAL_REGION,'Exact predecessor or review region changed')
        before,after=records(b.read(REGION)),records(l.read(REGION));need(before.keys()<=after.keys(),'old chunks removed')
        changed={i:p for i,p in after.items() if p!=before.get(i)}; added=0;newcols=set()
        for i,p in changed.items():
            cx,cz=-4*32+i%32,3*32+i//32
            def vox(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            old=vox(before[i]) if i in before else {};new=vox(p);need(all(new.get(k)==v for k,v in old.items()),'old material/geometry changed')
            a=new.keys()-old.keys();added+=len(a);newcols.update((cx*16+x,cz*16+z) for x,_,z in a)
        need(len(changed)==114 and len(after.keys()-before.keys())==101 and added==832462 and len(newcols)==23027,'exact additive counts changed')
        row=json.loads(l.read('geometry-receipt.json'))['regions'][REGION]
        need(row['sha256']==LOCAL_REGION and row['chunks']==rows[REGION]['chunks']+101 and row['dry_blocks']==rows[REGION]['dry_blocks']+added,'regional receipt mismatch')
        rows[REGION]=row;m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values());m['terrain_chunks']=sum(x['chunks'] for x in rows.values())
        proof={'parent':BASE,'local':LOCAL,'region':REGION,'changedPackets':len(changed),'newPackets':101,'newColumns':len(newcols),'addedDryVoxels':added,'oldMaterialChanges':0,'unchangedRegions':len(rows)-1,'runtimeVerified':False,'visualApproval':False}
        m['composition']=proof
        with ZipFile(out,'x') as z:
            for n in sorted(rows):zip_item(z,n,l.read(n) if n==REGION else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Moltres haul flank regional composition; no install, spawns, gameplay or visual approval.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','local','out'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.local,a.out),sort_keys=True,indent=2))
