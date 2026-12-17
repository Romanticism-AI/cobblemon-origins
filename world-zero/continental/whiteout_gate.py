"""Additive production-intent Whiteout Roost threshold; offline macro terrain only."""
import argparse
from collections import deque
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path

from freight_and_outwash import job_for, vox_walk
from moraine_approach import unpack
from whiteout_cirque import WHITEOUT

# Local frame translated from the actual macro route termination. x is inward;
# z is right from the player's perspective. No Lab points or spawn flags.
END=(34,0,0)
READER=(-5,0,0)
GATE=(8,0,0)
COURT=(26,0,0)
CORE=(34,0,0)
BOUNDS=(0,34,-8,7,-11,17) # min/max x, z, y relative to macro feet
NAMES={'anchor':'Whiteout Roost Approach','gate':'Whiteout Roost Threshold',
       'court':'Leeward Court','inner':'Roost Interior Socket'}
GROUND={'stone','tuff','calcite','polished_andesite','andesite','polished_tuff','deepslate_bricks','packed_ice','snow_block'}

def world(local):
    return tuple(a+b for a,b in zip(local,WHITEOUT))


def authored(existing):
    delta={}; skipped=set()
    def put(x,y,z,m):
        x0,x1,z0,z1,y0,y1=BOUNDS
        assert x0<=x<=x1 and y0<=y<=y1 and z0<=z<=z1,(x,y,z)
        p=world((x,y,z))
        if p in existing:
            skipped.add(p)
        else:delta[p]=m

    def box(x0,x1,y0,y1,z0,z1,m):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                for y in range(y0,y1+1):put(x,y,z,m)

    # Continuous three-full-block core. No stairs/slab/player-foot ambiguity.
    for x in range(35):
        w=1 if x<7 else 2
        if 18<=x<=29:w=3
        for z in range(-w,w+1):
            # Bridge foundation socket where the inherited shoulder thins.
            for y in range(-11,-1):
                put(x,y,z,'tuff' if y in (-8,-4) else 'stone')
            put(x,-1,z,'polished_tuff' if abs(z)==w else 'andesite')

    # Existing cirque banks north are borrowed; only the lee-facing hem receives
    # authored compact rock shapes. Descending broken silhouette, not a gate arch template.
    for x,z0,z1,height in [
        (5,-7,-4,12),(6,-7,-4,14),(7,-7,-4,15),(8,-7,-4,16),
        (9,-8,-4,17),(10,-8,-4,17),(11,-8,-4,16),(12,-7,-4,14),
        (13,-6,-4,12),(14,-6,-4,11),(15,-6,-4,10),(16,-5,-4,9),
        (17,-5,-4,9),(18,-5,-4,8),(19,-5,-4,7),(20,-5,-4,7),
        (21,-6,-4,8),(22,-6,-4,8),(23,-6,-4,7),(24,-6,-4,6),
        (25,-6,-4,7),(26,-6,-4,6),(27,-5,-4,6),(28,-5,-4,5),
        (29,-5,-4,5),(30,-5,-3,6),(31,-5,-3,7),(32,-4,-3,7),
        (33,-4,-3,6),(34,-4,-3,5)]:
        for y in range(-10,height+1):
            # An exposed slate/calcite bedding change along the cliff face.
            body='calcite' if y in (3+(x-8)//5,7+(x-8)//5) else 'tuff'
            box(x,x,y,y,z0,z1,'snow_block' if y==height else body)
        if height>=10:put(x,height-1,z1,'packed_ice')
    # A low and deliberately interrupted parapet over the open side. Strong
    # buttress bases at the wind load, secondary pick-out of snow in sills.
    for x,z,h in [(3,2,1),(4,2,1),(5,2,1),(6,2,1),(7,3,2),(8,3,5),(9,3,5),
                  (10,3,4),(11,3,3),(12,3,2),(13,3,1),(14,3,2),(15,3,1),
                  (16,3,1),(17,3,1),(18,4,1),(19,4,2),(20,4,2),(21,4,1),
                  (22,4,1),(23,4,1),(24,4,1),(25,4,1),(26,4,1),(27,4,1),
                  (28,4,2),(29,4,2),(30,3,2),(31,3,3),(32,3,3),(33,3,2),(34,3,2)]:
        box(x,x,-10,h,z,z,'tuff')
        put(x,h,z,'polished_tuff')
    for x,z,h in [(3,3,-1),(5,3,0),(7,4,1),(8,4,3),(8,5,0),(9,4,2),(10,4,1),
                  (13,4,0),(16,4,0),(19,5,0),(28,5,0),(31,4,1),(32,4,1)]:
        box(x,x,-8,h,z,z,'stone')
    # Architectural move: split overhang lit by sky between long lip and inner gate.
    # The leading edge points down over south shoulder without blocking portal feet/head.
    for x,z0,z1,y in [(7,-4,-1,7),(8,-4,2,6),(9,-4,3,6),(10,-4,3,5),
                      (11,-4,2,5),(12,-4,1,5),(13,-4,1,6),(14,-4,0,6),
                      (15,-4,-1,5),(16,-4,-2,5),(17,-4,-2,5)]:
        box(x,x,y,y,z0,z1,'deepslate_bricks')
        if z1>=-1:
            put(x,y+1,z1,'calcite')
            put(x,y,z1,'polished_tuff')
    # Broken inside the overhang rather than bright lantern walls. Three ice
    # ribs are set back and use clear-height 3. Shader approximations are not used.
    for x,y,h,z in [(8,5,3,-3),(9,5,4,-3),(10,5,3,-3),(12,4,4,-3),(14,5,4,-3)]:
        box(x,x,y,y+h,z,z,'packed_ice')
    for x,z in [(8,2),(12,2),(21,3),(29,-3)]:
        # Standing vanilla lanterns need actual block support, not a floating
        # mark in the sparse preview. Stone corbels are outside the clear core.
        box(x,x,0,1,z,z,'tuff')
        put(x,2,z,'polished_tuff')
        put(x,3,z,'lantern')
    # Leeward vestibule bench/rack at the margin, behind the solid bench base.
    # A player can approach all props from either side of the central line.
    for x in (19,20,21):put(x,0,-3,'stripped_spruce_log')
    put(21,1,-3,'barrel')
    box(23,25,0,0,3,3,'polished_tuff')
    put(25,1,3,'barrel')
    # Dry interior connection with reversed notch. Endpoint has lateral wall
    # but neither invisible barrier nor entrance teleport.
    for x,h in [(29,6),(30,7),(31,7),(32,6),(33,5),(34,5)]:
        box(x,x,h,h,-3,3,'deepslate_bricks')
        put(x,h,2,'polished_tuff')
    return delta,skipped

def dry(cells,p,amount=2):
    x,y,z=p
    return cells.get((x,y-1,z)) in GROUND and all((x,y+i,z) not in cells for i in range(amount))

def first_hit(cells,eye,target):
    from math import floor
    for i in range(1,601):
        t=i/600
        p=tuple(floor(a+(b-a)*t) for a,b in zip(eye,target))
        if p in cells:return p,cells[p]
    raise AssertionError('target did not register')

def check(old,delta,proof):
    assert not old.keys() & delta.keys()
    cells=old|delta
    f=vox_walk(cells,WHITEOUT)
    r=vox_walk(cells,world(CORE))
    reference=tuple(map(tuple,proof['route']))[-80:]
    assert all(p in r for p in reference)
    assert all(world(p) in f for p in (GATE,COURT,CORE))
    for dx in range(1,35):
        center=world((dx,0,0))
        assert dry(cells,center,3),(center,[cells.get((center[0],center[1]+i,center[2])) for i in range(-1,4)])
        for dz in (-1,1):
            if dx>=6:assert dry(cells,world((dx,0,dz)),3),(dx,dz)
    assert all(cells.get(world((x,2,z))) in GROUND for x,z in ((8,2),(12,2),(21,3),(29,-3)))
    # Court 5×5 dry ready area and culled normal/reverse player eye rays.
    for x in range(24,29):
        for z in range(-2,3): assert dry(cells,world((x,0,z)),4)
    def ray(local_eye,local_target):
        a=world(local_eye);b=world(local_target)
        hit=first_hit(cells,a,b)
        assert hit[0] in delta,hit
        return [list(hit[0]),hit[1]]
    arrival=ray((-5+.5,1.62,.5),(8.5,6.5,2.5))
    reverse=ray((25.5,1.62,.5),(12.5,3.45,2.5))
    return dict(route_cells_verified=len(reference),gate_steps=f[world(GATE)],court_steps=f[world(COURT)],
                socket_steps=f[world(CORE)],reverse_steps=r[WHITEOUT],dry_court_cells=25,
                arrival_target=arrival,reverse_target=reverse,
                anchors={k:list(world(p)) for k,p in zip(NAMES,((0,0,0),GATE,COURT,CORE))})

def build(mask,cirque,output):
    raw=decompress(mask.read_bytes())
    proof=json.loads((cirque/'Iceglass-Whiteout-Approach-Proof.json').read_bytes())
    assert proof['schema']=='origins.world-zero.whiteout-cirque.v1' and proof['installed'] is False
    assert tuple(proof['to_feet'])==WHITEOUT
    old={};source={}
    for path in sorted(cirque.glob('cirque_*.json')):
        src=path.read_bytes();j=json.loads(src);b=unpack(j)
        assert j['mask_sha256']==sha256(raw).hexdigest() and not old.keys()&b.keys()
        source[path.name]=sha256(src).hexdigest();old.update(b)
    assert len(source)==9 and len(old)==proof['authored_blocks']
    delta,skipped=authored(old)
    verification=check(old,delta,proof)
    job=job_for('articuno','whiteout_gate_additive',delta,raw)
    assert unpack(job)==delta
    verification.update(schema='origins.whiteout-gate.offline.v1',prior_blocks=len(old),
        delta_voxels=len(delta),retained_existing_intersections=len(skipped),source_job_sha256=source,
        job_mask_sha256=job['mask_sha256'],new_runtime=False,installed=False,client_verified=False)
    output.mkdir(parents=True,exist_ok=True)
    (output/'Whiteout-Gate-Sparse-Job.json').write_text(json.dumps(job,sort_keys=True,separators=(',',':'))+'\n')
    (output/'Whiteout-Gate-Proof.json').write_text(json.dumps(verification,indent=2)+'\n')
    print(json.dumps(verification,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mask',required=True,type=Path)
    p.add_argument('--cirque',required=True,type=Path)
    p.add_argument('--out',type=Path,default=Path('build/whiteout-gate'))
    args=p.parse_args();build(args.mask,args.cirque,args.out)
