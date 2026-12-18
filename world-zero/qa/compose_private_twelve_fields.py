"""Compose two disjoint, exact grounded terrain candidates without loading gameplay."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from compose_private_leegrass_terrain import RECEIPT,SCHEMA
from rimefold_basin import digest,pinned,req,zip_item
from firedrain_saddle import REGION as FIRE_REGION, SOURCE as FIRE_OLD, read as fire_read
from winnow_hollow import REGION as WIN_REGION, SOURCE as WIN_OLD, read as win_read

TEN='2ec22758b8b70df80a54c7b7806f9c91698282fa7b2c17ae6da9ac13c97ec25d'
PACKS=(
 ('Firedrain Saddle',FIRE_REGION,FIRE_OLD,
  '1dc9ff2bbfe4da269e682a779cf8e3837d71388bda016cf64ec31adbc8b4569c',
  '3d9863328fb0aa4b98232b4b413224c65b169c84c623c6a92e241e083b5506dc',
  'Firedrain-Saddle-Proof.json',fire_read,2861,52275,198),
 ('Winnow Hollow',WIN_REGION,WIN_OLD,
  '6c87c59c07cba03d37febba0b3e7c5104bac99472c3bccb768ba11d068d08154',
  'e6e02ae3d3131e2945f4090d758869129864cb9e9a1935d4347fd7b923bf553b',
  'Winnow-Hollow-Proof.json',win_read,3620,69254,53),
)


def compose(terrain,candidates,out):
    req(len(candidates)==len(PACKS) and FIRE_REGION!=WIN_REGION,'exact disjoint candidate set needed')
    pinned(terrain.read_bytes(),TEN)
    with ZipFile(terrain) as z:
        r=json.loads(z.read(RECEIPT));names=sorted(r['regions'])
        req(r['schema']==SCHEMA and len(names)==42 and r['dry_columns']==828925 and
            sorted(z.namelist())==sorted([RECEIPT,'README.txt',*names]),'wrong ten-field archive')
        revised={}
        evidence=[]
        for declared,path in zip(PACKS,candidates,strict=True):
            name,region,oldsha,newsha,artifact,proof_name,decoder,ncols,nblocks,nret=declared
            pinned(path.read_bytes(),artifact)
            with ZipFile(path) as o:
                req(o.namelist()==[region,proof_name],f'foreign members in {name}')
                p=json.loads(o.read(proof_name))
                req((p['source'],p['sourceRegion'],p['candidateRegion'],p['region'])==
                    (TEN,oldsha,newsha,region) and p['deploy'] is False and
                    p['worldRuntimeOrNodesAdded'] is False and p['oldOccupiedColumnsChanged']==0,
                    f'unexpected realm and authority for {name}')
                old,known=decoder(pinned(z.read(region),oldsha))
                replacement=pinned(o.read(region),newsha)
                new,after=decoder(replacement)
            oldcols={pt[::2] for pt in known}; grown={pt[::2] for pt in after}-oldcols
            req(all(after.get(pt)==m for pt,m in known.items()) and
                all(pt[::2] in grown for pt in after.keys()-known.keys()),f'{name} touches existing ground')
            retained=sum(new.get(k)==v for k,v in old.items())
            req((len(grown),len(after)-len(known),retained)==(ncols,nblocks,nret),
                f'new grounded shape disagrees with signed {name} data')
            updated={'chunks':len(new),'dry_blocks':len(after),'sha256':newsha}
            prior=r['regions'][region]
            req((prior['chunks'],prior['dry_blocks'],prior['sha256'])==(len(old),len(known),oldsha),
                f'ten-field occupancy failed for {name}')
            r['regions'][region]=updated
            r['dry_columns']+=ncols;r['dry_blocks']+=nblocks
            r['terrain_chunks']+=len(new)-len(old)
            r['private_added_fields'].append({'name':name,'region':region,'saved_columns':ncols})
            revised[region]=replacement
            evidence.append({'name':name,'region':region,'prior':oldsha,'final':newsha,'overlay':artifact,
                             'changedOldOccupiedBlocks':0,'byteIdenticalOldChunks':retained,
                             'newSavedColumns':ncols,'newBlocks':nblocks})
        req(r['dry_columns']==835406 and r['dry_blocks']==5786765,
            'exact12 composition coverage differs')
        with ZipFile(out,'x') as pack:
            for name in names:
                raw=revised[name] if name in revised else z.read(name)
                pinned(raw,r['regions'][name]['sha256'])
                zip_item(pack,name,raw)
            zip_item(pack,RECEIPT,json.dumps(r,indent=2,sort_keys=True).encode()+b'\n')
            zip_item(pack,'README.txt',b'ORIGINS private twelve-field Anvil geometry only; no player or runtime data.\n')
    return {'base':TEN,'fields':evidence,'archive':digest(out.read_bytes()),'unchangedRegions':40,
            'savedColumns':r['dry_columns'],'dryBlocks':r['dry_blocks'],'chunks':r['terrain_chunks'],
            'runtimeActivated':False,'combinedNativeGameplayVerified':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for val in ('terrain','firedrain','winnow','output'):p.add_argument('--'+val,type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(compose(a.terrain,(a.firedrain,a.winnow),a.output),indent=2))
