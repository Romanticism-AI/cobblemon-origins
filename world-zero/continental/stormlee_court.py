"""Build canonical-intent Stormlee court, keeping all prior macro X/Z columns."""
from argparse import ArgumentParser
from gzip import decompress
from hashlib import sha256
import json
from math import floor
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from sparse_world import parse_masks,parse_job
from freight_and_outwash import job_for,vox_walk
from moraine_approach import unpack
from reedglass_approach import START

OLD=(672,76,321)
SEAM=(672,76,320)
# The west neutral-approach team's certified envelope x<=656 is not touched.
NEUTRAL_OCCUPIED_X_CEILING=656
ANCHOR=(0,3,30)
RAINGAUGE=(-6,3,30)
BENCH=(5,3,31)
DESK=(6,3,19)
LOUVRE=(0,2,11)
VIEW=(0,3,44)
VALID={'tuff','andesite','polished_tuff','smooth_basalt','basalt','blackstone','spruce_planks',
       'dark_oak_planks','stone','copper_block','cyan_terracotta','yellow_terracotta'}
BOUNDS=(-12,12,-8,14,0,46)

def world(p):
    x,y,d=p
    return (SEAM[0]+x,SEAM[1]+y,SEAM[2]-d)

def grade(depth):
    return min(3,depth//4)

def authored(prior):
    delta={}
    def put(x,y,d,m):
        xa,xb,ya,yb,da,db=BOUNDS
        assert xa<=x<=xb and ya<=y<=yb and da<=d<=db and m in VALID,(x,y,d,m)
        p=world((x,y,d))
        assert (p[0],p[2]) not in prior,('Would touch an occupied older column',p)
        assert p[0]>NEUTRAL_OCCUPIED_X_CEILING
        delta[p]=m
    def mass(xa,xb,ya,yb,da,db,m):
        for x in range(xa,xb+1):
            for y in range(ya,yb+1):
                for d in range(da,db+1):put(x,y,d,m)

    # South landing grades gently uphill. Court terrace widens on the
    # leeward side; not a flat platform of constant width.
    for d in range(47):
        xw,xe=(-2,2) if d<6 else (-3,4) if d<11 else (-5,6) if d<18 else (
              -8,9) if d<26 else (-9,10) if d<41 else (-6,8)
        for x in range(xw,xe+1):
            y=grade(d)
            depth=-8 if d in (1,11,20,27,39,45) else y-6
            mass(x,x,depth,y-2,d,d,'basalt')
            surface='andesite' if abs(x)<=2 or -2<=x<=2 and 28<=d<=32 else 'polished_tuff'
            put(x,y-1,d,surface)

    # Western windward buttress is deliberately not a long continuous wall:
    # short exposed teeth grade into a tall mid-court section whose apertures
    # read directly as daylight filing slits. Cut between named functional bays.
    for d,west,height,abut in [
      (5,-4,1,0),(6,-4,1,0),(7,-5,2,0),(8,-6,2,0),(9,-6,3,1),
      (10,-6,4,1),(11,-6,4,1),(12,-7,5,1),(13,-7,5,1),(14,-8,5,1),
      (15,-8,6,1),(16,-8,7,2),(17,-9,7,2),(18,-9,6,2),(19,-9,6,2),
      (20,-9,8,2),(21,-10,8,2),(22,-10,9,2),(23,-11,10,1),(24,-11,11,1),
      (25,-11,11,1),(26,-11,12,1),(27,-11,12,1),(28,-11,11,1),
      (29,-11,10,1),(30,-11,9,1),(31,-11,9,1),(32,-11,10,1),(33,-11,11,1),
      (34,-11,12,1),(35,-11,11,1),(36,-11,10,1),(37,-10,10,2),
      (38,-10,9,2),(39,-10,8,2),(40,-10,8,2),(41,-9,7,2),(42,-8,7,2),
      (43,-8,6,1),(44,-7,5,1),(45,-7,4,1)]:
        for x in range(west,west+abut+1):
            for y in range(-6,height+1):
                if y in (4,5,6) and 23<=d<=37 and d in (25,28,30,34,36):continue
                put(x,y,d,'smooth_basalt' if y==height else 'basalt' if y<4 else 'tuff')
        if d in (13,17,22,26,32,35,39):
            put(west+abut,height,d,'copper_block')

    # Downwind retaining margins are low. Double sill becomes a real deck
    # side where the court widens between support and shelter bays.
    for d,x,h in [(8,5,1),(9,5,1),(10,5,2),(11,6,3),(12,7,3),(13,7,3),(14,7,2),
                   (15,7,2),(16,7,2),(17,7,2),(18,10,3),(19,10,3),(20,10,3),
                   (21,10,3),(22,10,3),(23,10,4),(24,10,4),(25,10,5),(26,11,5),
                   (27,11,5),(28,11,4),(29,11,4),(30,11,4),(31,11,4),(32,11,5),
                   (33,11,5),(34,11,4),(35,11,4),(36,11,4),(37,11,4),(38,11,5),
                   (39,11,5),(40,11,5),(41,9,4),(42,9,4),(43,9,4),(44,9,5),
                   (45,9,5),(46,9,5)]:
        mass(x,x,-5,h,d,d,'blackstone')
        put(x,h,d,'smooth_basalt')

    # Portal crown weather foil: one rising folded diagonal, a separate
    # shorter shadow band, and real clear headspace below both.
    for d,x0,x1,y in [(10,-6,2,8),(11,-6,4,8),(12,-7,5,9),(13,-7,4,9),
                       (14,-8,1,9),(15,-8,-2,9),(16,-8,-3,8)]:
        mass(x0,x1,y,y,d,d,'dark_oak_planks')
        put(x1,y,d,'copper_block')
        if x1>2:put(x1-1,y+1,d,'copper_block')
    # Broken rake daylight slot divides arrival floor and the sheltered hall.
    # Canopy anchored in north-west section; low western end keeps it lee-like.
    for d,x0,x1,y in [(22,-8,-2,9),(23,-8,0,10),(24,-9,3,10),(25,-9,4,11),
            (26,-9,5,11),(27,-9,5,11),(28,-9,4,11),(29,-9,4,10),
            (31,-9,3,9),(32,-9,4,10),(33,-9,5,10),(34,-9,6,10),(35,-9,6,10),
            (36,-9,7,11),(37,-9,6,11),(38,-8,4,10),(39,-8,2,10),(40,-8,0,9)]:
        mass(x0,x1,y,y,d,d,'spruce_planks')
        put(x1,y,d,'copper_block')
        if d in (24,26,28,33,35,37):put(x1-1,y+1,d,'copper_block')
    for x,d,h in [(4,25,11),(5,27,11),(4,29,10),(5,33,10),(6,35,10),(6,37,11)]:
        mass(x,x,3,h-1,d,d,'dark_oak_planks')
    # Visible static weather-scale (cyan ceramic, no water or lightning).
    # Feet near the three off-axis services supported independently.
    mass(-8,-7,3,3,28,33,'blackstone')
    for d in (28,29,30,31,32,33):
        put(-7,4,d,'cyan_terracotta')
    mass(-8,-8,4,6,30,30,'tuff')
    put(-8,7,30,'copper_block')
    mass(7,8,3,3,29,33,'spruce_planks')
    put(8,4,31,'yellow_terracotta')
    mass(7,8,3,3,18,21,'spruce_planks')
    put(8,4,19,'copper_block')
    # Weather altar is a deliberately asymmetric cairn arch open to sky,
    # with a low scale band visible from actual spawn y+1.62.
    for x,d,h in [(-4,41,4),(-3,41,5),(-2,41,5),(-2,42,6),(-1,42,8),(0,42,8),
                  (1,42,7),(2,42,6),(2,43,6),(3,43,5),(4,43,4),(5,43,3)]:
        mass(x,x,3,h,d,d,'smooth_basalt')
        put(x,h,d,'copper_block' if x in (-1,0,2) else 'tuff')
        if x in (-2,-1,0,1,2):put(x,4,d,'cyan_terracotta')
    # Passage turns to a low screened bench; no trailing empty landing.
    mass(-6,8,3,5,46,46,'tuff')
    for x in (-6,-3,1,5,8):put(x,6,46,'smooth_basalt')
    return delta

def sight(vox,eye,to):
    a=world(eye);b=world(to)
    for i in range(1,501):
        t=i/500
        p=tuple(floor(x+(y-x)*t) for x,y in zip(a,b))
        if p in vox:return p,vox[p]
    raise AssertionError('Expected focal target missing')

def verify(old,delta,proof):
    oldcols={(x,z) for x,y,z in old}
    newcols={(x,z) for x,y,z in delta}
    assert not oldcols&newcols
    all_=old|delta
    def dry(p,n=2):
        x,y,z=p
        return all_.get((x,y-1,z)) in VALID and all((x,y+i,z) not in all_ for i in range(n))
    for x in range(-2,3):
        for d in range(28,33):assert dry(world((x,3,d)),4),(x,d)
    for d in range(41):
        for x in (-1,0,1):assert dry(world((x,grade(d),d)),3),(x,d)
    before=vox_walk(old,START)
    assert before[OLD]==15
    assert abs(OLD[0]-SEAM[0])+abs(OLD[2]-SEAM[2])==1 and OLD[1]==SEAM[1]
    from_=vox_walk(all_,world(ANCHOR));back=vox_walk(all_,START)
    assert from_[START]==back[world(ANCHOR)]
    assert all(world(p) in from_ and dry(world(p)) for p in (RAINGAUGE,BENCH,DESK,LOUVRE)),(
        [(p,world(p) in from_,dry(world(p))) for p in (RAINGAUGE,BENCH,DESK,LOUVRE)])
    for p in map(tuple,proof['route'][:80]):assert p in from_
    # Ray sampled world eye needs center of each z-cell despite local depth inversion.
    altar=sight(all_,(.5,4.62,30-.5),(.5,4.5,42-.5))
    release=sight(all_,(.5,1.62,3-.5),(4.5,8.5,11-.5))
    assert altar[0] in delta and altar[1]=='cyan_terracotta',altar
    assert release[0] in delta and release[1]=='copper_block',release
    return dict(reused_previous_columns=0,neutral_clear_west_x=NEUTRAL_OCCUPIED_X_CEILING,
                prior_columns=len(oldcols),authored_columns=len(newcols),
                protected_pad=[5,5],actual_bidirectional_steps=from_[START],
                original_seam_steps=before[OLD],forward_steps=from_[START],
                return_steps=back[world(ANCHOR)],preserved_route_samples=80,
                suggested_first_yaw=180,arrival=world(ANCHOR),departure=START,
                exit_interface=[OLD,SEAM],services={key:world(value) for key,value in
                [('Rain Gauge',RAINGAUGE),('Stormkeeper Bench',BENCH),('Levee Desk',DESK)]},
                altar_eye_hit=altar,return_foil_hit=release)

def build(mask,approach,out):
    raw=decompress(mask.read_bytes());hash_=sha256(raw).hexdigest()
    contract=json.loads((approach/'Stormlee-Reedglass-Approach-Proof.json').read_bytes())
    assert tuple(contract['start'])==START and contract['realm']=='zapdos'
    old={};source={}
    for f in sorted(approach.glob('freight_*.json')):
        data=f.read_bytes();j=json.loads(data);v=unpack(j)
        assert j['mask_sha256']==hash_ and not v.keys()&old.keys()
        source[f.name]=sha256(data).hexdigest();old.update(v)
    assert len(source)==12 and len(old)==contract['new_dry_voxels']
    delta=authored({(x,z) for x,y,z in old})
    report=verify(old,delta,contract)
    job=job_for('zapdos','stormlee_court',delta,raw)
    id,chunks=parse_job(job,hash_,parse_masks(json.loads(raw)))
    assert id=='stormlee_court' and sum(len(c.cells) for c in chunks)==len(delta) and unpack(job)==delta
    report.update(schema='origins.world-zero.stormlee-court.v1',name='Stormlee Sanctuary',
                  realm='zapdos',installed=False,activated=False,client_verified=False,
                  block_count=len(delta),source_job_sha256=source,mask_sha256=hash_,compiler_parser_verified=True)
    out.mkdir(parents=True,exist_ok=True)
    (out/'Stormlee-Court-Sparse-Job.json').write_text(json.dumps(job,sort_keys=True,separators=(',',':'))+'\n')
    (out/'Stormlee-Court-Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    for n in ('mask','approach','out'):cli.add_argument('--'+n,required=True,type=Path)
    a=cli.parse_args();build(a.mask,a.approach,a.out)
