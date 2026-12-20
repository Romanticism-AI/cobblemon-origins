"""Join independently authored three-realm and late Articuno review lineages, OFF."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='6e4b95e05a9128c94ae73047de48ccbcd64145808b2ade06f056a71788224eca'
LOCAL='12b69618360203bbffae7d835817f480b6c86189d862a052bcf09bfd39602aee'
REGION='region/r.-2.-5.mca'
PARENT_REGION='f79aa3817abaaa49bb18ee9784939cc1c46bb35143b281794b5f9be64da3c7c3'
def compose(base,local,out):
    verify(base,BASE);verify(local,LOCAL)
    with ZipFile(base) as b,ZipFile(local) as l:
        m=json.loads(b.read('geometry-receipt.json'));rows=m['regions']
        need(sha(b.read(REGION))==PARENT_REGION,'Rimeveil common region differs')
        before,after=records(b.read(REGION)),records(l.read(REGION))
        need(before.keys()<=after.keys(),'Missing original packet')
        changed={i:v for i,v in after.items() if before.get(i)!=v}
        need(len(changed)==7 and len(after)-len(before)==0,'Wrong signed chunk delta')
        delta=0
        for i,p in changed.items():
            cx,cz=-2*32+i%32,-5*32+i//32
            def vox(packet):
                return {} if packet is None else parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            old,new=vox(before.get(i)),vox(p)
            need(all(new.get(k)==v for k,v in old.items()),'Pre-existing voxel altered')
            delta+=len(new)-len(old)
        need(delta==15332,'Wrong additive voxel delta')
        row=json.loads(l.read('geometry-receipt.json'))['regions'][REGION]
        need(row['sha256']==sha(l.read(REGION)) and row['chunks']==rows[REGION]['chunks']+0 and row['dry_blocks']==rows[REGION]['dry_blocks']+delta,'Bad local receipt metadata')
        rows[REGION]=row
        m['terrain_chunks']=sum(x['chunks'] for x in rows.values());m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values())
        proof={'parent':BASE,'local':LOCAL,'region':REGION,'changedPackets':len(changed),'newChunks':0,'addedDryVoxels':delta,'unchangedRegions':len(rows)-1,'visualApproval':False,'runtimeVerified':False}
        m['composition']=proof
        with ZipFile(out,'x') as z:
            for n in sorted(rows):zip_item(z,n,l.read(n) if n==REGION else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF optional authored review terrain only; no capture, spawns, reward or play.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','local','out'):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.local,a.out),indent=2,sort_keys=True))
