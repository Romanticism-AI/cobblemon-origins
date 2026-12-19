"""Private exact fixture override for the existing Mage Burst; no stat changes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import io

BASE_SHA='4338897d5f2ec4f6f3a62ad1dd09e492812f7c28ba9943d193a990b26be33291'
NS='origins_canonical_drills'
ROOT=f'data/{NS}/function/'
TAG='owad.mage_burst_exact'


def build(base):
    raw=base.read_bytes()
    if sha256(raw).hexdigest()!=BASE_SHA:
        raise ValueError('expected exact reviewed base Drills ZIP')
    with ZipFile(io.BytesIO(raw)) as z:
        files={n:z.read(n).decode() for n in z.namelist()}
    def fn(name): return ROOT+name+'.mcfunction'
    role=files[fn('role/4')]
    trace=files[fn('trace')]
    impact=files[fn('impact')]
    anchor='scoreboard players set @s owad_cool 180'
    if role.count(anchor)!=1 or 'owad_power 3' not in role:
        raise ValueError('existing Mage effect changed')
    pick=('@e[type=minecraft:husk,tag=owad.frostpine_dummy,'
          'nbt={NoAI:1b,DeathLootTable:"minecraft:empty",DeathTime:0s},'
          'x=-1294.5,y=105,z=-446.5,distance=..0.85]')
    clear=f'tag @e[type=minecraft:husk,tag={TAG}] remove {TAG}'
    guard='execute unless function '+NS+':bound_cast run return 0'
    if role.count('function '+NS+':trace')!=1 or not trace.startswith(guard) or not impact.startswith(guard):
        raise ValueError('existing cast/ray guards changed')
    admission=[
        clear,
        'scoreboard players set @s owad_valid 0',
        f'execute store result score @s owad_valid if entity {pick}',
        ('execute unless score @s owad_valid matches 1 run tellraw @s '
         '{"text":"Burst Drill needs exactly one live practice target on its marked Frostpine pad.","color":"yellow"}'),
        'execute unless score @s owad_valid matches 1 run scoreboard players set @s owad_outcome 4',
        'execute unless score @s owad_valid matches 1 run return 0',
        f'tag {pick} add {TAG}',
    ]
    files[fn('role/4')]=role.replace(anchor,'\n'.join([*admission,anchor])).replace(
        'function '+NS+':trace','function '+NS+':mage_target/trace')+clear+'\n'
    mage=lambda source:source.replace(guard,guard+'\nexecute unless score @s owzp_class matches 4 run return 0',1).replace(
        'tag=owad.frostpine_dummy,','tag=owad.frostpine_dummy,tag='+TAG+',')
    files[fn('mage_target/trace')]=mage(trace).replace(NS+':trace',NS+':mage_target/trace').replace(NS+':impact',NS+':mage_target/impact')
    files[fn('mage_target/impact')]=mage(impact)
    return files


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,required=True); p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    files=build(a.base)
    with ZipFile(a.out,'x') as z:
        for name,body in sorted(files.items()):
            z.writestr(ZipInfo(name,(2026,1,1,0,0,0)),body,compress_type=ZIP_DEFLATED)
