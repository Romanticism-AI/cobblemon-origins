"""Compose exactly one optional Slagveil region on exact eight-field terrain."""
from argparse import ArgumentParser
import json
from pathlib import Path
from zipfile import ZipFile
from slagveil_ravine import HOST,REGION,SOURCE,digest,pinned,read,req,zip_item
OVERLAY='6156819c23d83212155da9653a96649bf76ac8ed785b82f8297fbe9129daf34f'
NATIVE='23a68370f082c8b1739b2a4ea0e2b77330ab2b39d013e2c364194aac58fde49b'

def compose(parent,overlay,out):
    pinned(parent.read_bytes(),HOST);pinned(overlay.read_bytes(),OVERLAY)
    with ZipFile(parent) as z: before={k:z.read(k) for k in z.namelist()}
    with ZipFile(overlay) as z:
        raw=pinned(z.read(REGION),NATIVE)
        p=json.loads(z.read('Slagveil-Ravine-Proof.json'))
    old=pinned(before[REGION],SOURCE)
    original,old_voxels=read(old)
    revised,new_voxels=read(raw)
    oldcols={k[::2] for k in old_voxels}
    newcols={k[::2] for k in new_voxels.keys()-old_voxels.keys()}
    req(all(new_voxels.get(k)==m for k,m in old_voxels.items())
        and not oldcols&newcols and len(newcols)==p['authoredColumns'],'non-additive candidate')
    receipt=json.loads(before['geometry-receipt.json'])
    req(len(receipt['regions'])==42 and not receipt['has_world_metadata'] and len(before)==44,'not exact geometry-only region set')
    for key,item in receipt['regions'].items():pinned(before[key],item['sha256'])
    receipt['regions'][REGION]={'chunks':len(revised),'dry_blocks':len(new_voxels),'sha256':NATIVE}
    receipt['dry_blocks']+=len(new_voxels)-len(old_voxels)
    receipt['terrain_chunks']+=len(revised)-len(original)
    receipt['dry_columns']+=len(newcols)
    receipt['private_added_fields'].append({'field':'Slagveil Ravine','candidate':OVERLAY,'region':REGION,
        'saved_columns':len(newcols),'native_geometry_verified':True,'runtime_verified':False})
    data=before|{REGION:raw,'geometry-receipt.json':(json.dumps(receipt,indent=2,sort_keys=True)+'\n').encode()}
    out.mkdir()
    artifact=out/'ORIGINS-Slagveil-Nine-Fields-Private-Geometry.zip'
    with ZipFile(artifact,'x') as z:
        for k,v in sorted(data.items()):zip_item(z,k,v)
    with ZipFile(artifact) as z: req({k:z.read(k) for k in z.namelist()}==data,'roundtrip mismatch')
    report={'source':HOST,'overlay':OVERLAY,'archive':digest(artifact.read_bytes()),'regionReplaced':REGION,
            'changedRegion':NATIVE,'unchangedRegions':41,'unchangedReadme':True,'baseWorldUntouched':True,
            'terrainChunks':receipt['terrain_chunks'],'dryBlocks':receipt['dry_blocks'],
            'dryColumns':receipt['dry_columns'],'nativeGameplayVerified':False}
    (out/'Composition.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','overlay','out'):p.add_argument(k,type=Path)
    a=p.parse_args();compose(a.parent,a.overlay,a.out)
