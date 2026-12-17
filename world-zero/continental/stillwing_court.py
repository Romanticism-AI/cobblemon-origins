"""Canonical Stillwing arrival court geometry. No selectors, teleports or realm activation."""
from argparse import ArgumentParser
from hashlib import sha256
from math import hypot
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from moltres.ashford_channel import independent_walk
from sparse_world import bounded_read
from freight_and_outwash import job_for
from moraine_approach import START as APPROACH, unpack
from moraine_seam import cross

OLD=(-1237,112,-502)
LIP=(-1236,112,-502)
PAD=(-1176,116,-502)
PORTAL=(-1202,115,-502)
CROWN=(-1161,116,-502)
LOOK=(-1190,116,-486)


def build_geometry(raw, trail_dir):
    old={}
    receipt=json.loads((trail_dir/'Stillwing-Moraine-Approach-Proof.json').read_text())
    if tuple(receipt['from_feet'])!=APPROACH:
        raise ValueError('Unexpected previous Stillwing departure anchor')
    for tag, proof in receipt['jobs'].items():
        config=json.loads((trail_dir/f'{tag}.json').read_text())
        pack=trail_dir/tag/'ORIGINS-Sparse-Terrain-Job.zip'
        if config['mask_sha256']!=sha256(raw).hexdigest() or sha256(pack.read_bytes()).hexdigest()!=proof['sha256']:
            raise ValueError('A previous placement no longer matches its exact receipt')
        old.update(unpack(config))
    occupied={(x,z) for x,y,z in old}
    plan={}
    def put(x,y,z,mat):
        if (x,z) not in occupied:
            plan[x,y,z]=mat
    course={**cross((LIP,(-1229,112,-502),(-1219,113,-502),(-1212,114,-502),
               PORTAL,(-1196,116,-502),PAD,CROWN)),
            **cross(((-1190,116,-502),LOOK))}
    # A snow-shadow receiving court rather than a flat rectangular spawner.
    # The downstream rill opens after the twin gate, and hewn crown rooms
    # retain a broad square only on the protected respawn pad.
    for x in range(-1236,-1157):
        for z in range(-520,-480):
            rx=x+1180; rz=z+502
            court=hypot(rx*.72,rz)<=15.5 or (-1195<=x<=-1165 and abs(rz)<=10)
            approach_width=3 if x<-1218 else 6
            stair=z in range(-502-approach_width,-501+approach_width) and x<=-1195
            viewing=(-1194<=x<=-1186 and -502<=z<=-484)
            if not (court or stair or viewing or (x,z) in course):
                continue
            adjacent=course.get((x,-502),116)
            top=(115 if court or viewing else adjacent-1)
            if (x,z) in course:top=course[x,z]-1
            face='polished_tuff' if not court or abs(rz)<=2 else 'andesite'
            if court and abs(rz)>7 and (z-x)%11<2:
                face='calcite'
            if abs(x-PAD[0])<=2 and abs(z-PAD[2])<=2:
                face='polished_andesite'
            for y in range(top-5,top+1):
                put(x,y,z,face if y==top else ('andesite' if y==top-1 else 'stone'))

    # Twin relief shoulders carry a narrow continuous lancet over the
    # entrance. The bird lintel widens outward rather than using generic
    # square towers. Each the snowcap's teeth stays above safe headroom.
    for x in range(-1205,-1199):
        for z in (*range(-509,-505),*range(-498,-494)):
            for y in range(114,123):
                if abs(z+502)>5 or y<121:
                    put(x,y,z,'tuff' if y<119 else 'polished_tuff')
    for z in range(-507,-496):
        h=125-abs(z+502)//2
        for x in range(-1204,-1200):
            for y in range(h-2,h+1):
                put(x,y,z,'andesite' if y<h else 'calcite')
    for side in (-1,1):
        # Alternating sill, pier and arcade visual rhythm on either side.
        for x in range(-1195,-1163):
            margin=10 if x<-1170 else 7
            z=-502+side*margin
            for y in range(116,119+(x%6 in (0,1))):
                put(x,y,z,'polished_tuff' if y==117 else 'tuff')
            if (x+5)%7 in (1,2):
                for y in range(119,124):
                    put(x,y,z,'calcite' if y==123 else 'andesite')
        # Steps of a winged stone relief on the east wall, open beneath.
        for k in range(7):
            z=-502+side*(k+1)
            for y in range(124-k//2,127-k//2):
                put(-1162,y,z,'snow_block' if y==126-k//2 else 'calcite')
    for z in (-507,-505,-499,-497):
        for y in range(116,124):
            put(-1162,y,z,'andesite')
    for z in range(-505,-498):
        for y in range(124,128):
            put(-1162,y,z,'polished_tuff' if z==-502 else 'calcite')

    world={**old,**plan}
    for x in range(PAD[0]-2,PAD[0]+3):
        for z in range(PAD[2]-2,PAD[2]+3):
            if world.get((x,PAD[1]-1,z))!='polished_andesite' or                any((x,PAD[1]+h,z) in world for h in range(4)):
                raise ValueError('Blocked or uneven arrival pad')
    fwd=independent_walk(world,PAD,APPROACH,[PORTAL,LIP,OLD,LOOK,CROWN])
    rev=independent_walk(world,APPROACH,PAD,[PORTAL,LIP,OLD,LOOK,CROWN])
    if fwd['shortest_four_neighbour_steps']!=rev['shortest_four_neighbour_steps']:
        raise ValueError('Arrival court has a one-way step')
    if {(x,z) for x,y,z in plan}&occupied:
        raise ValueError('Arrival model would overwrite the previous approach')
    proof=dict(installed=False,activated=False,schema='origins.world-zero.stillwing-court.v1',
               realm='articuno',name='Stillwing Sanctuary',arrival=PAD,court_size=[5,5],
               departure=APPROACH,west_contact=[OLD,LIP],block_count=len(plan),
               designer_direction='Heath and Snowline Procession',
               forward=fwd,return_path=rev,east_threshold_unlinked=CROWN)
    return proof,plan


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for arg in ('mask','approach','out'):
        p.add_argument('--'+arg,type=Path,required=True)
    a=p.parse_args();raw=bounded_read(a.mask)
    report,data=build_geometry(raw,a.approach)
    a.out.mkdir(parents=True,exist_ok=True)
    (a.out/'Stillwing-Court-Sparse-Job.json').write_text(json.dumps(job_for('articuno','stillwing_court',data,raw),separators=(',',':'))+'\n')
    (a.out/'Stillwing-Court-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
