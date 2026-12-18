"""Read-only Frostiron recovery Stage V2 item-parking fixture. Never writes terrain."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

from articuno_guardian_seats import state, read_blocks

HOSTED='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
TOSS=(-1284.5,105,-435.5)
WITNESS=(-1287.5,105,-435.5)
# All possible landing columns in controlled corridor, including setup feet.
FLOOR=tuple((x,105,z) for x in range(-1288,-1279) for z in (-437,-436,-435))


def report(archive):
    with archive.open('rb') as source:
        if sha256(source.read()).hexdigest()!=HOSTED:
            raise ValueError('requires exact untouched 865e rehearsal')
    regions,_,_=state(archive)
    read=read_blocks(archive,regions)
    columns={}
    for x,y,z in FLOOR:
        column=[read((x,i,z)) for i in range(y-1,y+3)]
        if column!=['minecraft:andesite','minecraft:air','minecraft:air','minecraft:air']:
            raise ValueError('parking cell changed: '+str((x,y,z)))
        columns[f'{x},{y},{z}']=column
    return {'schema':'origins/frostiron-escrow-pocket/v3','source_sha256':HOSTED,
            # Landing occupies only audited columns on the owner side of the witness.
            # The saved original tossed stack landed in the x=-1285 column.
            'landing_cells':[f'{x},{y},{z}' for x,y,z in FLOOR if x>=-1285],
            'feet_y':105,'item_half_width':.125,'landing_y_tolerance':.06,
            'toss':TOSS,'passive_witness':WITNESS,'fixed_facing_delta':[3,-.7,0],
            'floor_columns':columns,'region_members':{k:v for k,v in regions.items() if k=='region/r.-3.-1.mca'},
            'mutates_world':False,'native_escrow_observed':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    b=(json.dumps(report(a.archive),sort_keys=True,indent=2)+'\n').encode()
    with a.out.open('xb') as stream:stream.write(b)
    print(sha256(b).hexdigest())
