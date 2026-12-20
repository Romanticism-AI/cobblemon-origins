"""Compose one regional moraine and verified six-voxel procedural needle refacing."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='081ecea5386d0ee567f9dd7e6e6cb11d0d754ea054b1c71c8af03b9cb02a64b0'
LOCAL='ca2f70ce0eb2a47adc2441f716a39ac334772eb8be68bf03cde570369472d464'
REGION='region/r.-2.-5.mca'
PARENT_REGION='961e74672df4b3a5354e4441ec12b9ecc36d2d331fc4b39582055f7ccc011c28'
REMOVE={(-944,y,-2452) for y in range(158,164)}
def compose(base,local,out):
    verify(base,BASE);verify(local,LOCAL)
    with ZipFile(base) as b,ZipFile(local) as l:
        m=json.loads(b.read('geometry-receipt.json'));rows=m['regions']
        need(sha(b.read(REGION))==PARENT_REGION,'Wrong exact V2 predecessor')
        before,after=records(b.read(REGION)),records(l.read(REGION))
        need(before.keys()==after.keys(),'Changed authored chunk count')
        changed={i:p for i,p in after.items() if p!=before[i]};added=0;removed=set()
        for i,p in changed.items():
            cx,cz=-2*32+i%32,-5*32+i//32
            def vox(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            old,new=vox(before[i]),vox(p)
            need(all(new[k]==v for k,v in old.items() if k in new),'Unexpected material change')
            added+=len(new.keys()-old.keys())
            removed.update((cx*16+x,y,cz*16+z) for x,y,z in old.keys()-new.keys())
        need(added==12685 and removed==REMOVE,'Wrong exact additive/refacing sets')
        row=json.loads(l.read('geometry-receipt.json'))['regions'][REGION]
        need(row['sha256']==sha(l.read(REGION)) and row['chunks']==rows[REGION]['chunks'] and row['dry_blocks']==rows[REGION]['dry_blocks']+added-len(removed),'Bad exact regional receipt')
        rows[REGION]=row;m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values())
        proof={'parent':BASE,'local':LOCAL,'region':REGION,'changedPackets':len(changed),'addedDryVoxels':added,'removedProceduralPillarVoxels':sorted(removed),'oldMaterialChanges':0,'unchangedRegions':len(rows)-1,'runtimeVerified':False,'visualApproval':False}
        m['composition']=proof
        with ZipFile(out,'x') as z:
            for n in sorted(rows):zip_item(z,n,l.read(n) if n==REGION else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF late-moraine correction, no install, spawns, gameplay or visual approval.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','local','out'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.local,a.out),sort_keys=True,indent=2))
