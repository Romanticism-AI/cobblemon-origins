"""Add exact separately verified Cindervein Scree; never enable a spawn."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='5c039fc6fd77101c0eea152ae5f4c1d81a2143090848a26832335ece18df70a1'
LOCAL='f0d45d30351411f4fc07d7cab3261c2954eeb69ba343b80eca8bb48be0eaf66f'
REGION='region/r.-3.4.mca'
PARENT_REGION='252c2180c28da9094141aa5532645bf9739597f50422775004465f57c42bbb27'
def compose(base,local,out):
    verify(base,BASE);verify(local,LOCAL)
    with ZipFile(base) as b,ZipFile(local) as l:
        m=json.loads(b.read('geometry-receipt.json')); rows=m['regions']
        need(sha(b.read(REGION))==PARENT_REGION,'Cindervein common region differs')
        before,after=records(b.read(REGION)),records(l.read(REGION))
        need(before.keys()<=after.keys(),'Missing original packet')
        changed={i:v for i,v in after.items() if before.get(i)!=v}
        need(len(changed)==11 and len(after)-len(before)==5,'Wrong local changed chunk count')
        delta=0
        for i,p in changed.items():
            cx,cz=-3*32+i%32,4*32+i//32
            def vox(packet):
                return {} if packet is None else parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            old,new=vox(before.get(i)),vox(p)
            need(all(new.get(k)==v for k,v in old.items()),'Old voxel altered')
            delta+=len(new)-len(old)
        need(delta==26482,'Wrong measured delta')
        row=json.loads(l.read('geometry-receipt.json'))['regions'][REGION]
        need(row['sha256']==sha(l.read(REGION)) and row['chunks']==rows[REGION]['chunks']+5 and row['dry_blocks']==rows[REGION]['dry_blocks']+delta,'Wrong local metadata')
        rows[REGION]=row
        m['terrain_chunks']=sum(x['chunks'] for x in rows.values())
        m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values())
        proof={'parent':BASE,'local':LOCAL,'region':REGION,'changedPackets':len(changed),'newChunks':5,'addedDryVoxels':delta,'unchangedRegions':len(rows)-1,'visualApproval':False,'runtimeVerified':False}
        m['composition']=proof
        with ZipFile(out,'x') as z:
            for n in sorted(rows):zip_item(z,n,l.read(n) if n==REGION else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Cindervein authoring and combined terrain proposal; no spawn or play.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','local','out'):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.local,a.out),sort_keys=True,indent=2))
