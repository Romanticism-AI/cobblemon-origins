"""Keep the exact broad comparison and add the independently authored Scoria basin."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_landscape_review import decoded,REGION,zip_item,h,need
from compare_landscape_routes import COMBINED

SCORIA='a3820efdce131032100288cee86fb248249b1e1fe5d36f669677c96797626b7b'
REGIONS={
 'region/r.-2.1.mca':('6c407b80d2cf9254e23396fda3e9cd3fcd5bbe1cef010a155a3de27d0b878d20','cd5ba4798ce1295ac1c126ec5d91785050a965a3423657b11d284ad327714a40'),
 'region/r.-3.1.mca':('9f96e560253455413421900a386f12af0e0182fb084a0aa2dd9a8f974ab3607f','a7f9d5bdcdab955ffad1acd3d6f2ad4e809755830967eebea32c8b5618bf6552'),
}
SCORIA_MATERIAL_V2='f273ec87175a3fd75d5a17342a41aa0f03dee69c596a315b2b8d3ff4ef8479d1'
REGIONS_MATERIAL_V2={
 'region/r.-2.1.mca':(REGIONS['region/r.-2.1.mca'][0],'b9c32ae23f41e8f6c9a9d253a229f5dfe4eec22d38f23360680ec32c5abf62ef'),
 'region/r.-3.1.mca':(REGIONS['region/r.-3.1.mca'][0],'d45ce6e915134298a30cf16274eb4dd0167acd8a00ad68ee86f3b100e60d8b9d'),
}


def build(parent,scoria,out,material_v2=False):
    pin,region_pins=(SCORIA_MATERIAL_V2,REGIONS_MATERIAL_V2) if material_v2 else (SCORIA,REGIONS)
    need(h(parent.read_bytes())==COMBINED and h(scoria.read_bytes())==pin,'exact landscape parent and Scoria review required')
    with ZipFile(parent) as old,ZipFile(scoria) as draft:
        names=sorted(n for n in old.namelist() if REGION.fullmatch(n))
        need(len(names)==42 and len(set(names))==42 and set(draft.namelist())==set(region_pins)|{'Scoria-Runoff-Basin-Proof.json'},'foreign input')
        evidence=json.loads(draft.read('Scoria-Runoff-Basin-Proof.json'))
        need(evidence['columns']==92616 and evidence['reachable_surface_columns']==92276 and evidence['signed_route_stances_preserved']==1428 and
            not any(evidence[k] for k in ('activation_authorized','spawns','resource_nodes','fluids')),'invalid Scoria review')
        notes={};region_receipt={};total=chunks=0
        with ZipFile(out,'x') as target:
            for n in names:
                rx,rz=map(int,REGION.fullmatch(n).groups())
                raw=old.read(n);revised=raw
                if n in region_pins:
                    before,after=region_pins[n];revised=draft.read(n)
                    need((h(raw),h(revised))==(before,after),'Scoria overwrites incompatible historical source')
                    _,a=decoded(raw,rx,rz,True);_,b=decoded(revised,rx,rz,True)
                    need(all(b.get(p)==v for p,v in a.items()),'old block modified')
                    a_cols={p[::2] for p in a};b_cols={p[::2] for p in b}
                    need(all(p[::2] not in a_cols for p in b.keys()-a.keys()),'old column touched')
                    notes[n]={'source':before,'candidate':after,'addedColumns':len(b_cols-a_cols),'addedVoxels':len(b)-len(a)}
                pk,v=decoded(revised,rx,rz,True)
                chunks+=len(pk);total+=len(v)
                region_receipt[n]={'sha256':h(revised),'chunks':len(pk),'dry_blocks':len(v)}
                zip_item(target,n,revised)
            need(sum(d['addedColumns'] for d in notes.values())==92616,'unexpected native top footprint')
            receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':region_receipt,'terrain_chunks':chunks,'dry_blocks':total,
                     'composition':{'parent':COMBINED,'scoria':pin,'changedRegions':notes,'unchangedRegions':40,'visualApproval':False,'runtimeVerified':False}}
            zip_item(target,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode())
            zip_item(target,'README.txt',b'Extended landscape comparison only. Geometry, no runtime, installation or visual approval.')
    return {'sha256':h(out.read_bytes()),'nativeChunks':chunks,'dryBlocks':total}|receipt['composition']

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','scoria','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument("--material-v2",action="store_true")
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
