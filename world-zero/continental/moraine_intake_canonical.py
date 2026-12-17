"""Offline physical Moraine Intake: three native large-scale working chambers."""
import argparse,json
from collections import deque
from gzip import decompress
from hashlib import sha256
from math import floor
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from sparse_world import parse_masks,parse_job
from freight_and_outwash import job_for,vox_walk
from hangingwater_shelves import generate as shelves
from moraine_approach import terrain,END

ORIGIN=(-1791,84,-1104)
OLD_ENTRY=(-1791,84,-1105)
OLD_RETURN=(-1786,81,-1110)
THROAT=(0,0,0)
RETURN=(6,-3,-6)
HALLS={
 'Screen Gallery':(0,0,12),
 'Settling House':(1,-2,29),
 'Runner Vault':(19,-3,48),
}
CONTROLS={
 'Screen Lever':(-3,0,13),
 'Settling Gauge':(8,-2,28),
 'Runner Ledge':(21,-3,47),
}
# Raw line strings preserve four-neighbor movements; no teleport or runtime.
MAIN=(
 (0,0,0),(0,0,18),(0,-1,19),(0,-1,20),(0,-2,21),(0,-2,35),
 (0,-3,36),(0,-3,42),(0,-3,48),(28,-3,48),(28,-3,-6),(6,-3,-6),
)
MAT={'stone','tuff','polished_tuff','stone_bricks','andesite','calcite','deepslate',
     'deepslate_bricks','blackstone','smooth_basalt','cyan_terracotta','copper_block',
     'stripped_spruce_log','spruce_planks','packed_ice','white_terracotta','sea_lantern'}

def world(local):return tuple(a+b for a,b in zip(ORIGIN,local))
def axis(nodes):
    result=[]
    for a,b in zip(nodes,nodes[1:]):
        x,y,z=a;x1,y1,z1=b
        dist=abs(x1-x)+abs(z1-z)
        assert dist and (x==x1)!=(z==z1)
        dx=(x1>x)-(x1<x);dz=(z1>z)-(z1<z)
        step=[(x+dx*n,round(y+(y1-y)*n/dist),z+dz*n) for n in range(dist)]
        result.extend(step)
    return result+[nodes[-1]]

def fixture_design():
    # Rooms use their existing roof/sill positions. Each strip has a distinct
    # silhouette: transverse timber, twin pale channels, then the runner fan.
    return {
        'screen_gantries':[(x,5,z,'sea_lantern' if x in (-2,2) else 'stripped_spruce_log')
                           for z in (8,13,16) for x in range(-4,5)],
        'settling_gauges':[(x,5+max(0,3-abs(x)//3)-1,z,
                            'sea_lantern' if abs(x)==5 else 'calcite')
                           for z in (24,29,33) for x in (-7,-6,-5,5,6,7)
                           if abs(x)<={24:7,29:9,33:7}[z]],
        'runner_hardware':[(x,y,z,material)
                           for x in (10,14,18,22,26)
                           for y,z,material in ((4,45,'copper_block'),(5,46,'sea_lantern'),
                                                (5,47,'copper_block'),(5,48,'sea_lantern'))],
        'inspection_return':[(27,-4,z,'cyan_terracotta') for z in range(-5,47)]+
                            [(28,2,z,'sea_lantern') for z in (2,8,15,22,29,36,42)],
    }


def fit_fixtures(blocks):
    for name, fixtures in fixture_design().items():
        for x,y,z,material in fixtures:
            p=world((x,y,z))
            assert p in blocks,('Moraine fixture would change geometry',name,p)
            blocks[p]=material


def craft(prior, *, with_fixtures=True):
    b={};air=set()
    def put(x,y,z,m):
        assert -11<=x<=34 and -13<=y<=15 and -8<=z<=58 and m in MAT,(x,y,z,m)
        p=world((x,y,z))
        if (p[0],p[2]) in prior: return
        b[p]=m
    def mass(x0,x1,y0,y1,z0,z1,m):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                for y in range(y0,y1+1):put(x,y,z,m)
    def floor(x0,x1,y,z0,z1,kind='andesite'):
        mass(x0,x1,y-5,y-2,z0,z1,'stone')
        mass(x0,x1,y-1,y-1,z0,z1,kind)
    def walls(x0,x1,y,h,z,stone='tuff'):
        mass(x0,x0,y-3,y+h,z,z,stone)
        mass(x1,x1,y-3,y+h,z,z,stone)
        for x in (x0,x1):
            put(x,y+h,z,'calcite' if x==x0 else 'andesite')
    def protect(centre):
        x,y,z=centre
        air.update(world((x,y+i,z)) for i in range(3))

    # External narrow ankle at the exact old edge; dry quick widening.
    for z in range(7):
        xl=0 if z==0 else -1 if z<3 else -2 if z<5 else -3
        xr=1 if z<2 else 2 if z<4 else 3
        floor(xl,xr,0,z,z)
    for x,z,h in [(-2,3,1),(-3,5,2),(3,3,1),(4,5,2),(4,6,3),
                   (-4,7,5),(-5,8,8),(-5,9,9),(-5,10,8),(-6,11,7)]:
        mass(x,x,-4,h,z,z,'tuff')
        put(x,h,z,'calcite')
    for x,z,h in [(1,5,4),(2,5,4),(3,5,4),(-1,6,5),(0,6,5),(1,6,5),(2,6,5),(3,6,5)]:
        put(x,h,z,'polished_tuff')

    # Chamber 1: long screening hall, high notch and staggered filter posts.
    # All grates are stone/wood enough for the dry compiler; neither decorative
    # gates nor slats close the player lane.
    for z in range(7,19):
        w=4 if z in (7,8,17,18) else 5
        floor(-w,w,0,z,z,'andesite')
        walls(-w-1,w+1,0,5 if z<10 else 6,z)
        for x in range(-w-1,w+2):put(x,6+int(abs(x)<=2),z,'deepslate_bricks')
        if z in (8,13,16):
            mass(-w,-w,0,4,z,z,'stripped_spruce_log')
            mass(w,w,0,4,z,z,'stripped_spruce_log')
            mass(-w,w,5,5,z,z,'spruce_planks')
        for x in (-3,3):
            if z in (10,12,15):put(x,1,z,'copper_block')
    for x in (-5,5):
        mass(x,x,0,1,12,15,'smooth_basalt')
    # Maintain a visual gap alongside controls: copper clipped to a solid block.
    put(-4,0,13,'stone_bricks')
    put(-4,1,13,'copper_block')
    for z,y in ((19,-1),(20,-1),(21,-2)):
        floor(-2,2,y,z,z,'polished_tuff');walls(-3,3,y,4,z)
        mass(-3,3,y+5,y+5,z,z,'deepslate_bricks')

    # Chamber 2: broad two-sided settlement cistern. Four dry full-block bridges
    # connect visible decks over a deep ceramic meltwater trace. The floor of
    # the trace is solid and closed, but is not part of the intended walking graph.
    for z in range(22,36):
        w={22:5,23:6,24:7,25:8,26:9,27:9,28:9,29:9,30:9,31:8,32:8,33:7,34:6,35:5}[z]
        floor(-w,w,-2,z,z,'polished_tuff')
        walls(-w-1,w+1,-2,7,z)
        for x in range(-w-1,w+2):
            base=5+max(0,3-abs(x)//3)
            put(x,base,z,'deepslate_bricks')
            if z in (24,29,33):put(x,base-1,z,'stone_bricks')
        if z in (26,30,34):
            for x in (-(w-1),w-1):
                mass(x,x,-2,2,z,z,'stripped_spruce_log')
    for z in range(24,34):
        if z in (25,29,33):continue
        for x in (-6,-5,5,6):
            k=world((x,-3,z))
            if k in b:b.pop(k)
            if world((x,-4,z)) in b:put(x,-4,z,'cyan_terracotta')
        put(-7,-2,z,'stone_bricks')
        put(7,-2,z,'stone_bricks')
    # Warm gauge tab placed by the lateral dry bridge, not in the aisle.
    mass(9,9,-2,0,27,28,'stone_bricks')
    put(9,1,28,'copper_block')
    put(8,-3,28,'polished_tuff')

    # Chamber 3: transverse runner bay fed under the drain gate. Fat walls at
    # the elbows and skinny cantilever ribs along the long low side differentiate it.
    for z in range(36,42):
        w=3 if z<39 else 5
        floor(-w,w,-3,z,z);walls(-w-1,w+1,-3,5,z)
        mass(-w,w,2,2,z,z,'deepslate')
    for x in range(-5,31):
        left=42 if x<6 else 43 if x<12 else 44
        right=51 if x<6 else 53 if x<18 else 52
        floor(x,x,-3,left,right,'andesite')
        if x not in (-2,-1,0,1,2,26,27,28,29,30):
            mass(x,x,-5,4,left-1,left-1,'tuff')
        mass(x,x,-5,4,right+1,right+1,'tuff')
        for z in range(left,right+1):
            roof=5 if abs(z-48)<3 else 4
            put(x,roof,z,'deepslate_bricks')
            if x in (3,9,15,23,29):put(x,roof-1,z,'andesite')
        if 9<=x<=24 and x not in (12,20):
            # Dry runner platform: reachable highside and a clear escape lane.
            for z in (50,51):
                put(x,-2,z,'smooth_basalt')
                if x in (9,13,16,19,23):put(x,-1,z,'copper_block')
            if x in (10,14,17,21,24):put(x,-2,46,'cyan_terracotta')
    mass(-6,-6,-5,5,42,52,'stone_bricks')
    mass(31,31,-5,5,43,53,'tuff')
    for x,z in [(0,52),(18,52),(26,51)]:
        put(x,-2,z,'stone_bricks')
        put(x,-1,z,'copper_block')

    # Return bypass: one outer inspection causeway with measured walls and
    # visible cyan scale sills, no portals or re-entry to prior X/Z columns.
    for z in range(-6,48):
        floor(26,30,-3,z,z,'polished_tuff')
        if -6<z<43:
            for x in (25,31):mass(x,x,-5,1,z,z,'stone_bricks')
        if z in (2,8,15,22,29,36,42):
            mass(25,31,2,2,z,z,'deepslate_bricks')
        if z in (3,10,17,24,31,39):
            put(30,-2,z,'cyan_terracotta')
            put(31,0,z,'copper_block')
    for x in range(6,27):
        left=-7 if x>=8 else -6
        right=-5 if x>=8 else -6
        floor(x,x,-3,left,right,'andesite')
        if 11<x<24:
            for z in (-8,-4):mass(x,x,-4,0,z,z,'tuff')
    for q in axis(MAIN):protect(q)
    # These are explicit clear-space contracts, NOT air writes: carving prior
    # material is forbidden. Assert against our own final solids at end.
    assert not air & b.keys(),list(sorted(air & b.keys()))[:8]
    if with_fixtures:fit_fixtures(b)
    return b

def check(before,shelf,new):
    old=before|shelf;merged=old|new
    assert not {(x,z) for x,y,z in old}&{(x,z) for x,y,z in new}
    def dry(q,n=2):
        x,y,z=q
        return merged.get((x,y-1,z)) in MAT and all((x,y+i,z) not in merged for i in range(n))
    base=vox_walk(old,END)
    assert base[OLD_ENTRY]==20 and base[OLD_RETURN]==30
    assert old.get((OLD_ENTRY[0],OLD_ENTRY[1]-1,OLD_ENTRY[2])) is not None
    f=vox_walk(merged,END);rel=vox_walk(merged,world(RETURN));rev=vox_walk(merged,world(THROAT))
    for point in axis(MAIN):
        p=world(point)
        assert dry(p,3) and p in f and p in rel and p in rev,('unsafe main',point,p)
    for k,p in (HALLS|CONTROLS).items():assert dry(world(p),3) and world(p) in f and world(p) in rel,(k,p)
    # Route must reach the return socket entirely inside the dungeon, rather
    # than bypassing via old terrain when measuring distance.
    circle=vox_walk(new,world(THROAT));other=vox_walk(new,world(RETURN))
    assert world(RETURN) in circle and circle[world(RETURN)]==other[world(THROAT)]
    assert all(world(p) in circle for p in HALLS.values())
    before_depart=vox_walk(old,END);after_depart=vox_walk(merged,END)
    assert before_depart.keys()<=after_depart.keys()
    assert OLD_ENTRY in rev and OLD_RETURN in rel and old.keys()&new.keys()==set()
    return dict(preserved_old_walkable=len(before_depart),existing_anchor=list(END),
        threshold=list(world(THROAT)),entry_contact=list(OLD_ENTRY),
        return_socket=list(world(RETURN)),return_contact=list(OLD_RETURN),
        sealed_controls=False,physical_loop_steps=circle[world(RETURN)],reverse_inside_steps=other[world(THROAT)],
        corridor_samples=len(axis(MAIN)),
        chambers={k:dict(feet=list(world(p)),inside_steps=circle[world(p)]) for k,p in HALLS.items()},
        control_stances={k:list(world(p)) for k,p in CONTROLS.items()},
        cycle_duration_reference_seconds=round(circle[world(RETURN)]/4.317,1))

def output_geo(mask,out):
    raw=decompress(mask.read_bytes());dig=sha256(raw).hexdigest()
    base,route,*_=terrain(raw)
    s,groups=shelves(raw)
    old=base|route;shelf={}
    for g in groups.values():shelf.update(g)
    used={(x,z) for x,y,z in old|shelf}
    delta=craft(used)
    proof=check(old,shelf,delta)
    # Partition by actual geometry to stay within compiler block budgets
    # while never owning a prior column or overlapping another new job column.
    lanes=[{},{}]
    for p,m in delta.items():
        x,y,z=p
        lanes[0 if x<ORIGIN[0]+23 else 1][p]=m
    out.mkdir(parents=True,exist_ok=True)
    masks=parse_masks(json.loads(raw));reports=[]
    for k,data in zip(('moraine_rooms','moraine_return'),lanes):
        job=job_for('articuno',k,data,raw)
        jid,steps=parse_job(job,dig,masks)
        assert jid==k and sum(len(q.cells) for q in steps)==len(data)
        path=out/(k+'.json')
        path.write_text(json.dumps(job,sort_keys=True,separators=(',',':'))+'\n')
        reports.append(dict(job=k,sha256=sha256(path.read_bytes()).hexdigest(),blocks=len(data),chunks=len(steps)))
    proof.update(schema='origins.world-zero.moraine-intake-canonical.v1',name='Moraine Intake',realm='articuno',
                  required_level=3,authored_blocks=len(delta),authored_columns=len({(x,z) for x,y,z in delta}),
                  old_columns=len(used),reused_old_columns=0,
                  wayfinding={name:{'replaced_solids':len(f),'lamps':sum(q[3]=='sea_lantern' for q in f)}
                              for name,f in fixture_design().items()},prior_shelf_join=s['new_join'],
                  geometry_only=True,runtime_installed=False,client_verified=False,mask_sha256=dig,jobs=reports)
    (out/'Moraine-Intake-Geometry-Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps(proof,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mask',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();output_geo(a.mask,a.out)
