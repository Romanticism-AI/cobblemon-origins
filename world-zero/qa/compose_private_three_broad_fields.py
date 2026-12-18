"""Compose exact OFF Coldroot, Fulgar and Redmantle dry geography; no runtime."""
import argparse
from dataclasses import dataclass
from gzip import decompress
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'continental'))
from galespine_lee_spall import records,payload
from offline_anvil import SECTOR,parse_chunk,chunk_nbt
from rimefold_basin import digest,pinned,req,zip_item,MASK
from sparse_world import parse_masks,strict

BASE='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
SCHEMA='origins.world-zero.offline-anvil-receipt.v1'
RECEIPT='geometry-receipt.json'
REGION=re.compile(r'region/r[.](-?\d+)[.](-?\d+)[.]mca\Z')


@dataclass(frozen=True)
class Field:
    name:str
    realm:str
    region:str
    old:str
    new:str
    artifact:str
    proof:str
    columns:int
    voxels:int


FIELDS=(
    Field('Coldroot Drift Fan','articuno','region/r.-3.-5.mca',
          'b35bd481838f26dc498847315592d835d0ab541e1a0a8488278bfdd1eac1eae4',
          'b20ef21c3a5b2536f3db949dce04d0853858c485d4053ca7cdc21b3d31d52a76',
          '10fbb2748150bb8f825f578d4a4e2ea5a3eb18d5bddb7422e31d8a67917d33bb',
          'Coldroot-Drift-Fan-Proof.json',16856,483760),
    Field('Fulgar Backwater','zapdos','region/r.3.1.mca',
          '188f4098da64e4dc6a454bcba74eafb11843b7b2124c96d6ea1fa84f88c2287a',
          '7fcc1f561253305a9a625e765e822c21a2a774af53c73c769341521b241a32db',
          'a2e14cefd49f84667f3f1164e2ea66d8602b9965a3f67ced6070ed372ce5e37f',
          'Fulgar-Backwater-Proof.json',14588,102169),
    Field('Redmantle Fan','moltres','region/r.-4.3.mca',
          '1b568053526662505105c16072d03e0ae91d7f067c196aed263bab3a6c4e962f',
          'c4abc9fa89b244d207875fc26c643b383f8f71fd0030ea2f0d6d79048b76e084',
          'f0ef19ac9c710af88a77da9de0b7058fb2dc51d539735c55cc775c54867d5906',
          'Redmantle-Fan-Proof.json',10064,182571),
)


def read(path,sha,label):
    req(path.is_file() and not path.is_symlink() and path.stat().st_size<16_000_000,
        f'{label}: require a regular explicit reviewed file')
    raw=path.read_bytes()
    req(digest(raw)==sha,f'{label}: unreviewed top-level SHA-256')
    return raw


def exact_proof(p,f):
    if f.realm=='articuno':
        got=(p['source'],p['sourceRegion'],p['candidateRegion'],p['region'],p['newColumns'],p['newBlocks'])
        off=(p['oldOccupiedColumnsChanged']==0 and p['deploy'] is False and
             p['worldRuntimeOrNodesAdded'] is False and p['nativePlayVerified'] is False and p['realm']=='Articuno')
    elif f.realm=='zapdos':
        got=(p['terrain'],p['oldRegion'],p['candidateRegion'],f.region,p['newColumns'],p['newDryBlocks'])
        off=(p['oldOccupiedColumnsEdited']==0 and p['noDefault'] is True and
             p['gameStarted'] is False and p['registered'] is False and p['nativeWaterApplied'] is False)
    else:
        got=(p['sourceGeometry'],p['oldRegion'],p['candidateRegion'],p['region'],p['newColumns'],p['newBlocks'])
        off=(p['oldVoxelChanges']==0 and p['defaultActive'] is False and p['nativePlayTested'] is False)
    req(off and got==(BASE,f.old,f.new,f.region,f.columns,f.voxels),f'{f.name}: proof must be exact terrain-only OFF')


def diff_chunk(old,new,cx,cz,reserve):
    """Coordinates are local to one exact chunk; all additions must claim previously empty columns."""
    previous={(x,z) for x,_,z in old}
    req(all(new.get(p)==v for p,v in old.items()),'older occupied voxel replaced or removed')
    added=set(new)-set(old)
    gained={(x,z) for x,_,z in added}
    req(not previous&gained,'added a block to an already occupied source column')
    available=reserve.get((cx,cz),(0,)*16)
    req(all(available[z]&(1<<x) for x,z in gained),'added column outside its exact realm mask')
    return len(gained),len(added)


def decode(p,cx,cz):
    data=payload(p)
    voxels=parse_chunk(data,cx,cz,extra_dry={'moss_block'},persistent_spruce=True)
    # The parse result has names only. Exact canonical re-encoding proves properties,
    # full-cube/persistent dry spruce, empty side metadata and all touched source states agree.
    req(chunk_nbt(cx,cz,voxels,persistent_spruce=True)==data,'noncanonical native block properties or packet metadata')
    return voxels


def verify_delta(old,new,f,reserve):
    a,b=records(old),records(new)
    req(set(a)<=set(b) and old[SECTOR:SECTOR*2]==new[SECTOR:SECTOR*2],
        'original chunk missing or timestamp table changed')
    rx,rz=map(int,REGION.fullmatch(f.region).groups())
    old_voxels=new_voxels=ncols=nblocks=retained=touched=0
    for key,p in sorted(b.items()):
        cx,cz=rx*32+key%32,rz*32+key//32
        final=decode(p,cx,cz)
        new_voxels+=len(final)
        before=a.get(key)
        if p==before:
            old_voxels+=len(final)
            retained+=1
            continue
        initial=decode(before,cx,cz) if before else {}
        old_voxels+=len(initial)
        gained,added=diff_chunk(initial,final,cx,cz,reserve)
        req(gained>0 and added>0,'packet changed without actual new dry terrain')
        ncols+=gained;nblocks+=added;touched+=1
    req((ncols,nblocks)==(f.columns,f.voxels) and new_voxels-old_voxels==nblocks,
        f'{f.name}: actual additive footprint disagrees with independent pins')
    return dict(old_chunks=len(a),chunks=len(b),old_voxels=old_voxels,voxels=new_voxels,
                new_columns=ncols,new_voxels=nblocks,unchanged_old_packets=retained,changed_packets=touched)


def compose(terrain,mask,articuno,zapdos,moltres,out):
    req(len({f.region for f in FIELDS})==3 and {f.realm for f in FIELDS}=={'articuno','zapdos','moltres'},
        'three disjoint independently reviewed realm regions required')
    base_bytes=read(terrain,BASE,'Twelve Fields base')
    masks=parse_masks(strict(decompress(read(mask,MASK,'exact realm ownership mask'))))
    replacements={}
    evidence=[]
    with ZipFile(BytesIO(base_bytes)) as base:
        r=strict(base.read(RECEIPT))
        names=sorted(r['regions'])
        req(r['schema']==SCHEMA and len(names)==42 and (r['terrain_chunks'],r['dry_blocks'],r['dry_columns'])==
            (5109,5786765,835406) and sorted(base.namelist())==sorted([RECEIPT,'README.txt',*names]),
            'unexpected exact Twelve Fields geometry census')
        for f,path in zip(FIELDS,(articuno,zapdos,moltres),strict=True):
            artifact_bytes=read(path,f.artifact,f.name)
            with ZipFile(BytesIO(artifact_bytes)) as candidate:
                req(candidate.namelist()==[f.region,f.proof],f'{f.name}: foreign archive members')
                proof_bytes=candidate.read(f.proof)
                p=strict(proof_bytes)
                exact_proof(p,f)
                raw=pinned(candidate.read(f.region),f.new)
            s=verify_delta(pinned(base.read(f.region),f.old),raw,f,masks[f.realm])
            req(r['regions'][f.region]=={'chunks':s['old_chunks'],'dry_blocks':s['old_voxels'],'sha256':f.old},
                f'{f.name}: old region census disagreement')
            r['regions'][f.region]={'chunks':s['chunks'],'dry_blocks':s['voxels'],'sha256':f.new}
            r['terrain_chunks']+=s['chunks']-s['old_chunks']
            r['dry_blocks']+=s['new_voxels']
            r['dry_columns']+=s['new_columns']
            r['private_added_fields'].append({'name':f.name,'region':f.region,'saved_columns':s['new_columns']})
            replacements[f.region]=raw
            evidence.append(dict(name=f.name,realm=f.realm,region=f.region,source_region=f.old,new_region=f.new,
                                 independent_archive=f.artifact,source_proof_sha256=digest(proof_bytes),**s))
        req((r['dry_columns'],r['dry_blocks'])==(876914,6555265),'combined exact terrain census disagrees')
        with ZipFile(out,'x') as package:
            for name in names:
                raw=replacements[name] if name in replacements else base.read(name)
                req(REGION.fullmatch(name) is not None,'invalid reviewed region filename')
                zip_item(package,name,pinned(raw,r['regions'][name]['sha256']))
            zip_item(package,RECEIPT,json.dumps(r,indent=2,sort_keys=True).encode()+b'\n')
            zip_item(package,'README.txt',b'ORIGINS exact private three-realm additive dry land; geometry only, no level or gameplay.\n')
    return dict(schema='origins/private-broad-three-fields-dry/1',base=BASE,realm_mask=MASK,archive=digest(out.read_bytes()),
                fields=evidence,unchanged_regions=39,changed_regions=3,total_regions=42,
                dry_columns=r['dry_columns'],dry_voxels=r['dry_blocks'],chunks=r['terrain_chunks'],
                default_activation=False,runtime_installed=False,game_started=False,native_play_verified=False)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('terrain','mask','articuno','zapdos','moltres','out'):p.add_argument('--'+arg,type=Path,required=True)
    print(json.dumps(compose(**vars(p.parse_args())),indent=2,sort_keys=True))
