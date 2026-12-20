"""Join three independent additive alternative regional reviews, no stacking of V2."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from contextlib import ExitStack
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='54cfb6834125548c5ce3dbebe56622b208dd87830b69e73d7e6e95eccd8088db'
ROWS=(
 ('articuno','region/r.-4.-2.mca','02c4dae8c7c5369eb00473f6557cc2ab56554ad21cc3c31b850d0e50d07dd501','3c4232c6556f35e41096f9fed4dac397efaa8cff067be8719dc7c179a52e2bd0','37dde62f1217a18816bf463431ffadda3326c699cbdbb3da1a14cd37e23c96e2',81,64,564020,15586),
 ('zapdos','region/r.2.0.mca','12a3750e30b377da0dcc38a97882be945ba39a4bb66ef6d1084ccaa295e970e4','1720f2ee1037248a58862fe2beb3f8ce3a7768ff23bb58d8d381942d9dafe8b6','3c9256cee7c9b37db28e98d88ef6196abb59f7b35d2f8343575a05679a2ddc7d',19,12,40681,2367),
 ('moltres','region/r.-4.3.mca','3d43e7a216732195001bbc76427f4fc8b0b8af012576aac1188a7f606e11a1e9','1b568053526662505105c16072d03e0ae91d7f067c196aed263bab3a6c4e962f','899679890e991ec85bad44f6e86c5a41417a6bf95cbfec12fde0a8df8efa19cb',114,101,846156,23027),
)

def compose(base,articuno,zapdos,moltres,out):
 verify(base,BASE);locals=(articuno,zapdos,moltres)
 with ExitStack() as scope:
    b=scope.enter_context(ZipFile(base));m=json.loads(b.read('geometry-receipt.json'));rows=m['regions'];replacements={};reviews={}
    for archive,(realm,name,pin,prior,result,count,new_count,expected,columns) in zip(locals,ROWS):
        verify(archive,pin);l=scope.enter_context(ZipFile(archive));replacements[name]=l.read(name)
        need(sha(b.read(name))==prior and sha(replacements[name])==result,'exact realm predecessor mismatch')
        before,after=records(b.read(name)),records(replacements[name]);need(before.keys()<=after.keys(),'old chunks removed')
        changed={i:p for i,p in after.items() if p!=before.get(i)};added=0;newcols=set();rx,rz=map(int,name.split('.')[1:3])
        for i,p in changed.items():
            cx,cz=rx*32+i%32,rz*32+i//32
            def vox(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            old=vox(before[i]) if i in before else {};new=vox(p);need(all(new.get(k)==v for k,v in old.items()),'old geometry/material removed')
            a=new.keys()-old.keys();added+=len(a);newcols.update((cx*16+x,cz*16+z) for x,_,z in a)
        need(len(changed)==count and len(after.keys()-before.keys())==new_count and added==expected,'exact additive packet/voxel counts changed')
        # Rooted foliage is allowed to extend above the old footprint, but each
        # candidate's authored ground footprint is separately verified by its builder.
        need(len(newcols)>=columns,'native addition has fewer columns than authored ground')
        row=json.loads(l.read('geometry-receipt.json'))['regions'][name];need(row['sha256']==result and row['chunks']==rows[name]['chunks']+new_count and row['dry_blocks']==rows[name]['dry_blocks']+added,'regional receipt mismatch');rows[name]=row
        reviews[realm]={'source':pin,'region':name,'regionSha256':result,'newGroundColumns':columns,'allAddedVoxelColumns':len(newcols),'addedVoxels':added,'changedPackets':count,'newPackets':new_count,'oldMaterialChanges':0}
    m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values());m['terrain_chunks']=sum(x['chunks'] for x in rows.values());proof={'parent':BASE,'realms':reviews,'unchangedRegions':len(rows)-3,'runtimeVerified':False,'visualApproval':False};m['composition']=proof
    with ZipFile(out,'x') as z:
        for n in sorted(rows):zip_item(z,n,replacements[n] if n in replacements else b.read(n))
        zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
        zip_item(z,'README.txt',b'OFF three broad landform alternatives, no install, spawns, gameplay or visual approval.\n')
 return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('base','articuno','zapdos','moltres','out'):p.add_argument(n,type=Path)
 a=p.parse_args();print(json.dumps(compose(a.base,a.articuno,a.zapdos,a.moltres,a.out),sort_keys=True,indent=2))
