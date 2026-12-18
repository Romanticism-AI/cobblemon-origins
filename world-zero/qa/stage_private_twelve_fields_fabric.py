"""Create an exact closed twelve-field Fabric rehearsal without starting it."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from stage_private_five_fields_fabric import SOURCE,assemble,exact,need
from stage_private_nine_fields_fabric import REGIONS as NINE,SIGNED,STRUCTURE,PALETTES
from stage_private_six_fields_fabric import SIGNED as SIX_SIGNED,STRUCTURE as SIX_STRUCTURE
from compose_private_twelve_fields import PACKS,TEN

GEO='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
MARKER='Twelve-Fields-Fabric-Preflight.json'
R='region/r.4.-1.mca'
FIRE,WIN=[p[1] for p in PACKS]
RAIN_OLD='d70e7bf66621eed1e12b3a590981d69a451d2b9f4fecec4bc01060fb7786acfc'
RAIN_NEW='03670914fa08d6925c96308a75b5b24e889712522c2a664e5aec5a91cf0c332d'
REGIONS={**NINE,R:(RAIN_OLD,RAIN_NEW),FIRE:(NINE[FIRE][0],PACKS[0][3]),WIN:(PACKS[1][2],PACKS[1][3])}
NEW_SIGNED=(
 ('rainwake_old_north_contact',(2446,124,-310),None),
 ('rainwake_old_south_contact',(2468,122,-215),None),
 ('rainwake_sheltered_swale',(2396,116,-265),None),
 ('rainwake_rim_gauge_stance',(2336,142,-271),None),
 ('firedrain_old_east_road',(-935,101,598),None),
 ('firedrain_old_west_road',(-980,98,585),None),
 ('firedrain_welded_ash_lee',(-954,100,548),None),
 ('firedrain_fracture_rim',(-945,126,530),None),
 ('winnow_old_west_road',(-1487,93,-587),None),
 ('winnow_old_east_road',(-1464,93,-579),None),
 ('winnow_shadow_berm',(-1482,83,-643),None),
 ('winnow_windline',(-1465,102,-650),None),
)
NEW_STRUCTURE=(
 ('rainwake_low_moss',(2394,115,-265),'moss_block'),
 ('rainwake_rim_copper',(2340,145,-264),'copper_block'),
 ('firedrain_lee_blackstone',(-954,106,558),'blackstone'),
 ('firedrain_rim_calcite',(-945,125,536),'calcite'),
 ('winnow_berm_stone',(-1463,87,-639),'stone'),
 ('winnow_windline_tree',(-1478,101,-649),'spruce_leaves'),
)


def stage(archive,geometry,cache,config,root):
    exact(archive,SOURCE);exact(geometry,GEO)
    with ZipFile(geometry) as z:
        doc=json.loads(z.read('geometry-receipt.json'))
        need((len(doc['regions']),doc['terrain_chunks'],doc['dry_blocks'],doc['dry_columns'])==
             (42,5109,5786765,835406) and sorted(z.namelist())==
             sorted({'README.txt','geometry-receipt.json',*doc['regions']}),
             'twelve-field terrain archive does not match its geometry-only scope')
    return assemble(archive,geometry,cache,config,root,geometry_pin=GEO,parent=TEN,region_pins=REGIONS,
                    marker=MARKER,schema='origins/private-twelve-fields-fabric-stage/1',
                    extra_signed=SIX_SIGNED+SIGNED+NEW_SIGNED,extra_structure=SIX_STRUCTURE+STRUCTURE+NEW_STRUCTURE,
                    extra_palettes={**PALETTES,R:{'extra_dry':{'moss_block'},'persistent_spruce':True},
                                    WIN:{'extra_dry':{'moss_block'},'persistent_spruce':True}})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','geometry','cache','config','root'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(stage(**vars(p.parse_args())),indent=2,sort_keys=True))
