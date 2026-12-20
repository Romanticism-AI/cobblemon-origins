"""Combine independent exact late landscape and architectural reviews on one parent."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_landscape_review import decoded,REGION,h,need,zip_item
from compare_scoria_landscape_routes import SCORIA_MATERIAL_REVIEW
from realm_footprint import THUNDERHEAD_REVIEW

CALVING='46be6395d64a6132d34fdeccf84e1fa6e85f25588a4e445d212242f3a411874d'
GAUGE='ffdc05fe568df31dcb3193983b1cd26d583d404682630d51fbd92820a0af456d'
THUNDERHEAD_MATERIAL_V2='3d599f27ad901c212b09d4d99d87ebd6a7a26315fd8a10229ee907c3747a63f3'
THUNDERHEAD_MATERIAL_REGION='47a71cfe4e49af81f782024abb51583bc14d3898eacb81f326faf3560dc0fc85'
FRONTS={
 'region/r.-4.-4.mca':('calving','c08a400948fe4c7d681d692874602c341bd351bedbc6a23d1487758de5979469','c7aa905efe15afdbac1759921267d60f5ec989719633031c4cba8d4926ef720e',67809,1250368),
 'region/r.4.-1.mca':('thunderhead','d70e7bf66621eed1e12b3a590981d69a451d2b9f4fecec4bc01060fb7786acfc','7f1ada95635c9d3c964ea4ebf9bd201184a506ffd538b6e6eeee2ebb63d49484',88385,1295789),
 'region/r.-3.1.mca':('gauge','d45ce6e915134298a30cf16274eb4dd0167acd8a00ad68ee86f3b100e60d8b9d','6eeca455df18b909492d1d83d026d63cbb97ef571c17e0d0fe581467bbbd4b96',0,1157),
}


def build(parent,calving,thunderhead,gauge,out,thunderhead_v2=False):
    fronts=FRONTS.copy()
    if thunderhead_v2:
        key,before,_,cols,_=fronts['region/r.4.-1.mca']
        fronts['region/r.4.-1.mca']=(key,before,THUNDERHEAD_MATERIAL_REGION,cols,1331882)
    for path,pin in ((parent,SCORIA_MATERIAL_REVIEW),(calving,CALVING),(thunderhead,THUNDERHEAD_MATERIAL_V2 if thunderhead_v2 else THUNDERHEAD_REVIEW),(gauge,GAUGE)):
        need(h(path.read_bytes())==pin,'exact late front archive mismatch')
    with ZipFile(parent) as old,ZipFile(calving) as a,ZipFile(thunderhead) as z,ZipFile(gauge) as m:
        archives={'calving':a,'thunderhead':z,'gauge':m}
        keys=sorted(n for n in old.namelist() if REGION.fullmatch(n))
        need(len(keys)==42 and len(set(keys))==42,'wrong parent region census')
        need(all(z.read(n)==old.read(n) for n in keys if n!='region/r.4.-1.mca'),'Thunderhead altered other parent regions')
        info={};notes={};chunks=total=0
        with ZipFile(out,'x') as target:
            for n in keys:
                rx,rz=map(int,REGION.fullmatch(n).groups());raw=old.read(n);revised=raw
                if n in fronts:
                    key,before,after,cols,voxels=fronts[n];revised=archives[key].read(n)
                    need((h(raw),h(revised))==(before,after),'overlapping or changed source region '+n)
                    _,b=decoded(raw,rx,rz,True);_,c=decoded(revised,rx,rz,True)
                    need(all(c.get(p)==v for p,v in b.items()),'existing voxel changed: '+n)
                    actual=len({p[::2] for p in c}-{p[::2] for p in b})
                    need(actual==cols and len(c)-len(b)==voxels,'unexpected late front footprint')
                    notes[n]={'candidate':key,'source':before,'result':after,'newColumns':cols,'newVoxels':voxels}
                pk,v=decoded(revised,rx,rz,True)
                chunks+=len(pk);total+=len(v)
                info[n]={'sha256':h(revised),'chunks':len(pk),'dry_blocks':len(v)}
                zip_item(target,n,revised)
            receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':info,'terrain_chunks':chunks,'dry_blocks':total,
                     'composition':{'parent':SCORIA_MATERIAL_REVIEW,'changedRegions':notes,'unchangedRegions':39,
                                    'visualApproval':False,'runtimeVerified':False}}
            zip_item(target,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode())
            zip_item(target,'README.txt',b'Three-realm landscape/ruin comparison only. No MMO, save metadata, or installation.')
    return {'archive':h(out.read_bytes()),'nativeChunks':chunks,'dryBlocks':total,'nativeColumns':913121+sum(v['newColumns'] for v in notes.values())}|receipt['composition']

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','calving','thunderhead','gauge','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument("--thunderhead-v2",action="store_true")
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
