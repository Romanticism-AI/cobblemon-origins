"""Column-disjoint first-level Articuno side pocket: no resources or mobs activated."""
import argparse
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from sparse_world import parse_job,parse_masks
from freight_and_outwash import job_for,vox_walk
from moraine_approach import START,unpack

SEAM=(-1285,108,-473)
ORIGIN=(-1285,108,-472)
LOOK=(0,-1,8)
COMMON=(0,-3,36)
BEDS=[(-9,-3,17),(-10,-3,25),(8,-3,23),(9,-3,32)]
# Three decorative fallen stems each have a dry approach. They are not node IDs.
TIMBER=[((-7,-2,20),(-7,-3,19)),
        ((9,-2,27),(9,-3,28)),
        ((-11,-2,33),(-11,-3,32))]
DRY={'stone','andesite','tuff','polished_tuff','calcite','stripped_spruce_log','snow_block','packed_ice'}
# Explicit half profile: x extent and ground support at each contour row.
PROFILE=[
 (0,-1,0,-1),(1,-1,1,-1),(2,-1,2,-1),(3,-2,3,-1),(4,-3,4,-1),
 (5,-4,5,-2),(6,-5,6,-2),(7,-6,7,-2),(8,-7,8,-2),(9,-8,9,-3),
 (10,-9,10,-3),(11,-10,11,-3),(12,-11,11,-3),(13,-12,12,-4),
 (14,-12,12,-4),(15,-13,13,-4),(16,-13,13,-4),(17,-14,14,-4),
 (18,-14,14,-4),(19,-14,15,-4),(20,-15,15,-4),(21,-15,15,-4),
 (22,-15,16,-4),(23,-15,16,-4),(24,-16,16,-4),(25,-16,16,-4),
 (26,-16,16,-4),(27,-16,17,-4),(28,-16,17,-4),(29,-16,16,-4),
 (30,-16,16,-4),(31,-15,15,-4),(32,-15,15,-4),(33,-15,14,-4),
 (34,-14,14,-4),(35,-14,13,-4),(36,-13,13,-4),(37,-12,12,-4),
 (38,-11,11,-4),(39,-10,10,-4),(40,-9,8,-4),(41,-8,7,-4),
 (42,-6,5,-4),(43,-5,4,-4),(44,-3,3,-3),
]
# Two continuous dry circulation shoulders form a full interior loop.
LOOPS=[
 [(0,9),(-3,12),(-6,15),(-9,18),(-10,23),(-10,29),(-8,34),(-5,36),(0,36)],
 [(0,9),(3,12),(6,15),(8,18),(9,22),(10,28),(9,32),(6,35),(0,36)]
]

def world(p):return tuple(a+b for a,b in zip(p,ORIGIN))

def trace(nodes):
    route=[]
    x,z=nodes[0];route.append((x,z))
    for a,b in nodes[1:]:
        while (x,z)!=(a,b):
            if x!=a:x+=(a>x)-(a<x);route.append((x,z))
            if z!=b:z+=(b>z)-(b<z);route.append((x,z))
    return route

def authored(old):
    b={}
    def put(x,y,z,m):
        assert -16<=x<=17 and 0<=z<=44 and -11<=y<=11 and m in DRY
        p=world((x,y,z))
        assert (p[0],p[2]) not in old,('Would touch prior X/Z footprint',p)
        b[p]=m
    def mass(xa,xb,ya,yb,za,zb,m):
        for z in range(za,zb+1):
            for x in range(xa,xb+1):
                for y in range(ya,yb+1):put(x,y,z,m)
    paths=[trace(q) for q in LOOPS]
    circulation=set()
    for path in paths:
        for x,z in path:circulation.update(((x,z),(x+1,z),(x-1,z),(x,z+1),(x,z-1)))
    for z,lo,hi,h in PROFILE:
        for x in range(lo,hi+1):
            thin=(x<lo+2 or x>hi-2)
            if thin and (x,z) not in circulation and z>8:
                # Talus falls away in two shelves, with deliberately broken edge.
                h0=h-1 if x==lo+1 or x==hi-1 else h-2
            elif (x,z) in circulation:
                h0=min(h,-2) if z<11 else max(-4,h)
            else:h0=h
            for y in range((-9 if z in (2,12,22,33,41) else h0-4),h0):
                put(x,y,z,'tuff' if y==h0-1 and thin else 'stone')
            put(x,h0,z,'andesite' if (x,z) in circulation or abs(x)<2 and z<13 else 'tuff')
    # Ridge opposite the entry, broken diagonally instead of a straight gate.
    # North facet at full scale catches white calcite; south side is shadowed.
    for x,z0,z1,h in [(-5,17,21,3),(-4,15,22,5),(-3,14,22,7),
                       (-2,14,24,9),(-1,15,26,11),(0,16,28,10),(1,17,30,9),
                       (2,18,30,7),(3,19,30,6),(4,20,28,5),(5,23,27,3)]:
        for z in range(z0,z1+1):
            if (x,z) in circulation:continue
            crown=h-(z-z0)//3
            for y in range(-3,crown+1):
                m='snow_block' if y==crown else 'calcite' if y>=crown-2 and z<z0+3 else 'tuff'
                put(x,y,z,m)
            if z in (z0+1,z0+4) and x in (-3,-1,1,4):
                put(x,crown-2,z,'packed_ice')
    # Low erratics and thinning till shoulders enclose the windthrow beds.
    for x,z,h,w in [(-11,14,2,1),(-13,18,1,1),(-14,22,3,1),(-13,24,2,1),
                     (-14,27,3,2),(-13,29,2,1),(-12,31,2,1),(-11,35,1,1),
                     (11,16,0,1),(13,20,2,1),(14,23,3,1),(15,25,3,1),
                     (15,29,2,2),(12,34,2,1),(10,37,1,1),(6,39,0,2),
                     (-6,39,1,2),(-7,41,1,1)]:
        for a in range(x-w,x+w+1):
            if (a,z) in circulation:continue
            mass(a,a,-5,h-abs(a-x),z,z,'tuff')
            put(a,h-abs(a-x),z,'calcite' if a==x and h>1 else 'snow_block')
    # Stable, literal spruce stem blocks are allowed by the static sparse
    # compiler. Windthrow stays dead and sparse; live conifer canopies belong to
    # future native brush workflow and are not replaced with fake wood planks.
    for root,stance in TIMBER:
        x,y,z=root
        mass(x,x,-4,y+1,z,z,'stripped_spruce_log')
        for i in range(1,3):put(x,y-1,z+i if x<0 else z-i,'stripped_spruce_log')
    for x,z,h in [(-11,20,4),(-12,21,2),(-10,34,5),(-9,37,2),(12,20,5),(13,21,3),
                  (11,31,3),(13,29,4),(8,38,3),(-7,37,3)]:
        if (x,z) in circulation:continue
        mass(x,x,-4,h,z,z,'stripped_spruce_log')
    # Short observation groove returns toward the inherited path. No direct
    # drop off the constructed landscape is advertised as a route.
    for x,z,h in [(-4,7,-1),(-5,8,0),(-5,9,0),(-6,10,1),(-6,11,2),(-7,12,2),
                   (4,7,-1),(5,8,-1),(6,9,0),(7,10,0),(8,11,1),(9,12,1)]:
        if (x,z) not in circulation:mass(x,x,-5,h,z,z,'tuff')
    return b,paths

def verify(old,delta,paths,guard,proof):
    written={(x,z) for x,y,z in delta}
    assert not written & guard
    merged=old|delta
    assert SEAM in vox_walk(old,START) and vox_walk(old,START)[SEAM]==71
    f=vox_walk(merged,START)
    rev=vox_walk(merged,world(COMMON))
    assert START in rev and f[world(COMMON)]==rev[START]
    def dry(p,n=2):
        x,y,z=p
        return merged.get((x,y-1,z)) in DRY and all((x,y+i,z) not in merged for i in range(n))
    expected=[]
    for path in paths:
        pts=[]
        for x,z in path:
            y=PROFILE[z][3]+1
            p=world((x,y,z))
            assert p in f and p in rev and dry(p,3),(x,y,z)
            pts.append(p)
        expected.append(pts)
    inherited=list(map(tuple,proof['actual_route']))
    assert len(inherited)>1500 and all(p in f and p in rev for p in inherited)
    use=[]
    for host,stance in TIMBER:
        p=world(stance);bid=merged.get(world(host))
        assert p in f and dry(p,3) and bid=='stripped_spruce_log',(host,stance,bid)
        use.append(dict(host=world(host),visit=p,native=bid,status='decorative_host_no_node_registration'))
    for p in BEDS:assert world(p) in f and dry(world(p),3),p
    from math import floor
    start=world((.5,.62,8.5));end=world((-.5,7.5,15.5))
    hit=None
    for i in range(1,501):
        p=tuple(floor(a+(b-a)*i/500) for a,b in zip(start,end))
        if p in merged:hit=(p,merged[p]);break
    assert hit and hit[0] in delta and hit[1] in ('calcite','tuff','snow_block'),hit
    return dict(preserved_columns=len(guard),added_columns=len(written),overlap_columns=0,
                original_route_seam_steps=71,loop_rear_steps=f[world(COMMON)],reverse_steps=rev[START],
                reciprocal_loop_states=sum(map(len,expected)),preserved_inherited_route_states=len(inherited),mouth=ORIGIN,previous_contact=SEAM,
                rear=world(COMMON),bed_candidates=list(map(world,BEDS)),timber_review=use,
                exact_ridge_eye_hit=hit)

def cook(mask,macro,first_seam,landmarks,out):
    raw=decompress(mask.read_bytes());dig=sha256(raw).hexdigest()
    approach=macro/'stillwing-moraine'; proof=json.loads((approach/'Stillwing-Moraine-Approach-Proof.json').read_bytes())
    assert tuple(proof['from_feet'])==START
    old={};sources={}
    for f in [first_seam,*sorted(approach.glob('*.json'))]:
        buf=f.read_bytes();j=json.loads(buf)
        if j.get('schema')!='origins.world-zero.sparse-job.v1':continue
        v=unpack(j);assert j['mask_sha256']==dig and not old.keys()&v.keys()
        old.update(v);sources[f.name]=sha256(buf).hexdigest()
    assert len(sources)==9 and len(old)==proof['unchanged_first_seam_voxels']+proof['new_voxels']
    guard={(x,z) for x,y,z in old};all_sources={}
    for f in sorted({*macro.glob('*/*.json'),*landmarks.glob('*.json')}):
        buf=f.read_bytes();j=json.loads(buf)
        if j.get('schema') not in ('origins.world-zero.sparse-job.v1','origins.world-zero.neutral-job.v1'):continue
        for c in j['chunks']:
            if 'columns' not in c:continue
            guard.update((c['cx']*16+x,c['cz']*16+z) for x,z,*_ in c['columns'])
        all_sources[str(f.relative_to(f.parent.parent))]=sha256(buf).hexdigest()
    delta,paths=authored(guard)
    report=verify(old,delta,paths,guard,proof)
    job=job_for('articuno','frostpine_hollow',delta,raw)
    name,native=parse_job(job,dig,parse_masks(json.loads(raw)))
    assert name=='frostpine_hollow' and unpack(job)==delta and sum(len(c.cells) for c in native)==len(delta)
    report.update(schema='origins.world-zero.frostpine-hollow.v1',realm='articuno',name='Frostpine Hollow',
                  blocks=len(delta),installed=False,mobs_registered=False,resources_registered=False,
                  client_verified=False,parser_verified=True,route_source_sha256=sources,
                  additional_guard_sha256=all_sources)
    out.mkdir(parents=True,exist_ok=True)
    (out/'Frostpine-Hollow-Sparse-Job.json').write_text(json.dumps(job,sort_keys=True,separators=(',',':'))+'\n')
    (out/'Frostpine-Hollow-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if not k.endswith('sha256')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('mask','macro','first-seam','landmarks','out'):p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args();cook(a.mask,a.macro,a.first_seam,a.landmarks,a.out)
