"""Join the exact Emberwell Ashford Gate V4 review to the three broad landforms."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='b35815b39eed2a41007274a382e69c3d24564593a16a5cc728e91356d5d573cc'
LOCAL='e498f5cc16a3673165e6f74eba1f635a6d8b32db96f437421bf05dc883b2c3e6'
REGION='region/r.-2.1.mca'
PARENT_REGION='f1d8d013a0f95612394db40b9cd7c6ca535a02636f01851f8e486c312209da80'
LOCAL_REGION='aa06fe18b298504d4aabd978ddf9fe9c0747ad04aa2626afff55b34810c95d85'

def compose(base,local,out):
    verify(base,BASE);verify(local,LOCAL)
    with ZipFile(base) as b,ZipFile(local) as l:
        m=json.loads(b.read('geometry-receipt.json'));rows=m['regions']
        need(sha(b.read(REGION))==PARENT_REGION and sha(l.read(REGION))==LOCAL_REGION,'Exact predecessor or review region changed')
        before,after=records(b.read(REGION)),records(l.read(REGION));need(before.keys()<=after.keys(),'old chunks removed')
        changed={i:p for i,p in after.items() if p!=before.get(i)}; added=0;newcols=set();repaint=[]
        for i,p in changed.items():
            cx,cz=-2*32+i%32,32+i//32
            def vox(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            old=vox(before[i]) if i in before else {};new=vox(p);need(old.keys()<=new.keys(),'old native blocks removed')
            for k,v in old.items():
                if new[k]==v:continue
                x,y,z=k;world=(cx*16+x,y,cz*16+z);need(v=='minecraft:terracotta' and new[k] in {'minecraft:smooth_basalt','minecraft:tuff_bricks','minecraft:polished_tuff'} and 641<=world[2]<=668,'out-of-scope paving edit');repaint.append((world,new[k]))
            a=new.keys()-old.keys();added+=len(a);newcols.update((cx*16+x,cz*16+z) for x,_,z in a)
        need(len(changed)==19 and len(after.keys()-before.keys())==5 and added==26499 and len(repaint)==174,'exact additive counts changed')
        row=json.loads(l.read('geometry-receipt.json'))['regions'][REGION]
        need(row['sha256']==LOCAL_REGION and row['chunks']==rows[REGION]['chunks']+5 and row['dry_blocks']==rows[REGION]['dry_blocks']+added,'regional receipt mismatch')
        rows[REGION]=row;m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values());m['terrain_chunks']=sum(x['chunks'] for x in rows.values())
        proof={'parent':BASE,'local':LOCAL,'region':REGION,'changedPackets':len(changed),'newPackets':5,'newColumns':len(newcols),'addedDryVoxels':added,'oldMaterialChanges':174,'pavingEdits':sorted(repaint),'unchangedRegions':len(rows)-1,'runtimeVerified':False,'visualApproval':False}
        m['composition']=proof
        with ZipFile(out,'x') as z:
            for n in sorted(rows):zip_item(z,n,l.read(n) if n==REGION else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Emberwell Ashford Gate regional composition; no install, spawns, gameplay or visual approval.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','local','out'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.local,a.out),sort_keys=True,indent=2))
