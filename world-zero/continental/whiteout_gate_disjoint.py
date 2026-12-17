"""Column-disjoint Whiteout lee gate and sheltered arrival hall, offline only."""
import argparse
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
from freight_and_outwash import job_for,vox_walk
from moraine_approach import unpack
from whiteout_cirque import WHITEOUT

# The previous candidate touched 87 prior columns without replacing voxels.
# This version uses the actual lower dry edge and writes no prior X/Z column.
ORIGIN=(-682,155,-2329)
SEAM=(-683,155,-2329)
PORTAL=(9,0,0)
COURT=(19,0,0)
HALL=(41,4,0)
ARRIVAL=(56,4,0)
BOUNDS=(0,61,-8,8,-11,19)
GROUND={'stone','tuff','calcite','andesite','polished_tuff','deepslate_bricks','packed_ice','snow_block'}

def world(local):
    return tuple(a+b for a,b in zip(local,ORIGIN))

def steps(x):
    return min(4,max(0,(x-20)//2)) # one full block per two columns.

def authored(old_columns):
    delta={}
    def put(x,y,z,m):
        lo,hi,za,zb,ya,yb=BOUNDS
        assert lo<=x<=hi and za<=z<=zb and ya<=y<=yb,(x,y,z)
        p=world((x,y,z))
        assert (p[0],p[2]) not in old_columns, ('would reuse a prior column',p)
        delta[p]=m
    def mass(a,b,e,f,i,j,material):
        for x in range(a,b+1):
            for y in range(e,f+1):
                for z in range(i,j+1):put(x,y,z,material)
    # Narrow contact at the exact outer toe, then continuous full floor under both
    # sheltered lanes; no air writes in the shared world.
    for x in range(61):
        width=0 if x==0 else 1 if x<3 else 2 if x<15 else 3 if x<31 else 6 if x<53 else 5
        y=steps(x)
        for z in range(-width,width+1):
            mass(x,x,-11 if x in (1,8,17,28,35,44,53,59) else y-6,y-2,z,z,'stone')
            put(x,y-1,z,'andesite' if abs(z)<2 else 'polished_tuff')
    # Broken moraine shouldering this complete standalone structure. Heights
    # are hand-sectioned so roof is recessed into the lean against the north.
    for x0,x1,z0,z1,h0,h1 in [
        (4,6,-4,-3,3,6),(7,9,-5,-3,7,11),(10,12,-6,-3,11,15),
        (13,16,-7,-3,16,17),(17,19,-7,-4,16,15),(20,23,-6,-4,14,12),
        (24,29,-6,-4,12,13),(30,33,-8,-7,13,15),(34,38,-8,-7,15,18),
        (39,44,-8,-7,18,18),(45,51,-8,-7,18,15),(52,55,-7,-6,15,13),
        (56,59,-7,-6,13,12),(60,61,-7,-5,12,11)]:
        for x in range(x0,x1+1):
            h=round(h0+(h1-h0)*(x-x0)/max(1,x1-x0))
            mass(x,x,-8,h-1,z0,z1,'tuff')
            for z in range(z0,z1+1):
                put(x,h,z,'snow_block')
                put(x,h-1,z,'calcite' if x in (8,11,15,21,29,35,41,50,57,61) else 'tuff')
                if z==z1:
                    put(x,h-4,z,'calcite')
    # Outward edge band rises into two distinct wall sections, never copying
    # Whiteout's lab columns. Vary the cut depth; the roof catches warm light only inside.
    for x0,x1,z,h in [(3,7,2,0),(8,10,3,4),(11,12,3,6),(13,14,3,3),
                     (15,18,4,2),(19,21,4,0),(22,24,4,3),(25,29,4,4),(30,33,5,6),
                     (34,39,7,10),(40,46,7,11),(47,52,7,10),(53,57,6,9),
                     (58,61,6,10)]:
        for x in range(x0,x1+1):
            mass(x,x,-8,h,z,z,'tuff')
            put(x,h,z,'polished_tuff')
    # Glacial metalwork: stepped lintel and individually placed ice ribs.
    # The eight-block gap after the gate is an open lee yard, not another facade.
    for x,z0,z1,y in [(8,-4,-1,9),(9,-4,2,8),(10,-4,3,7),(11,-4,3,6),
                      (12,-4,2,6),(13,-4,1,7),(14,-4,-1,8),(15,-4,-2,8)]:
        mass(x,x,y,y,z0,z1,'deepslate_bricks')
        put(x,y+1,z1,'calcite')
    for x,y in [(10,7),(11,6),(13,7)]:
        mass(x,x,y-3,y,-3,-3,'packed_ice')
    # Court service wall has three separate functions: bench to repair/stow,
    # copper inlay and low wind baffle. Travel stays separated from furniture.
    mass(17,20,0,0,-3,-3,'stripped_spruce_log')
    put(17,1,-3,'dark_oak_planks')
    mass(13,13,0,2,2,2,'polished_tuff')
    put(13,3,2,'copper_block')
    put(20,0,3,'polished_tuff')
    put(20,1,3,'copper_block')
    # Inclined compression throat ties blocks across the high part of the rise.
    for x in range(24,34):
        y=steps(x)
        mass(x,x,y+5,y+5,-4,4,'deepslate_bricks')
        put(x,y+6,-1,'calcite')
        if x<31:
            mass(x,x,y,y+4,-4,-4,'tuff')
            mass(x,x,y,y+4,4,4,'tuff')
    # Real arrival room: generous bottom-lit rib vault with light seam, benches,
    # provisioning shelves and a closed working partition ahead. Clear entry
    # and reverse path at the center; no fast-travel mechanism or void opening.
    for x in range(34,62):
        width=6 if x<53 else 5
        for z in (-width,width):
            mass(x,x,4,10,z,z,'tuff')
            put(x,7,z,'calcite')
        for z in range(-width,width+1):
            y=10+min(4,width-abs(z))
            put(x,y,z,'deepslate_bricks')
            if x in (35,40,47,52,58):
                put(x,y-1,z,'polished_tuff')
        if x in (37,38,42,43,49,50):
            put(x,14,-1,'packed_ice')
            put(x,14,0,'packed_ice')
            put(x,14,1,'packed_ice')
    for x,z in [(34,4),(38,-5),(46,5),(51,-5),(54,4),(59,-5)]:
        mass(x,x,4,5,z,z,'tuff')
        put(x,6,z,'polished_tuff')
        put(x,7,z,'copper_block')
    for z in (-4,4):
        mass(38,43,4,4,z,z,'stripped_spruce_log')
        put(39,5,z,'dark_oak_planks')
        put(42,5,z,'dark_oak_planks')
    mass(54,58,4,4,-3,-3,'spruce_planks')
    put(57,5,-3,'dark_oak_planks')
    # Solid end: a framed inventory wall marks future deeper module but no
    # apparent opening drops players outside the built volume.
    mass(61,61,-6,12,-5,5,'tuff')
    mass(61,61,4,8,-2,2,'deepslate_bricks')
    mass(61,61,9,9,-2,2,'packed_ice')
    for z in (-3,3):
        put(60,4,z,'polished_tuff')
        put(60,5,z,'copper_block')
    return delta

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
    previous={(x,z) for x,y,z in old}
    columns={(x,z) for x,y,z in delta}
    assert not previous&columns
    cells=old|delta
    prior=vox_walk(old,WHITEOUT)
    assert SEAM in prior and prior[SEAM]==42,('old survey drift',prior.get(SEAM))
    f=vox_walk(cells,WHITEOUT)
    r=vox_walk(cells,world(ARRIVAL))
    reference=tuple(map(tuple,proof['route']))[-80:]
    assert all(p in r for p in reference)
    assert all(world(p) in f for p in (PORTAL,COURT,HALL,ARRIVAL))
    for x in range(61):
        assert dry(cells,world((x,steps(x),0)),3),x
        for z in (-1,1):
            if x>=1:assert dry(cells,world((x,steps(x),z)),3),(x,z)
    for xm,y in ((19,0),(45,4),(56,4)):
        for x in range(xm-2,xm+3):
            for z in range(-2,3):assert dry(cells,world((x,y,z)),4),(x,y,z)
    def ray(eye,target):
        hit=first_hit(cells,world(eye),world(target))
        assert hit[0] in delta,hit
        return [list(hit[0]),hit[1]]
    front=ray((2.5,1.62,.5),(11.5,6.5,2.5))
    rear=ray((18.5,1.62,.5),(13.5,3.4,2.5))
    hall=ray((45.5,5.62,.5),(60.5,5.4,3.5))
    return dict(previous_columns=len(previous),new_columns=len(columns),reused_columns=0,
                route_cells_verified=len(reference),existing_anchor_to_seam_steps=prior[SEAM],
                threshold_steps=f[world(PORTAL)],court_steps=f[world(COURT)],hall_steps=f[world(HALL)],
                arrival_steps=f[world(ARRIVAL)],reverse_steps=r[WHITEOUT],
                dry_ready_cells=75,arrival_target=front,reverse_target=rear,hall_target=hall,
                anchors=dict(existing=list(WHITEOUT),old_seam=list(SEAM),first_new=list(ORIGIN),
                    threshold=list(world(PORTAL)),court=list(world(COURT)),hall=list(world(HALL)),
                    arrival=list(world(ARRIVAL))))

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
    delta=authored({(x,z) for x,y,z in old})
    verification=check(old,delta,proof)
    job=job_for('articuno','whiteout_gate',delta,raw)
    assert unpack(job)==delta
    verification.update(schema='origins.whiteout-gate.offline.v1',prior_blocks=len(old),
        delta_voxels=len(delta),source_job_sha256=source,
        job_mask_sha256=job['mask_sha256'],new_runtime=False,installed=False,client_verified=False)
    output.mkdir(parents=True,exist_ok=True)
    (output/'Whiteout-Gate-Disjoint-Sparse-Job.json').write_text(json.dumps(job,sort_keys=True,separators=(',',':'))+'\n')
    (output/'Whiteout-Gate-Disjoint-Proof.json').write_text(json.dumps(verification,indent=2)+'\n')
    print(json.dumps(verification,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mask',required=True,type=Path)
    p.add_argument('--cirque',required=True,type=Path)
    p.add_argument('--out',type=Path,default=Path('build/whiteout-gate'))
    args=p.parse_args();build(args.mask,args.cirque,args.out)
