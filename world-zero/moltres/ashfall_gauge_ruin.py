"""A hand-authored abandoned runoff gauge on the new Scoria plateau.

Separate additive review, no encounter, quest or resource activation.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
from scoria_runoff_basin import BASE,NAMES,read_region,records,write_packets,zip_item,walk,req
from scoria_runoff_basin import sha

SOURCE='f273ec87175a3fd75d5a17342a41aa0f03dee69c596a315b2b8d3ff4ef8479d1'
REGION='region/r.-3.1.mca'
OLD_REGION='d45ce6e915134298a30cf16274eb4dd0167acd8a00ad68ee86f3b100e60d8b9d'
X,Z,Y=-1256,844,96
# Manual local plan: 27x19 raised deck, 21x13 instrument hall.
# N is the exposed wash-facing elevation, south is the sheltered service exit.
DOORS=((0,-6),(0,6))
WALL='tuff_bricks'
TRIM='polished_tuff'
BASEMENT='cobbled_deepslate'


def design(ground):
    tops={}
    for (x,y,z),m in ground.items():tops[x,z]=max(y,tops.get((x,z),-64))
    add={};floorcols=set()
    def block(x,y,z,m):
        p=(X+x,y,Z+z)
        req(p not in ground,'ruin overlaps extant voxel')
        add[p]=m
    # Stepped terrace base: no flattened hill or removed block. Foundation
    # is buried to the actual old terrain; paving follows architecture axes.
    for x in range(-13,14):
        for z in range(-9,10):
            top=tops.get((X+x,Z+z))
            req(top in (94,95),'reviewed plateau no longer has the dry foundation')
            floorcols.add((X+x,Z+z))
            for y in range(top+1,Y):
                block(x,y,z,BASEMENT)
            m=('polished_andesite' if abs(x)<=2 else 'polished_tuff' if abs(x)==3 else
               'deepslate_bricks' if abs(x)==13 or abs(z)==9 else 'stone_bricks')
            block(x,Y,z,m)
    # Open approach treads precisely one block below the plinth.
    for z in (-10,10):
        for x in (-1,0,1):
            h=tops.get((X+x,Z+z))
            req(h in (94,95),'expected dry approach')
            if h==94:block(x,95,z,'polished_tuff')
            floorcols.add((X+x,Z+z))
    # Front/rear wall sections and symmetric gateway. The low opening
    # narrows in real block steps, giving a recognisable masonry arch.
    for z in (-6,6):
        for x in range(-10,11):
            for h in range(1,8):
                if (abs(x)<=2 and h<=4) or (abs(x)<=1 and h<=5) or (x==0 and h==6):continue
                if abs(x) in (6,7) and 3<=h<=4:continue  # two deliberate slit pairs
                if z==6 and x in (-10,-9,-8) and h>=5:continue # collapsed west corner
                m=('deepslate_bricks' if h==1 else TRIM if h in (2,7) or (abs(x)==3 and h<=5) else WALL)
                block(x,Y+h,z,m)
    # Two side walls, with real sight/open service apertures.
    for x in (-10,10):
        for z in range(-5,6):
            for h in range(1,7):
                if abs(z)<=1 and h in (3,4):continue
                if x==-10 and z>=3 and h>=4:continue
                block(x,Y+h,z,TRIM if h in (2,6) else WALL)
    # Interior load-bearing piers, crossbar, and two surviving beam bays.
    for x in (-4,4):
        for z in (-2,3):
            for h in range(1,8):block(x,Y+h,z,'smooth_basalt' if h in (1,7) else 'polished_tuff')
    for x in range(-9,10):
        for z in (-2,3):
            if z==3 and x<0:continue # broken span on western side
            block(x,Y+8,z,'stripped_spruce_log')
    # Machinery on the sheltered eastern bay: two stone channels with an
    # old copper gauge head held by an actual masonry support; no free props.
    for z in range(-4,5):
        for x in (6,8):
            block(x,Y+1,z,'deepslate_bricks')
    for x in (5,9):
        for h in range(1,5):block(x,Y+h,0,'polished_tuff' if h==4 else WALL)
    for x in range(5,10):block(x,Y+5,0,'smooth_basalt')
    for h in range(3,6):block(7,Y+h,0,'copper_block')
    # Retained western landing and two rows of fallen/abandoned material
    # against the actual damaged corner, kept outside the walker aisle.
    for x,z,h in ((-8,4,1),(-9,4,1),(-9,5,2),(-8,5,1),(-7,5,1)):
        for lift in range(1,h+1):block(x,Y+lift,z,'cobbled_deepslate')
    # Wash-facing masonry buttresses give the facade real thickness;
    # surviving external gauge arm gives this ruin a readable purpose.
    for x in (-4,4):
        for z in (-8,-7):
            for h in range(1,3 if z==-8 else 7):
                block(x,Y+h,z,'deepslate_bricks' if h==1 else 'polished_tuff' if h==2 or h==6 else WALL)
    for x in (-9,9):
        for h in range(1,4 if x==-9 else 6):
            block(x,Y+h,7,'deepslate_bricks' if h==1 else 'polished_tuff')
    # Open runoff measuring frame on the right deck. The hanging copper
    # element is suspended from a beam, anchored to its two load-bearing
    # pillars, and aligned over a raised dark stone collecting channel.
    for x in (8,12):
        for z in (-9,-8,-7):
            block(x,Y+1,z,'deepslate_bricks')
        for h in range(2,8):
            block(x,Y+h,-8,'smooth_basalt' if h not in (2,7) else 'polished_tuff')
    for x in range(8,13):block(x,Y+8,-8,'stripped_spruce_log')
    for h in range(4,8):block(10,Y+h,-8,'copper_block')
    for x in (9,10,11):block(x,Y+1,-8,'smooth_basalt')
    # Raised lintel/crest: two surviving pitched shoulders and a fractured
    # upper centre. The roof is open elsewhere, reflecting abandonment.
    for z in (-6,-5):
        for x in range(-9,10):
            h=8+max(0,(8-abs(x))//3)
            for j in range(8,h+1):
                block(x,Y+j,z,'deepslate_bricks' if j==h else WALL)
    for z in range(-5,6):
        for x in range(4,10):
            if z>1 and x<7:continue
            h=8+(9-x)//3
            block(x,Y+h,z,'deepslate_bricks')
    return add,floorcols


def build(basin,base,out):
    req(sha(basin.read_bytes())==SOURCE and sha(base.read_bytes())==BASE,'exact Scoria V2 and canonical source required')
    with ZipFile(basin) as z,ZipFile(base) as historical:
        raw=z.read(REGION)
        req(sha(raw)==OLD_REGION,'wrong plateau region')
        proof=json.loads(z.read('Scoria-Runoff-Basin-Proof.json'))
        ground={p:m for i,n in enumerate(NAMES) for p,m in read_region(z.read(n),i-3,1).items()}
        original=read_region(historical.read(REGION),-3,1)
    add,site=design(ground)
    old_cols={p[::2] for p in original}
    req(not site&old_cols and not ground.keys()&add.keys(),'touches original columns or blocks')
    witness={tuple(p)[::2] for k in ('to_scoria','to_cinderline_bound_ashford') for p in proof['retreats'][k]}
    req(not {p[::2] for p in add}&witness,'ruin blocks signed retreat')
    after=ground|add
    start=tuple(proof['retreats']['from_basin']);entry=(X,Y+1,Z-6);exit=(X,Y+1,Z+6);hall=(X,Y+1,Z)
    public=walk(after,start,entry);cross=walk(after,entry,exit);inner=walk(after,entry,hall)
    req(public and cross and inner,'gauge hall or public approach is not physically reachable')
    req(all((x,y+j,z) not in after for path in (public,cross,inner) for x,y,z in path for j in (0,1,2)),'blocked dry height')
    data,_=write_packets(raw,records(raw),add)
    req(read_region(data,-3,1)=={p:m for p,m in after.items() if p[0]//512==-3},'native voxel readback differs')
    receipt={'schema':'origins/ashfall-gauge-ruin/1','source':SOURCE,'region':REGION,'priorRegion':OLD_REGION,'candidateRegion':sha(data),
             'addedVoxels':len(add),'newSurfaceColumns':0,'basin_to_entry_steps':len(public)-1,'entry_to_exit_steps':len(cross)-1,
             'entry_to_hall_steps':len(inner)-1,'entry':entry,'exit':exit,'physicalHall':True,'oldBlocksChanged':0,
             'signedRetreatsChanged':0,'activation':False,'visualApproval':False}
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,data);zip_item(z,'Ashfall-Gauge-Proof.json',(json.dumps(receipt,indent=2,sort_keys=True)+'\n').encode())
    return receipt|{'archive':sha(out.read_bytes())}

def codec_archive(candidate,out):
    with ZipFile(candidate) as z:
        raw=z.read(REGION);receipt=json.loads(z.read('Ashfall-Gauge-Proof.json'))
    req(sha(raw)==receipt['candidateRegion'] and receipt['source']==SOURCE,'wrong gauge comparison')
    chunks=len(records(raw));voxels=len(read_region(raw,-3,1))
    manifest={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':{REGION:{'chunks':chunks,'dry_blocks':voxels,'sha256':sha(raw)}},
              'terrain_chunks':chunks,'dry_blocks':voxels}
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,raw);zip_item(z,'geometry-receipt.json',json.dumps(manifest,sort_keys=True).encode())
        zip_item(z,'README.txt',b'Native geometry decoder fixture only.')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('basin','base','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--codec-out',type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.basin,a.base,a.out),indent=2))
    if a.codec_out:codec_archive(a.out,a.codec_out)
