"""Combine exact dry Emberthorn envelope and independent five-cell wet pocket.
Neither candidate supplies native provider authority or visual approval."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
from compose_sanctuary_gathering_review import merge,h,need,zip_item,WORLD
sys.path.insert(0,str(WORLD/'economy'))
from author_meltwater_physical_sources import BASE,NAME,BOWL,decode
from galespine_lee_spall import records,payload
DRY='ac0923d79a4c1f5af1019da5c9eaa17c25b360495bae960803ae9f9122048787'
WET='8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994'
def compose(base,dry,wet,out):
    need(tuple(h(p.read_bytes()) for p in (base,dry,wet))==(BASE,DRY,WET),'wrong exact candidate parents')
    with ZipFile(base) as b,ZipFile(dry) as a,ZipFile(wet) as c:
        meta=json.loads(a.read('geometry-receipt.json'));other=json.loads(c.read('geometry-receipt.json'));prior=json.loads(b.read('geometry-receipt.json'))
        need(len(prior['regions'])==55 and prior['regions'].keys()==meta['regions'].keys()==other['regions'].keys(),'wrong native region roster')
        need({n for n in prior['regions'] if b.read(n)!=c.read(n)}=={NAME},'extra wet changed region')
        raw,review=merge(b.read(NAME),a.read(NAME),c.read(NAME))
        need(review['resourceChangedPackets']==[143] and not review['overlap'],'wrong water packet')
        before,after=records(a.read(NAME)),records(raw)
        need(before.keys()==after.keys() and {k for k in before if before[k]!=after[k]}=={143},'extra merged delta')
        cx,cz=-81,-28;old=decode(payload(before[143]),cx,cz);new=decode(payload(after[143]),cx,cz,True)
        need(old.keys()==new.keys() and {(cx*16+x,y,cz*16+z):(m,new[x,y,z]) for (x,y,z),m in old.items() if new[x,y,z]!=m}=={p:('minecraft:tuff','minecraft:water') for p in BOWL},'not exact hydrologic change')
        entry=meta['regions'][NAME];entry.update(sha256=h(raw),dry_blocks=entry['dry_blocks']-5,source_water=5)
        meta['dry_blocks']-=5;meta['source_water']=5
        need((meta['terrain_chunks'],meta['dry_blocks'])==(16800,48724403),'wrong combined census')
        proof={'dryArchive':DRY,'wetArchive':WET,'commonResourceParent':BASE,'region':NAME,'packetProof':review,'unchangedRegionsFromDry':54,'sourceWater':5,'dryBlocks':meta['dry_blocks'],'nativeChunks':meta['terrain_chunks'],'runtimeActivated':False,'visualApproval':False}
        meta['composition']['exactWetSourceComposition']={'proof':proof,'wetSourceReview':other['composition']['meltwaterPhysicalSources']}
        with ZipFile(out,'x') as z:
            for k,row in sorted(meta['regions'].items()):
                v=raw if k==NAME else a.read(k);need(h(v)==row['sha256'],'native hash differs');zip_item(z,k,v)
            zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF combined envelope/water geometry. No provider rebind, visual approval or native play.\n')
    return {'archive':h(out.read_bytes()),**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','dry','wet','out'):p.add_argument(k,type=Path)
    print(json.dumps(compose(**vars(p.parse_args())),sort_keys=True))
