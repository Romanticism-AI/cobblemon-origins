"""Exact newer six-field Cistern Outwash terrain; separate Fabric staging proof."""
import argparse
import json
from pathlib import Path
from stage_private_five_fields_fabric import (
    SOURCE, GEO as FIVE, REGIONS as OLD_REGIONS, exact, need, assemble,
)

GEO='fd095768747ab27f5d3d03ed908acb0aee3e1be496d3d274ee9541fe72aadf9a'
PROOF='e0e13bdaa7b7544688b0ef97bcb250667f50ff3a464e6292d38d01295e97cdc7'
OUTWASH='72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d'
MARKER='Six-Field-Fabric-Preflight.json'
REGION='region/r.-2.1.mca'
REGIONS={**OLD_REGIONS,REGION:('2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126',
                             '7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f')}
# Pinned isolated proof: original existing road contacts; dry low route
# crossing (+ the signed original coordinates in the hand-authored weir).
SIGNED=(('outwash_old_east_road',(-879,104,673),None),
        ('outwash_old_west_road',(-905,104,682),None),
        ('outwash_split_weir_footing',(-853,87,757),None))
STRUCTURE=(('outwash_split_weir_sill',(-866,92,759),'polished_andesite'),
           ('outwash_split_weir_copper',(-866,91,759),'copper_block'),
           ('outwash_split_weir_calcite',(-857,88,759),'calcite'))

def stage(archive,geometry,proof,cache,config,root):
    exact(archive,SOURCE)
    exact(geometry,GEO)
    p=json.loads(exact(proof,PROOF))
    need(p['sourceArchive']==FIVE and p['resultArchive']==GEO and p['changedRegion']==REGION
         and p['resultRegion']==REGIONS[REGION][1] and p['sourceRegion']==REGIONS[REGION][0]
         and p['unchangedFromFiveFields']==41 and p['outwashArchive']==OUTWASH
         and p['officialOfflineMojang'] is True and p['publicLaunch'] is False
         and p['runtimeOrWorldMetadataIncluded'] is False and p['nativeAuthentication'] is False,
         'Cistern Outwash composition lineage or launch policy differs')
    return assemble(archive,geometry,cache,config,root,geometry_pin=GEO,parent=FIVE,region_pins=REGIONS,
                    marker=MARKER,schema='origins/private-six-field-fabric-stage/1',
                    extra_signed=SIGNED,extra_structure=STRUCTURE)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','geometry','proof','cache','config','root'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(stage(**vars(p.parse_args())),indent=2,sort_keys=True))
