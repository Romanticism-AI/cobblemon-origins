"""Join exact isolated late Articuno review regions into latest three-realms candidate."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='67f3544f3a513d20c4327003d46a7d7f1bc37ce93d986055897421634106a199'
SITES={
 'rimeveil':('region/r.-2.-5.mca','1bb38e1d119c454d5f47fee1aa963a25949227f949b75059cf3f47525b4ef4e2','38ef4ff184fe9165367cae359613b63431d670e1a036bef94deb5459318a0712',5,6598),
 'needlewind':('region/r.-3.-4.mca','c8fb7c1ae200e303215b26d352859fadde60e80d2c36f354e58bfd0e1a272c70','a8911937a8705db989511df42354720718a5a126b6f62b94db13716e94e80a1b',8,14335),
}
def compose(base,inputs,out):
    verify(base,BASE);need(set(inputs)==set(SITES),'wrong exact study set')
    with ZipFile(base) as b:
        m=json.loads(b.read('geometry-receipt.json'));rows=m['regions'];replace={};details={}
        for name,(region,prior,pin,n,expected_delta) in SITES.items():
            path=inputs[name];verify(path,pin)
            with ZipFile(path) as local:
                need(sha(b.read(region))==prior,'Unexpected old active region '+region)
                new_region=local.read(region)
                before,after=records(b.read(region)),records(new_region)
                need(before.keys()==after.keys(),'Unexpected local chunk inventory')
                changed={i:p for i,p in after.items() if p!=before[i]}
                need(len(changed)==n,'Unexpected exact native packet changes')
                rx,rz=map(int,region.removesuffix('.mca').split('.')[1:]);delta=0
                for i,p in changed.items():
                    cx,cz=rx*32+i%32,rz*32+i//32
                    def vox(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
                    old,new=vox(before[i]),vox(p)
                    need(all(new.get(k)==v for k,v in old.items()),'Original voxels must not be altered')
                    delta+=len(new)-len(old)
                need(delta==expected_delta,'Unexpected exact voxel delta')
                row=json.loads(local.read('geometry-receipt.json'))['regions'][region]
                need(row['sha256']==sha(new_region) and row['chunks']==rows[region]['chunks'] and row['dry_blocks']==rows[region]['dry_blocks']+delta,'Incorrect receipt')
                rows[region]=row;replace[region]=new_region
                details[name]={'region':region,'proposalArchive':pin,'changedPackets':n,'addedDryVoxels':delta}
        m['terrain_chunks']=sum(x['chunks'] for x in rows.values());m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values())
        proof={'parent':BASE,'studies':details,'unchangedRegions':len(rows)-len(replace),'visualApproval':False,'runtimeVerified':False}
        m['composition']=proof
        with ZipFile(out,'x') as z:
            for name in sorted(rows):zip_item(z,name,replace[name] if name in replace else b.read(name))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF late Articuno geometry proposals only; no spawn, progression, inventory or activation.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','rimeveil','needlewind','out'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,{'rimeveil':a.rimeveil,'needlewind':a.needlewind},a.out),sort_keys=True,indent=2))
