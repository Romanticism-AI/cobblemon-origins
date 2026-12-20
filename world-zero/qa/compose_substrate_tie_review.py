"""Integrate the independently verified Zapdos scree into the three-realm substrate review."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json
from verify_detached_substrate import records,payload,parse_chunk,name_info

UNION='5bd3ecb106764be5ded388132850e2f3ecec9fbc11c4d2b8a39eedf440d5f32b'
ZAP_TIE='4b3567f805895c6fb61365aea206717e3811e4e5f69842e1458f9a42f8fd1bf4'
ZAP_BEFORE='0c5146dee99e1a9d86c56e4e3b9126a3c5c75b82fe5ebc924be456cee3487845'
REGION='region/r.4.-2.mca'
EXPECTED='90b7cf24eec3df91a8ce662214d0e1a4f8204cbbb006311ddc80a83d58c0fd7e'

def h(data):return sha256(data).hexdigest()
def need(ok,m):
    if not ok:raise ValueError(m)

def build(union,zap_before,zap_tie,out):
    for path,pin in ((union,UNION),(zap_before,ZAP_BEFORE),(zap_tie,ZAP_TIE)):
        need(h(path.read_bytes())==pin,'exact verified review archives required')
    with ZipFile(union) as source,ZipFile(zap_before) as before,ZipFile(zap_tie) as tied:
        prior=source.read(REGION);revised=tied.read(REGION)
        need(prior==before.read(REGION) and h(revised)==EXPECTED,'wrong shared substrate region')
        a,b=records(prior),records(revised)
        changed={i for i in a.keys()|b.keys() if a.get(i)!=b.get(i)}
        need(len(changed)==2 and a.keys()==b.keys(),'two-cell chunk seam changed allocation unexpectedly')
        added=0;new_cols=0
        for i in changed:
            cx,cz=4*32+i%32,-2*32+i//32
            decode=lambda packet:parse_chunk(payload(packet),cx,cz,persistent_spruce=True,extra_dry={'moss_block'},wetland_plants=True)
            old,new=decode(a[i]),decode(b[i])
            need(all(new.get(p)==m for p,m in old.items()),'old occupied voxel affected')
            added+=len(new)-len(old);new_cols+=len({p[::2] for p in new}-{p[::2] for p in old})
        need((added,new_cols)==(462,33),'unexpected scree footprint')
        manifest=json.loads(source.read('geometry-receipt.json'))
        manifest['dry_blocks']+=added
        manifest['regions'][REGION]['sha256']=EXPECTED
        manifest['regions'][REGION]['dry_blocks']+=added
        manifest['composition']={'detachedParent':UNION,'zapdosTieIn':ZAP_TIE,'runtimeVerified':False,'visualApproval':False}
        with ZipFile(out,'x') as z:
            for n in sorted(manifest['regions']):z.writestr(name_info(n),revised if n==REGION else source.read(n),compresslevel=6)
            z.writestr(name_info('geometry-receipt.json'),json.dumps(manifest,sort_keys=True).encode())
            z.writestr(name_info('README.txt'),b'Three-realm substrate with a single Zapdos dry scree tie. Not a playable release.')
    return {'archive':h(out.read_bytes()),'parent':UNION,'changedRegion':REGION,'changedChunkPackets':len(changed),
            'oldOccupiedVoxelChanges':0,'addedColumns':new_cols,'addedBlocks':added,'nativeChunks':manifest['terrain_chunks'],
            'dryBlocks':manifest['dry_blocks'],'visualApproval':False,'runtimeVerified':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('union','zap_before','zap_tie','out'):p.add_argument(n,type=Path)
    a=p.parse_args();print(json.dumps(build(a.union,a.zap_before,a.zap_tie,a.out),indent=2))
