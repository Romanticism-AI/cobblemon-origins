"""Prepare a sealed no-player broad dry geometry rehearsal; this script cannot launch a server."""
import argparse
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
from zipfile import ZipFile

from compose_private_three_broad_fields import BASE,FIELDS,RECEIPT,REGION,read
from stage_private_five_fields_fabric import WORLD,dump,exact,need,sha
from run_private_twelve_fields_fabric import MARKER as TWELVE_MARKER,PIN as TWELVE_STAGE,inspect_stage
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import parse_chunk
from rimefold_basin import line

GEO='2133b3bc46ba7038c3a30267c30eb8d48e1ee3af8ca611bd6a0b5a490c21a03e'
MARKER='Broad-Three-Fields-Fabric-Preflight.json'
SCHEMA='origins/private-broad-three-fields-fabric-stage/1'
SITES=(
 ('coldroot_old_iceglass_contact',(-1486,125,-2141),True),
 ('coldroot_old_whiteout_contact',(-1501,116,-2105),True),
 ('coldroot_outwash_woods',(-1395,112,-2114),False),
 ('coldroot_fracture_bench',(-1377,145,-2181),False),
 ('fulgar_old_west_contact',(1867,74,901),True),
 ('fulgar_old_east_contact',(1944,77,892),True),
 ('fulgar_dry_watch',(1880,70,828),False),
 ('fulgar_dry_shelter',(1958,79,854),False),
 ('redmantle_old_north_contact',(-1631,101,1914),True),
 ('redmantle_old_south_contact',(-1627,104,1991),True),
 ('redmantle_quench_draw',(-1582,93,1960),False),
 ('redmantle_cinder_rib',(-1560,112,1955),False),
)
# These exact road-to-road points are the original first reviewed Redmantle N_IN,
# DRAW and reverse S_IN, not the further visual revision.
NORTH=((-1631,101,1914),(-1618,101,1914),(-1604,100,1920))
DRAW=(NORTH[-1],(-1596,96,1937),(-1586,94,1947),(-1582,93,1960),(-1584,95,1970),(-1594,100,1981),(-1600,104,1987))
SOUTH=(DRAW[-1],(-1615,104,1991),(-1626,103,1991),(-1627,104,1991))


def reader(fetch):
    @lru_cache(maxsize=64)
    def region(name):return records(fetch(name))
    @lru_cache(maxsize=64)
    def chunk(cx,cz):
        packets=region(f'region/r.{cx//32}.{cz//32}.mca')
        found=packets.get(chunk_key(cx,cz))
        return parse_chunk(payload(found),cx,cz,extra_dry={'moss_block'},persistent_spruce=True) if found else {}
    return lambda x,y,z:chunk(x//16,z//16).get((x%16,y,z%16),'minecraft:air')


def tread(block,old):
    coords=line(NORTH)[:-1]+line(DRAW)[:-1]+line(SOUTH)
    need(len(coords)==172 and len(set(coords))==172,'unexpected exact Redmantle lower dry leg')
    rows=[]
    for x,y,z in coords:
        footing=block(x,y-1,z)
        need(footing!='minecraft:air' and all(block(x,y+i,z)=='minecraft:air' for i in range(3)),
             f'blocked lower Redmantle route at {(x,y,z)}')
        rows.append([x,y,z,footing])
    for (x,y,z),(u,h,w) in zip(coords,coords[1:]):
        need(abs(x-u)+abs(z-w)==1 and abs(y-h)<=1
             and block(x,max(y,h)+1,z)=='minecraft:air' and block(u,max(y,h)+1,w)=='minecraft:air',
             'unsupported native direction or jump clearance on the lower Redmantle tread')
    for x,y,z in (coords[0],coords[-1]):
        need(all(old(x,y+i,z)==block(x,y+i,z) for i in (-1,0,1,2)),'original road contact changed')
    return dict(schema='origins/redmantle-dry-leg-off/1',geometry=GEO,parent=BASE,realm='moltres',edges=171,rows=rows,
                plannedSetupOnceAtFirstOldContact=True,forcedMovementAfterSetupAllowed=False,
                gameStarted=False,nativeMovementVerified=False,rewardAuthority=False)


def witnesses(parent,old,new):
    held=parent['signedWitnesses']
    need(len(held)==58 and all(key in held for key in ('stillwing_sanctuary','stormlee_sanctuary','emberwell_sanctuary')),
         'missing canonical sanctuary and campaign witnesses')
    for row in held.values():
        need(all(old(x,y,z)==new(x,y,z)==m for x,y,z,m in row['blocks']),
             'existing Twelve Fields loaded witness no longer matches')
    result=dict(held)
    for key,(x,y,z),old_road in SITES:
        cells=[[x,y-1,z,new(x,y-1,z)],*[[x,y+i,z,new(x,y+i,z)] for i in range(3)]]
        need(cells[0][3]!='minecraft:air' and all(s[3]=='minecraft:air' for s in cells[1:]),'unsafe exact field stand: '+key)
        if old_road:
            need(all(old(a,b,c)==m for a,b,c,m in cells),'existing road contact changed: '+key)
        else:
            need(old(x,y-1,z)=='minecraft:air','new field witness is not new: '+key)
        result[key]={'anchor':[x,y,z],'blocks':cells,'chunk':[x//16,z//16]}
    return result


def stage(twelve,cache,geometry,out,tread_out):
    parent=inspect_stage(twelve,cache)
    need(not out.exists() and not out.is_symlink() and not tread_out.exists()
         and not tread_out.is_symlink(),'requires new explicit outputs')
    raw=read(geometry,GEO,'reviewed three broad fields')
    with ZipFile(BytesIO(raw)) as data:
        manifest=json.loads(data.read(RECEIPT))
        regions=manifest['regions']
        pins={f.region:f for f in FIELDS}
        need(len(regions)==42 and set(regions)==set(parent['regionHashes'])
             and set(data.namelist())=={'README.txt',RECEIPT,*regions},'not the exact geometry-only archive scope')
        need({name for name in regions if regions[name]['sha256']!=parent['regionHashes'][name]}==set(pins),
             'must change only three declared regions relative to Twelve Fields')
        keep={}
        for name,desc in regions.items():
            need(REGION.fullmatch(name) is not None,'unsafe region name')
            b=data.read(name)
            want=desc['sha256']
            need(sha(b)==want,'region digest does not match manifest')
            if name in pins:
                need((parent['regionHashes'][name],want)==(pins[name].old,pins[name].new),'reviewed replacement pin mismatch')
                keep[name]=b
        old=reader(lambda n:(twelve/WORLD/n).read_bytes())
        new=reader(lambda n:keep[n] if n in keep else (twelve/WORLD/n).read_bytes())
        signed=witnesses(parent,old,new)
        walk=tread(new,old)
    # Stage only after all geometry/walk checks. Preserve signed prior source and keep runtime OFF.
    shutil.copytree(twelve,out)
    need(inspect_stage(out,cache)==parent,'new disposable copy differs from exact sealed parent')
    (out/TWELVE_MARKER).unlink()
    for name,b in keep.items():(out/WORLD/name).write_bytes(b)
    target=dict(parent)
    target.update(schema=SCHEMA,geometrySha256=GEO,parentGeometrySha256=BASE,signedWitnesses=signed,
                  regionHashes={name:d['sha256'] for name,d in regions.items()},unchangedRegions=parent['unchangedRegions']-3,
                  changedRegions={**parent['changedRegions'],**{n:{'before':f.old,'after':f.new} for n,f in pins.items()}},
                  sealedParentStageSha256=TWELVE_STAGE,treadSha256=sha(dump(walk)))
    (out/MARKER).write_bytes(dump(target))
    with tread_out.open('xb') as w:w.write(dump(walk))
    need(inspect_stage(twelve,cache)==parent,'source stage mutated')
    return dict(stageSha256=sha(dump(target)),geometrySha256=GEO,parentGeometrySha256=BASE,
                priorWitnessesRetained=58,newDryWitnesses=12,plannedWitnesses=len(signed),allCanonicalPacksUnchanged=True,
                eulaAccepted=False,gameStarted=False,gameplayVerified=False,treadSha256=target['treadSha256'],treadEdges=walk['edges'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('twelve','cache','geometry','out','tread_out'):p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
    print(json.dumps(stage(**vars(p.parse_args())),indent=2,sort_keys=True))
