"""Isolated exact nine-field geometry + original canonical Fabric rehearsal, dry only."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from stage_private_five_fields_fabric import SOURCE, assemble, exact, need
from stage_private_six_fields_fabric import REGIONS as SIX_REGIONS, SIGNED as SIX_SIGNED, STRUCTURE as SIX_STRUCTURE

GEO='dcc93f931673ec3a8b7ffc962b7d5f084faa3ffcd5d0b6fdd1073594037496f7'
PARENT='2c0826cc3acdbebb8b9313bec5d7fa79443935b4ee85d18fe5bbdc567747a4c2'
PROOF='774595647fe434b753a7ed7033977b2ac016c24f81567c482102db3328a7b069'
SLAGVEIL_OVERLAY='6156819c23d83212155da9653a96649bf76ac8ed785b82f8297fbe9129daf34f'
MARKER='Nine-Field-Fabric-Preflight.json'
SLAG='region/r.-2.4.mca'
KETTLE='region/r.-4.-3.mca'
LEE='region/r.1.0.mca'
REGIONS={
    **SIX_REGIONS,
    SLAG:('273dbf8ab5e35e676043e44a483eb0adbf2602a478c42c4fab113aa4136a9c02',
          '23a68370f082c8b1739b2a4ea0e2b77330ab2b39d013e2c364194aac58fde49b'),
    KETTLE:('beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d',
            '3b63b434bbc971efdc632f921177fb8ed46dc02b8b0cc443f3cad1e7ca90efbe'),
    LEE:('bc8a1b4439dc84ca9daab6dcf3a13f16051bb0f229bb8252a8b7dfeb9c5cfb68',
         '6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9'),
}
# Exact archive-based offline witnesses become real loaded support/clearance
# and material commands only if the sealed runtime is separately launched.
SIGNED=(
    ('kettlecut_old_moraine_contact',(-1990,99,-1310),'calcite'),
    ('kettlecut_old_iceglass_contact',(-1962,124,-1440),'tuff'),
    ('kettlecut_low_channel',(-1947,93,-1348),'tuff'),
    ('kettlecut_high_calcite_rim',(-1905,120,-1338),'andesite'),
    ('kettlecut_gauge_stance',(-1924,93,-1378),'tuff'),
    ('slagveil_old_west_contact',(-732,139,2304),'terracotta'),
    ('slagveil_old_east_contact',(-630,143,2298),'terracotta'),
    ('slagveil_low_prospect',(-686,132,2226),'tuff'),
    ('slagveil_high_rim',(-745,155,2194),'polished_tuff'),
    ('leegrass_old_north_contact',(736,72,374),'clay'),
    ('leegrass_old_south_contact',(731,71,434),'clay'),
    ('leegrass_loom_stance',(783,72,410),'andesite'),
    ('leegrass_preserved_bed',(755,72,405),'moss_block'),
    ('leegrass_preserved_retreat',(761,71,405),'moss_block'),
)
STRUCTURE=(
    ('kettlecut_gauge_calcite',(-1923,94,-1378),'calcite'),
    ('slagveil_prospect_copper',(-686,133,2218),'copper_block'),
    ('slagveil_rim_obsidian',(-743,158,2198),'obsidian'),
    ('leegrass_original_loom_copper',(790,76,413),'copper_block'),
)
PALETTES={n:{'extra_dry':{'moss_block'},'persistent_spruce':True} for n in (KETTLE,LEE)}


def stage(archive,geometry,proof,cache,config,root):
    exact(archive,SOURCE);exact(geometry,GEO)
    p=json.loads(exact(proof,PROOF))
    need(p['source']==PARENT and p['overlay']==SLAGVEIL_OVERLAY and p['archive']==GEO and p['regionReplaced']==SLAG
         and p['changedRegion']==REGIONS[SLAG][1] and p['unchangedRegions']==41 and p['unchangedReadme'] is True
         and p['baseWorldUntouched'] is True and p['nativeGameplayVerified'] is False,
         'Exact eight-to-nine composition ancestry or policy differs')
    with ZipFile(geometry) as z:
        doc=json.loads(z.read('geometry-receipt.json'))
        names=z.namelist()
        need(len(names)==44 and set(names)=={'README.txt','geometry-receipt.json',*doc['regions']} and
             (doc['terrain_chunks'],doc['dry_blocks'])==(5012,5583281) and len(doc['regions'])==42,
             'Unexpected geometry scope, extent or non-terrain member')
    return assemble(archive,geometry,cache,config,root,geometry_pin=GEO,parent=PARENT,region_pins=REGIONS,
                    marker=MARKER,schema='origins/private-nine-field-fabric-stage/1',
                    extra_signed=SIX_SIGNED+SIGNED,extra_structure=SIX_STRUCTURE+STRUCTURE,
                    extra_palettes=PALETTES)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('archive','geometry','proof','cache','config','root'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(stage(**vars(p.parse_args())),indent=2,sort_keys=True))
