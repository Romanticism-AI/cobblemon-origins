"""Offline Iceglass Relay L6: prism throat, bifurcated gallery, raised relay stage."""
import argparse,json
from gzip import decompress
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from sparse_world import parse_masks,parse_job
from freight_and_outwash import job_for,vox_walk
from hangingwater_shelves import generate as shelves,TAIL
from moraine_approach import terrain,unpack
from whiteout_cirque import construct as whiteout

ORIGIN=(-1450,123,-1914)
OLD_ENTRY=(-1450,123,-1915)
OLD_RETURN=(-1446,122,-1919)
OUT=(5,-1,-5)
ROOMS={'Prism Landing':(0,0,12),'Split Lens Gallery':(0,0,29),'High Relay':(19,2,42)}
MARKS={'Grounding Shelf':(2,0,12),'West Lens':(-6,0,24),'East Lens':(6,0,24),
       'Transfer Rail':(20,2,44),'Return Jack':(30,1,17)}
# Both lateral routes travel around the grounded spine before reconverging.
TRUNK=((0,0,0),(0,0,18))
BRANCHES=(
 ((0,0,18),(-4,0,18),(-4,0,29),(0,0,29)),
 ((0,0,18),(4,0,18),(4,0,29),(0,0,29)),
)
TAIL_LANE=((0,0,29),(0,0,32),(0,1,33),(0,1,36),(4,1,36),
           (5,2,36),(5,2,42),(30,2,42),(30,2,24),(30,1,22),
           (30,1,11),(30,0,9),(30,0,2),(30,-1,0),(30,-1,-5),OUT)
BLOCKS={'stone','stone_bricks','tuff','polished_tuff','andesite','polished_andesite','calcite',
        'cyan_terracotta','packed_ice','blue_ice','copper_block','deepslate','deepslate_bricks',
        'dark_oak_planks','smooth_basalt','snow_block','sea_lantern','white_terracotta'}

# Grounded fixtures guide choice at the actual fork. Brightness in a live
# client is not inferred from the presence of luminous source blocks.
LIGHTS={
    'Prism intake':((0,4,7),(0,4,15)),
    'West lens':((-6,3,20),(-6,3,24),(-6,3,28)),
    'East lens':((6,3,20),(6,3,24),(6,3,28)),
    'High Relay':((10,5,43),(16,5,43),(23,5,43),(27,5,43)),
    'Return line':tuple((28,y+1,z) for y,z in ((2,35),(2,29),(2,24),(1,19),(1,14),(0,9),(0,3),(-1,-1)))+
                  ((25,2,-7),(20,2,-7),(15,2,-7),(10,2,-7)),
}
LANES=(((-4,0,18),'cyan_terracotta'),((4,0,18),'white_terracotta'))

def world(v):return tuple(a+b for a,b in zip(ORIGIN,v))
def trace(nodes):
    pts=[]
    for p,q in zip(nodes,nodes[1:]):
        x,y,z=p;u,k,v=q;length=abs(x-u)+abs(z-v)
        assert length and (x==u)!=(z==v)
        a=(u>x)-(u<x);b=(v>z)-(v<z)
        pts.extend((x+i*a,round(y+(k-y)*i/length),z+i*b) for i in range(length))
    return pts+[nodes[-1]]

def geometry(occupied):
    vox={};clear=set()
    def put(x,y,z,m):
        assert -13<=x<=35 and -12<=y<=17 and -7<=z<=50 and m in BLOCKS
        p=world((x,y,z))
        if (p[0],p[2]) not in occupied:vox[p]=m
    def fill(a,b,c,d,e,f,m):
        for x in range(a,b+1):
            for z in range(e,f+1):
                for y in range(c,d+1):put(x,y,z,m)
    def floor(a,b,y,e,f,m='andesite'):
        fill(a,b,y-5,y-2,e,f,'stone')
        fill(a,b,y-1,y-1,e,f,m)
    def cover(a,b,h,z,m='deepslate_bricks'):
        fill(a,b,h,h,z,z,m)

    # Ridge break, low at the exposed lip and rising sharply into the lens hood.
    for z in range(7):
        a=0 if z<2 else -2 if z<4 else -3
        b=2 if z<4 else 3
        floor(a,b,0,z,z)
    for x,z,h in [(-3,3,1),(-4,4,3),(-4,5,4),(-5,6,6),(-5,7,8),(-5,8,9),
                  (-6,9,10),(-6,10,10),(-7,11,10),(-7,12,8),(4,4,1),(5,5,2),
                  (5,6,3),(5,7,4),(4,8,5),(5,9,6),(6,10,7)]:
        fill(x,x,-5,h,z,z,'tuff')
        put(x,h,z,'calcite')
        if h>=7:put(x,h-1,z,'packed_ice')
    # Prism Landing: stepped arch and an off-axis static ice collector under skylight.
    for z in range(7,18):
        w=4 if z<10 else 5
        floor(-w,w,0,z,z)
        fill(-w-1,-w-1,-4,5,z,z,'tuff')
        fill(w+1,w+1,-4,4,z,z,'tuff')
        for x in range(-w,w+1):
            y=5+max(0,4-abs(x))
            if not(10<=z<=13 and x in (1,2)):put(x,y,z,'calcite' if z in (8,15) else 'deepslate_bricks')
        if z in (10,12,14):
            for x in (-4,4):
                fill(x,x,0,2,z,z,'stone_bricks')
                put(x,3,z,'packed_ice')
    fill(3,3,0,3,11,13,'smooth_basalt')
    put(3,4,12,'copper_block')
    put(3,1,12,'cyan_terracotta')

    # Two corridors diverge around an unstretched single prismatic bed. One
    # root descent never replaces fork traversal: each wing has its own dry walk.
    for z in range(18,32):
        w={18:7,19:8,20:8,21:9,22:9,23:10,24:10,25:10,26:9,27:9,28:8,29:7,30:6,31:5}[z]
        floor(-w,w,0,z,z,'polished_tuff')
        for x in (-w-1,w+1):
            fill(x,x,-4,5 if z<27 else 7,z,z,'tuff')
        for x in range(-w,w+1):
            h=6 if 3<=abs(x)<=6 else 8 if abs(x)<3 else 5
            put(x,h,z,'deepslate_bricks')
            if z in (20,24,28):put(x,h-1,z,'calcite')
    for z,w,h in [(20,0,1),(21,1,2),(22,1,4),(23,2,5),(24,2,6),
                  (25,2,5),(26,2,4),(27,1,3),(28,0,2)]:
        for x in range(-w,w+1):
            fill(x,x,0,max(0,h-abs(x)),z,z,'packed_ice')
            put(x,max(0,h-abs(x)),z,'calcite' if x in (-w,w) else 'blue_ice')
    for x in (-7,7):
        for z in (22,24,26):
            fill(x,x,0,2,z,z,'smooth_basalt')
            put(x,3,z,'packed_ice')
            if z==24:put(x,1,z,'copper_block')
    # A raised dogleg vestibule changes perspective and separates the relay.
    for z,y in ((32,0),(33,1),(34,1),(35,1)):
        floor(-2,2,y,z,z)
        for x in (-3,3):fill(x,x,y-3,y+3,z,z,'tuff')
        cover(-3,3,y+5,z)
    for x in range(-2,9):
        for z in (36,37,38):
            floor(x,x,2 if x>=5 else 1,z,z)
    cover(-2,8,7,36)
    cover(-2,8,7,38)
    for z in (39,40,41):
        floor(3,8,2,z,z,'polished_tuff')
        cover(2,8,7,z)
    # High Relay: broad lateral room w stepped ceramic dais and asym roof
    # following a visible actuator line. No imitation of the first two chambers.
    for x in range(3,32):
        lo=40 if x<=8 else 39 if x<=16 else 37 if x<=23 else 38
        hi=46 if x<=8 else 48 if x<=24 else 46
        floor(x,x,2,lo,hi,'andesite')
        if x not in (4,5,6,28,29,30,31):
            fill(x,x,-2,7,lo-1,lo-1,'tuff')
        fill(x,x,-2,6,hi+1,hi+1,'tuff')
        for z in range(lo,hi+1):
            crown=8+max(0,4-abs(z-42))//2
            if not(18<=x<=20 and 44<=z<=45):
                put(x,crown,z,'deepslate_bricks')
            if x in (9,15,23,28):put(x,crown-1,z,'calcite')
        if 11<=x<=25 and x not in (20,21):
            put(x,2,45,'cyan_terracotta')
            if x in (13,16,19,24):put(x,3,45,'copper_block')
    for x,z,h in [(10,45,3),(15,47,4),(18,47,5),(21,47,6),(23,47,5),(24,47,4)]:
        fill(x,x,2,h,z,z,'smooth_basalt')
        put(x,h+1,z,'packed_ice')
    # Low return, windowed toward the face and clearly inset from older route.
    y_at={z:y for x,y,z in trace(TAIL_LANE) if x==30}
    for z in range(-5,43):
        y=y_at[z]
        floor(29,31,y,z,z)
        if z not in (-5,-4) and z<=37:
            fill(28,28,y-3,y+2,z,z,'tuff')
            fill(32,32,y-3,y+2,z,z,'smooth_basalt')
            if z in (3,9,14,19,24,29,35):cover(28,32,y+4,z)
        if z in (4,10,16,21,26,32,37):put(31,y,z,'cyan_terracotta')
    for x in range(5,30):
        a=-6 if x>=9 else -5
        b=-4 if x>=9 else -5
        floor(x,x,-1,a,b,'polished_tuff')
        if 9<=x<=26:
            fill(x,x,-4,1,-7,-7,'stone_bricks')
            fill(x,x,-4,1,-3,-3,'stone_bricks')
            if x in (10,15,20,25):cover(x,x,3,-5,'calcite')
    # The two occupied lens stances retain polished tuff and their exact
    # optical targets. The inlaid rails track the existing fork centerlines.
    for (x,y,start),mat in LANES:
        for z in range(start,29):
            put(x,y-1,z,mat)
    for x in (-6,6):
        for z in (20,24,28):
            put(x,4,z,'deepslate_bricks')
            put(x,5,z,'deepslate_bricks')
    for z in (7,15):
        fill(-2,2,5,5,z,z,'deepslate_bricks')
        for x in (-2,2):
            put(x,4,z,'calcite')
    # Four coil gantries above the floor; keep western/eastern retreat open.
    for x in (10,16,23,27):
        fill(x,x,6,8,40,45,'deepslate_bricks')
        put(x,6,43,'copper_block')
    for z in range(-5,40):
        y=y_at[z]
        put(30,y-1,z,'cyan_terracotta')
    for x in range(5,30):
        put(x,-2,-5,'cyan_terracotta')
    for group in LIGHTS.values():
        for x,y,z in group:
            put(x,y,z,'sea_lantern')
    for nodes in (TRUNK,*BRANCHES,TAIL_LANE):
        for x,y,z in trace(nodes):
            clear.update(world((x,y+h,z)) for h in (0,1,2))
    assert not vox.keys()&clear,sorted(vox.keys()&clear)[:12]
    return vox

def load_old(raw,attachments):
    a,b,*_=terrain(raw)
    _,bands=shelves(raw)
    install=a|b
    for geo in bands.values():install.update(geo)
    with TemporaryDirectory(prefix='iceglass-shelf-jobs-') as work:
        groups=[]
        for key,data in bands.items():
            p=Path(work)/(key+'.json')
            p.write_text(json.dumps(job_for('articuno',key,data,raw)))
            groups.append(p)
        _,advance=whiteout(raw,groups)
    for g in advance.values():install.update(g)
    guard={(x,z) for x,y,z in install}
    hashes={}
    for path in attachments:
        blob=path.read_bytes();j=json.loads(blob)
        assert j['schema']=='origins.world-zero.sparse-job.v1' and j['mask_sha256']==sha256(raw).hexdigest()
        g=unpack(j); guard.update((x,z) for x,y,z in g)
        hashes[path.name]=sha256(blob).hexdigest()
    return install,guard,hashes

def walkable_palette(cells):
    # The shared regional walker has a deliberately narrow terrain palette.
    # Cyan and white terracotta are both dry, full collision cubes; only
    # normalize the authored Iceglass cells for its independent route check.
    return {p: ('white_terracotta' if m=='cyan_terracotta' else m) for p,m in cells.items()}


def walk_iceglass(cells,start):
    return vox_walk(walkable_palette(cells),start)


def validate(existing,delta,guard):
    assert not guard&{(x,z) for x,y,z in delta}
    old=vox_walk(existing,TAIL)
    assert old[OLD_ENTRY]==17 and OLD_RETURN in old
    mixed=vox_walk(existing|walkable_palette(delta),TAIL)
    assert old.keys()<=mixed.keys()
    def safe(p):
        x,y,z=p
        return delta.get((x,y-1,z)) in BLOCKS and all((x,y+i,z) not in delta for i in range(3))
    f=walk_iceglass(delta,ORIGIN);r=walk_iceglass(delta,world(OUT))
    assert f[world(OUT)]==r[ORIGIN] and all(p in mixed for p in (ORIGIN,world(OUT)))
    for seq in [TRUNK,*BRANCHES,TAIL_LANE]:
        for local in trace(seq):
            p=world(local)
            assert p in f and p in r and safe(p),(local,p)
    for label,local in (ROOMS|MARKS).items():
        p=world(local);assert p in f and p in r and safe(p),(label,local,p)
    branch_pts=[set(trace(t)) for t in BRANCHES]
    assert len(branch_pts[0]&branch_pts[1])==2
    by_group={n:[world(p) for p in positions] for n,positions in LIGHTS.items()}
    assert all(delta.get(p)=='sea_lantern' for group in by_group.values() for p in group)
    # Simulate the front lip no longer being crossable, without any changes
    # to the installed job. Check a return from all three room feet.
    cut={p:m for p,m in delta.items() if not (p[2]==ORIGIN[2] and ORIGIN[0]<=p[0]<=ORIGIN[0]+2)}
    escape=walk_iceglass(cut,world(OUT))
    assert ORIGIN not in escape
    assert all(world(p) in escape for p in ROOMS.values())
    for (x,y,start),mat in LANES:
        assert all(delta.get(world((x,y-1,z)))==mat for z in range(start,29))
    return dict(old_route_anchor=TAIL,old_entry_contact=OLD_ENTRY,front_threshold=ORIGIN,
        old_return_contact=OLD_RETURN,return_socket=world(OUT),
        previous_reachable_retained=len(old),old_entry_steps=old[OLD_ENTRY],old_return_steps=old[OLD_RETURN],
        through_steps=f[world(OUT)],reverse_steps=r[ORIGIN],fork_route_samples=list(map(len,branch_pts)),
        chambers={n:dict(feet=world(p),inside_steps=f[world(p)]) for n,p in ROOMS.items()},
        role_stances={n:world(p) for n,p in MARKS.items()},new_columns=len({(x,z) for x,y,z in delta}),
        reused_columns=0,guard_columns=len(guard),authored_blocks=len(delta),
        light_fixtures=by_group,front_lip_cut_return_steps={n:escape[world(p)] for n,p in ROOMS.items()})

def build(mask,out,attachments):
    raw=decompress(mask.read_bytes());dig=sha256(raw).hexdigest()
    old,guard,hashes=load_old(raw,attachments)
    delta=geometry(guard)
    proof=validate(old,delta,guard)
    job=job_for('articuno','iceglass_relay',delta,raw)
    id,chunks=parse_job(job,dig,parse_masks(json.loads(raw)))
    assert id=='iceglass_relay' and len(delta)==sum(len(c.cells) for c in chunks) and unpack(job)==delta
    out.mkdir(parents=True,exist_ok=True)
    path=out/'Iceglass-Relay-Sparse-Job.json'
    path.write_text(json.dumps(job,sort_keys=True,separators=(',',':'))+'\n')
    proof.update(schema='origins.world-zero.iceglass-relay-canonical.v1',name='Iceglass Relay',
                 realm='articuno',level=6,installed=False,live_mechanics=False,client_verified=False,
                 mask_sha256=dig,job_sha256=sha256(path.read_bytes()).hexdigest(),extra_guard_hashes=hashes)
    (out/'Iceglass-Relay-Geometry-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps(proof,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mask',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--guard',action='append',type=Path,default=[])
    a=p.parse_args();build(a.mask,a.out,a.guard)
