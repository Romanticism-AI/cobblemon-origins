"""Canonical Emberwell court on the sheltered flank, clear of Redwater and Ashford."""
from hashlib import sha256
from math import hypot
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from moltres.ashford_channel import START, independent_walk
from moraine_approach import unpack

OLD=(-896,98,614)
LIP=(-896,98,615)
PAD=(-896,104,673)
WELL=(-896,104,690)
ENTRY=(-896,101,640)
SIDE=(-883,104,665)


def construct(raw,ashford,redwater):
    before={}
    for folder, pattern in ((ashford,'*.json'),(redwater,'redwater_*.json')):
        for src in sorted(folder.glob(pattern)):
            content=json.loads(src.read_text())
            if content.get('schema')!='origins.world-zero.sparse-job.v1':
                continue
            if content['mask_sha256']!=sha256(raw).hexdigest():
                raise ValueError('Mismatched older Emberwell terrain')
            data=unpack(content)
            if before.keys() & data.keys():
                raise ValueError('Prior Emberwell placements overlap')
            before.update(data)
    if len(before)!=387226:
        raise ValueError(f'Expected exact Ashford and Redwater geometry, got {len(before)} voxels')
    cols={(x,z) for x,y,z in before}
    delta={}
    def put(x,y,z,b):
        if (x,z) not in cols:
            delta[x,y,z]=b
    # Basalt cinders give way to a red-paved well trench. Leave the north
    # canyon route alone and build in the sheltered saddle to the south.
    for z in range(615,694):
        for x in range(-915,-877):
            dx=x+896
            foot=98+min(6,(z-615)//7)
            apron=abs(dx)<=min(7,2+(z-615)//5) and z<663
            plaza=hypot(dx*.81,z-671)<14 or (abs(dx)<7 and 668<=z<=691)
            spur=-896<=x<=-882 and 662<=z<=668
            if not (apron or plaza or spur):
                continue
            face='terracotta' if abs(dx)<4 else 'andesite'
            if abs(dx)<=2 and abs(z-PAD[2])<=2:
                face='polished_tuff'
            elif plaza and (z%7==0 or (abs(dx)>5 and x%3==0)):
                face='blackstone' if abs(dx)>7 else 'smooth_basalt'
            for y in range(foot-7,foot):
                put(x,y,z,face if y==foot-1 else ('tuff' if (y+z//7)%6==0 else 'basalt'))

    # Three curved braces below a slatted heat shield. The high apex and
    # side lightwells are distinct from Stillwing's single stone lintel.
    for z in (641,648,654):
        for dx in (-5,-4,4,5):
            x=-896+dx
            for y in range(102,111):
                put(x,y,z,'blackstone' if y<105 else 'smooth_basalt')
        for dx in range(-5,6):
            y=112-abs(dx)//2
            for offset in (-1,0):
                put(-896+dx,y+offset,z,'terracotta' if offset==0 else 'smooth_basalt')
    for z in range(641,655):
        if z%3!=2:
            for dx in (-7,-6,6,7):
                put(-896+dx,110,z,'dark_oak_planks')
    # An abandoned dry well at the far wall; no fluids, mining, boss or
    # activated marker. Copper inlays are visual, not resource nodes.
    for x in range(-909,-884):
        for z in range(676,690):
            a,b=x+896,z-684
            r=hypot(a*.9,b)
            if 5.8<r<=7.1 and z>679:
                for y in range(104,108):
                    put(x,y,z,'blackstone' if y==104 else
                        ('copper_block' if y==107 and (x+z)%5==0 else 'smooth_basalt'))
    for x in range(-902,-890):
        if abs(x+896)>2:
            for y in range(104,110):
                put(x,y,691,'terracotta' if y>=107 else 'basalt')

    final={**before,**delta}
    for x in range(PAD[0]-2,PAD[0]+3):
        for z in range(PAD[2]-2,PAD[2]+3):
            if final.get((x,PAD[1]-1,z))!='polished_tuff' or                any((x,PAD[1]+h,z) in final for h in range(4)):
                raise ValueError('Unsafe Emberwell 5x5 arrival pad')
    walk=independent_walk(final,PAD,START,[OLD,LIP,ENTRY,SIDE,WELL])
    back=independent_walk(final,START,PAD,[OLD,LIP,ENTRY,SIDE,WELL])
    if walk['shortest_four_neighbour_steps']!=back['shortest_four_neighbour_steps']:
        raise ValueError('The Emberwell court has a one-way contact')
    if {(x,z) for x,y,z in delta}&cols:
        raise ValueError('Emberwell would overwrite old terrain')
    return dict(schema='origins.world-zero.emberwell-court.v1',realm='moltres',name='Emberwell Sanctuary',
                installed=False,activated=False,arrival=PAD,court_size=[5,5],old_contact=[OLD,LIP],
                dry_well=WELL,gate=ENTRY,lookout=SIDE,walk=walk,return_path=back,
                block_count=len(delta)),delta
