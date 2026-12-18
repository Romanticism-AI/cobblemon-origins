"""Certify three exact centered gravity columns in the unchanged Twelve bytes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import sys

SOURCE=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(SOURCE/p) for p in ('platform','continental','qa')]
from offline_anvil import parse_chunk
from galespine_lee_spall import records,payload,chunk_key
from save_evidence import read_nbt

WORLD='ORIGINS-Private-Rehearsal'
MARK='4c7b48055b6a93fb5f2bdab5e7d7f22d4f01ee7e1baf2e991af1c2e1f586222a'
LEVEL='e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
PINS={
  'Stillwing Sanctuary':((-1176,116,-502),'54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71'),
  'Stormlee Sanctuary':((672,79,290),'6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9'),
  'Emberwell Sanctuary':((-896,104,673),'1dc9ff2bbfe4da269e682a779cf8e3837d71388bda016cf64ec31adbc8b4569c'),
}
ARCHIVE_CENTER=(-90,85,-101)
HEIGHT=150
MARGIN=.15


def pin(path,h):
    if path.is_symlink() or not path.is_file() or sha256(raw:=path.read_bytes()).hexdigest()!=h:
        raise ValueError('unexpected exact untouched fixture member '+path.name)
    return raw


def verify(root):
    marker=json.loads(pin(root/'Waterworks-Twelve-Fields.json',MARK))
    level=root/WORLD/'level.dat'
    pin(level,LEVEL)
    rules=read_nbt(level)['Data']['GameRules']
    if rules.get('fallDamage','true')!='true' or rules.get('doImmediateRespawn','false')!='false':
        raise ValueError('stock fall damage and manual respawn required')
    items=[]
    for name,((x,y,z),region_sha) in PINS.items():
        cx,cz=x//16,z//16
        region=f'region/r.{cx//32}.{cz//32}.mca'
        if marker['regions'][region]!=region_sha:
            raise ValueError('incorrect original home region')
        raw=pin(root/WORLD/region,region_sha)
        blocks=parse_chunk(payload(records(raw)[chunk_key(cx,cz)]),cx,cz)
        def b(yy):return blocks.get((x%16,yy,z%16),'minecraft:air')
        floor=b(y-1)
        if floor not in ('minecraft:andesite','minecraft:polished_tuff','minecraft:cyan_terracotta','minecraft:smooth_basalt','minecraft:stone_bricks','minecraft:polished_andesite'):
            raise ValueError(f'non-stock/unsafe fall footing {name}: {floor}')
        if not all(b(yy)=='minecraft:air' for yy in range(y,HEIGHT+2)):
            raise ValueError('literal centered column obstructed '+name)
        # Standard 0.6-wide standing body, ±0.15 each axis, stays in this cell.
        if .3+MARGIN>=.5 or HEIGHT-y-3<20:
            raise ValueError('unsafe drift or insufficient legal native fall')
        items.append({'sanctuary':name,'home':[x+.5,y,z+.5],'release':[x+.5,HEIGHT,z+.5],
                      'literalClearColumnY':[y,HEIGHT+1],'fallDepth':HEIGHT-y,
                      'centerOnly':True,'maxHorizontalDriftEachAxis':MARGIN,
                      'floor':floor,'region':region,'regionSha256':region_sha})
    x,y,z=ARCHIVE_CENTER
    cx,cz=x//16,z//16
    region=f'region/r.{cx//32}.{cz//32}.mca'
    region_sha=marker['regions'][region]
    blocks=parse_chunk(payload(records(pin(root/WORLD/region,region_sha))[chunk_key(cx,cz)]),cx,cz)
    at=lambda yy:blocks.get((x%16,yy,z%16),'minecraft:air')
    if at(y-1)!='minecraft:tuff' or not all(at(yy)=='minecraft:air' for yy in range(y,HEIGHT+2)):
        raise ValueError('historical non-home Archive fall shaft does not land on the exact dry tuff roof')
    archive=dict(release=[x+.5,HEIGHT,z+.5],deathFloorFeet=[x+.5,y,z+.5],floor=at(y-1),
                 fallDepth=HEIGHT-y,clearY=[y,HEIGHT+1],centerOnly=True,maxHorizontalDriftEachAxis=MARGIN,
                 region=region,regionSha256=region_sha)
    if any(home['home']==archive['deathFloorFeet'] for home in items):
        raise ValueError('historical test death and realm return must be distinct')
    return {'nativeColumns':items,'usedArchiveColumn':archive,'directHomeColumnsOfflineOnly':True,
            'stockFallDamage':True,'stockManualRespawn':True,
            'geometrySha256':marker['geometry'],'nativeGameplayTested':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('root',type=Path)
    print(json.dumps(verify(p.parse_args().root),sort_keys=True))
