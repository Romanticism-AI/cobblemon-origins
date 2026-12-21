"""Join the exact Iceglass Relay entrance without touching Needlewind packet IDs."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk
BASE='5c6ecc949c801fbf3c6b3128d045a777fdd5ae56ba973d842994384f38fe51c1'
LOCAL='ab7930ccafb43beb8a97ea5236de6d4124c3c8eb624d327bc426fc4242dfb57a'
REGION='region/r.-3.-4.mca'
PARENT_REGION='8d3e495efcf75941212aa1a4a3b0b6cdaf4d97fc3a7fe7cd6d50cacf108f79ff'
LOCAL_REGION='81bd588e0e73ece89676d51583045db8c8a8e06ebd961ab6c4e9234f8b0f2327'
EXPECTED='bdadaf55ef4df4ccda0394f892fd7f2b82d9dbc2249dd99318164fbd741c1a6c'
CHANGED={197,198,199,227,228,229,230,231,232,258,259,260,261,262,263,264,293,294,295,296}
NEEDLEWIND={67,68,99,100,101,132,133,165}

def compare_regions(old_region,new_region):
    before,after=records(old_region),records(new_region)
    need(before.keys()==after.keys(),'old chunks removed or unreviewed chunks added')
    need(NEEDLEWIND<=before.keys(),'Needlewind predecessor packets missing')
    need(old_region[4096:8192]==new_region[4096:8192],'changed region timestamp table')
    changed={i:p for i,p in after.items() if p!=before[i]}
    need(not set(changed)&NEEDLEWIND,'Needlewind packet changed')
    need(set(changed)==CHANGED,'unexpected changed native packet IDs')
    added=0;newcols=set()
    for i,p in changed.items():
        cx,cz=-3*32+i%32,-4*32+i//32
        def vox(packet):
            return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
        old,new=vox(before[i]),vox(p)
        need(all(new.get(k)==v for k,v in old.items()),'old material/geometry changed')
        a=new.keys()-old.keys();added+=len(a);newcols.update((cx*16+x,cz*16+z) for x,_,z in a)
    need((added,len(newcols))==(30752,1575),'exact additive counts changed')
    return len(changed),added,len(newcols)

def compose(base,local,out):
    verify(base,BASE);verify(local,LOCAL)
    with ZipFile(base) as b,ZipFile(local) as l:
        m=json.loads(b.read('geometry-receipt.json'));rows=m['regions']
        need(sha(b.read(REGION))==PARENT_REGION and sha(l.read(REGION))==LOCAL_REGION,'Exact predecessor or review region changed')
        changed,added,newcols=compare_regions(b.read(REGION),l.read(REGION))
        row=json.loads(l.read('geometry-receipt.json'))['regions'][REGION]
        need(row['sha256']==LOCAL_REGION and row['chunks']==rows[REGION]['chunks'] and row['dry_blocks']==rows[REGION]['dry_blocks']+added,'regional receipt mismatch')
        rows[REGION]=row;m['dry_blocks']=sum(x['dry_blocks'] for x in rows.values());m['terrain_chunks']=sum(x['chunks'] for x in rows.values())
        proof={'parent':BASE,'local':LOCAL,'region':REGION,'changedPackets':changed,'newPackets':0,'newColumns':newcols,'addedDryVoxels':added,'oldMaterialChanges':0,'unchangedRegions':len(rows)-1,'runtimeVerified':False,'visualApproval':False}
        m['composition']=proof
        with ZipFile(out,'x') as z:
            for n in sorted(rows):
                data=l.read(n) if n==REGION else b.read(n)
                need(sha(data)==rows[n]['sha256'],'unreviewed region bytes')
                zip_item(z,n,data)
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF Iceglass entrance composition; no install, spawns, gameplay or visual approval.\n')
    result={'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],**proof}
    return result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','local','out'):p.add_argument(n,type=Path)
    a=p.parse_args()
    result=compose(a.base,a.local,a.out)
    need(result['archive']==EXPECTED,'composed archive differs from previously reviewed bytes')
    print(json.dumps(result,sort_keys=True,indent=2))
