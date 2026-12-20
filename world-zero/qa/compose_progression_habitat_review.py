"""Merge actual nearer hunt geography from its ancestor into current authored world."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from zapdos_ecological_surface import rebuild_region
from rimefold_basin import zip_item
BASE='16dd9bdbaa58f43ae5da5558f3942b3206d494843eb75b7b7e02d55c776505b0'
ANCESTOR='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
GIBLE='48c6cbc99f51719dfe7cdc925bd9f427a3eff35fae3c6729f620f0d8fa8ced25'
REGION='region/r.-2.4.mca'
def sha(raw):return sha256(raw).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def compose(base,ancestor,gible,out):
    require((sha(base.read_bytes()),sha(ancestor.read_bytes()),sha(gible.read_bytes()))==(BASE,ANCESTOR,GIBLE),'wrong exact native candidate')
    with ZipFile(base) as b,ZipFile(ancestor) as a,ZipFile(gible) as g:
        m=json.loads(b.read('geometry-receipt.json'));r=m['regions']
        require({n for n in r if a.read(n)!=g.read(n)}=={REGION},'Gible delta is not local')
        prior,now,new=map(records,(a.read(REGION),b.read(REGION),g.read(REGION)))
        require(prior.keys()<=new.keys(),'removed inherited packet')
        changes={i:v for i,v in new.items() if prior.get(i)!=v}
        require(len(changes)==14 and len(new.keys()-prior.keys())==7,'wrong exact delta size')
        require(all(prior.get(i)==now.get(i) for i in changes),'Gible overlaps other current habitat packet')
        # The existing ancestor had no authored voxels in this new burrow
        # terrain; voxel source comparison confirms no old matter is altered.
        rx,rz=-2,4;added=0
        for i,p in changes.items():
            cx,cz=rx*32+i%32,rz*32+i//32
            def vox(packet):
                return {} if packet is None else parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,extra_dry={'moss_block'})
            old,after=vox(prior.get(i)),vox(p)
            require(all(after.get(k)==v for k,v in old.items()),'New burrow altered preexisting ancestor floor')
            added+=len(after)-len(old)
        merged=rebuild_region(b.read(REGION),{**now,**changes})
        final=records(merged);require(all(final[i]==p for i,p in now.items() if i not in changes),'Unrelated current packet changed')
        # Preserve the current timestamp table for nonedited packets. New
        # packets are read as the exact authored data; zero timestamp is
        # intentional in the deterministic authoring archive.
        r[REGION]['sha256']=sha(merged);r[REGION]['dry_blocks']+=added;r[REGION]['chunks']+=7
        m['dry_blocks']=sum(v['dry_blocks'] for v in r.values());m['terrain_chunks']=sum(v['chunks'] for v in r.values())
        proof={'parent':BASE,'gibleSource':GIBLE,'localRegion':REGION,'changedPackets':14,'newChunks':7,'addedDryVoxels':added,
              'preservedCurrentRegionPackets':len(now)-sum(i in now for i in changes),'spawnApproved':False,'visualApproval':False}
        m['composition']={'progressionHabitat':proof,'runtimeVerified':False}
        with ZipFile(out,'x') as z:
            for n in sorted(r):zip_item(z,n,merged if n==REGION else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF authored optional hunt terrain, no active spawns or play.\n')
    return {'archive':sha(out.read_bytes()),'chunks':m['terrain_chunks'],'dryBlocks':m['dry_blocks'],'unchangedRegions':54,**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','ancestor','gible','out'):p.add_argument(k,type=Path)
    a=p.parse_args();print(json.dumps(compose(a.base,a.ancestor,a.gible,a.out),indent=2,sort_keys=True))
