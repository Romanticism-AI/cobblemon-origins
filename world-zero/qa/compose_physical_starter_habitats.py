"""Exact disjoint region composition of two independently authored starter sites.

The new physical resource parent is common. No blind voxel merging, unreviewed
region substitution, previously occupied block change or activation.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_dungeon_identity_review import sha,need,verify,zip_item,records,payload,parse_chunk

PARENT='9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b'
LEE='a15f9af3e6057a825393a6b7847829b346c21881a5ae8fd90dfa29741b640301'
SILT='eacc6d94645c2933a56fef3f3b5e7d17bf8eb099a72238f7676aeb9a8084ff2c'
EXPECTED='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
SITES=(('leegrass','region/r.1.0.mca',LEE,5805,8,10),
       ('split-weir','region/r.-2.1.mca',SILT,14667,8,11))
def inspect(parent,child,region,add,new_chunks,change_count):
    p=records(parent);c=records(child)
    need(set(p)<=set(c),'old packet omitted')
    changed={i for i in c if i not in p or p[i]!=c[i]}
    need(len(changed)==change_count and len(set(c)-set(p))==new_chunks,'packet delta differs')
    _,f=region.split('/');_,rx,rz,_=f.split('.');rx,rz=int(rx),int(rz)
    added=0
    for i in changed:
        cx,cz=rx*32+i%32,rz*32+i//32
        def vox(packet):return parse_chunk(payload(packet),cx,cz,persistent_spruce=True,wetland_plants=True,
                   extra_dry={'moss_block'},cook_plants=True)
        old=vox(p[i]) if i in p else {};new=vox(c[i])
        need(all(new.get(k)==v for k,v in old.items()),'existing physical voxel overwritten')
        added+=len(new.keys()-old.keys())
    need(added==add,'changed packet voxel count differs')
    return {'changedPackets':sorted(changed),'newPackets':new_chunks,'addedNativeBlocks':added}

def compose(parent,lee,silt,out):
    verify(parent,PARENT);verify(lee,LEE);verify(silt,SILT)
    with ZipFile(parent) as p,ZipFile(lee) as l,ZipFile(silt) as s:
        meta=json.loads(p.read('geometry-receipt.json'));rows=dict(meta['regions'])
        need(len(rows)==55 and meta['terrain_chunks']==16723 and meta['dry_blocks']==48551054,'parent census')
        picks={};proofs={}
        for (label,region,digest,add,ch,changes),z in zip(SITES,(l,s),strict=True):
            n=json.loads(z.read('geometry-receipt.json'));r=n['regions']
            need(r.keys()==rows.keys(),'child region inventory differs')
            need({k for k in r if r[k]!=rows[k]}=={region},'child touches other region')
            need(all(p.read(k)==z.read(k) for k in rows if k!=region),'child nonlocal member differs')
            proof=inspect(p.read(region),z.read(region),region,add,ch,changes)
            need(r[region]['dry_blocks']==rows[region]['dry_blocks']+add
                and r[region]['chunks']==rows[region]['chunks']+ch,'child receipt delta differs')
            raw=z.read(region);need(sha(raw)==r[region]['sha256'],'child receipt hash')
            picks[region]=(raw,r[region]);proofs[label]={'archive':digest,'region':region,**proof}
        for k,(_,r) in picks.items():rows[k]=r
        meta['regions']=rows;meta['terrain_chunks']=sum(r['chunks'] for r in rows.values());meta['dry_blocks']=sum(r['dry_blocks'] for r in rows.values())
        need((meta['terrain_chunks'],meta['dry_blocks'])==(16739,48571526),'combined census')
        meta['composition']={'physicalParent':PARENT,'independentSources':proofs,
             'unchangedRegions':53,'exactDisjointRegionComposition':True,'oldOccupiedVoxelsOverwritten':0,
             'historicalCookCellsPreserved':True,'nativeRuntimeVerified':False,'visualApproval':False}
        with ZipFile(out,'x') as z:
            for k,r in sorted(rows.items()):
                raw=picks[k][0] if k in picks else p.read(k)
                need(sha(raw)==r['sha256'],'combined member hash')
                zip_item(z,k,raw)
            zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF: direct starter habitat geometry on exact physical Cook V3. No install, spawn, runtime, native client or visual approval.\n')
    need(sha(out.read_bytes())==EXPECTED,'reconstructed combined archive differs')
    return {'archive':sha(out.read_bytes()),'chunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**meta['composition']}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','lee','silt','out'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(compose(**vars(a)),indent=2))
