"""Large additive dry Moltres field between Scoria and the Ashford approach."""
from argparse import ArgumentParser
from collections import Counter, deque
from gzip import decompress
from hashlib import sha256
import json
from math import cos, exp, hypot, sin
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/n) for n in ('continental','wildlife','platform','qa')]
from fulgar_backwater import reach
from galespine_lee_spall import records
from gustbreak_private_habitats import read_region
from rimefold_basin import MASK,pinned,req,write_packets,zip_item
from sparse_world import parse_masks

BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
ASH='accb8a11330ad05c3afcb207263fa34109f144886d063d9bc0e1048c103fd606'
SCORIA='70e8784cce1422f2a8325e8d8e7e08c9f75d9cf7dbd1b0f64290f7ae125f674e'
NAMES=('region/r.-3.1.mca','region/r.-2.1.mca')
LIMITS=(-1536,-905,520,1005)
ADJ=((1,0),(-1,0),(0,1),(0,-1))
# Western neck follows the existing ridge towards Dove Gully; three lobes
# open SE below the old Scoria shoulder and taper abruptly in different places.
BANDS=((642,-1474,-1282),(653,-1503,-1212),(671,-1527,-1164),(694,-1518,-1110),
       (716,-1494,-1040),(740,-1493,-1002),(759,-1475,-980),(782,-1462,-987),
       (808,-1439,-1039),(826,-1416,-1067),(850,-1375,-1081),(869,-1345,-1113),
       (889,-1307,-1130),(912,-1278,-1166),(922,-1237,-1181))
BASIN_ORIGIN=(-1271,817)
GROVES=((-1371,785),(-1218,891),(-1178,819),(-1088,759))


def sha(raw):return sha256(raw).hexdigest()


def near(p):
    x,z=p
    return tuple((x+dx,z+dz) for dx,dz in ADJ)


def footprint(top,mask):
    f=set()
    for (z0,l0,r0),(z1,l1,r1) in zip(BANDS,BANDS[1:]):
        for z in range(z0,z1+1):
            t=(z-z0)/(z1-z0)
            for x in range(round(l0+(l1-l0)*t),round(r0+(r1-r0)*t)+1):
                if (x,z) in top:continue
                req(mask.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)), 'not in the exact Moltres mask')
                f.add((x,z))
    return f


def anchors(area,top):
    owner={}
    for p in sorted(area):
        old=[top[n] for n in near(p) if n in top]
        if old:owner[p]=(round(sum(old)/len(old)),0)
    queue=deque(owner)
    while queue:
        p=queue.popleft()
        h,k=owner[p]
        for q in near(p):
            if q in area and q not in owner:
                owner[q]=(h,k+1);queue.append(q)
    req(len(owner)==len(area),'terrain lacks an existing contiguous edge')
    return owner


def sculpt(x,z,base,d):
    # Dark uphill hogbacks are different landforms from the rust weathering
    # fans. Lower tributaries wind around them rather than making a grid.
    main=803+19*sin((x+1406)/57)-.11*(x+1270)
    branch=750+20*sin((x+1415)/72)+.11*(x+1270)
    wash=max(exp(-((z-main)/10)**2),.85*exp(-((z-branch)/13)**2))
    shoulder=max(sum(s*exp(-((x-a)/rx)**2-((z-b)/rz)**2) for a,b,rx,rz,s in (
        (-1439,705,49,37,15),(-1307,733,66,19,12),(-1231,789,35,21,14),
        (-1160,760,43,30,10),(-1210,879,50,19,10))),0)
    fan=exp(-((x+1097)/91)**2-((z-786)/89)**2)
    toe=2*sin(z/26+x/41)+1.4*cos(z/14-x/34)
    blend=min(1,d/24)
    h=round(base*(1-blend)+(94+shoulder-11*wash-4*fan+toe)*blend)
    return h,wash,shoulder,fan


def material_v2(x,z,y,depth,wash,ridge,fan,quartz,slope):
    """Deterministic weathering on a tilted volcanic formation, not independent noise."""
    # A bedding surface tilted east and down the wash. Three long rock tongues
    # interrupt its strata; broad connected outcrops become exposed on scarps.
    datum=y-.027*(x+1280)+.043*(z-800)-1.9*sin(z/32+x/49)-1.2*cos(x/25)
    seam=(datum+.3*sin(z/14))%8
    ribbon=sin((z+12*sin(x/41))/27-x/61)+.65*cos(x/37+z/52)
    melt=max(exp(-((x-a)/rx)**2-((z-b)/rz)**2)
             for a,b,rx,rz in ((-1405,744,35,21),(-1295,775,41,19),(-1178,824,24,35),(-1080,758,32,15)))
    pocket=sin(x/15+z/22)+.56*cos(z/8-x/33)
    bank=exp(-((wash-.49)/.17)**2)
    ash=max(0,wash-.42)+.24*bank
    if depth==0:
        if quartz:return 'calcite'
        if wash>.72:
            if .1<ribbon<.66 and pocket>.03:return 'clay'
            if pocket>.47:return 'cobblestone'
            return 'tuff' if ribbon>-.47 else 'andesite'
        if melt>.49 and (slope or ridge>5 or seam>4.9):
            return 'blackstone' if seam>4.05 or pocket>.33 else 'basalt'
        # Ash collects on the sheltered downstream faces. The oxidized
        # orange cap remains discontinuous and never paints every fan surface.
        if zone_oxide(fan,ribbon,seam,bank):
            return 'yellow_terracotta' if .34<bank and .9<seam<1.8 else 'terracotta'
        if (.4<bank and pocket>.38) or (melt>.3 and ribbon<-.23):
            return 'smooth_basalt'
        if ridge>4 and pocket>.25:return 'basalt'
        return 'tuff' if ash+pocket*.32>-.11 else 'andesite'
    # Covering all depths avoids the anonymous gray faces seen in V1. The
    # ash ribbon follows the same real fold into the exposed side slopes.
    if quartz and depth<=2:return 'calcite'
    if .6<seam<1.9 and (ribbon>-.18 or fan>.28):
        return 'terracotta' if pocket<.44 else 'yellow_terracotta'
    if melt>.38 and (seam>=3.2 or slope):
        return 'blackstone' if seam>5.9 else 'basalt'
    if ash>.20 and .9<seam<3.3:
        return 'clay' if wash>.78 and pocket>.04 else 'tuff'
    return 'andesite' if seam<3.8 else 'tuff' if ribbon>-.4 else 'basalt'


def zone_oxide(fan,ribbon,seam,bank):
    return ((fan>.27 and ribbon>-.03 and seam<3.45)
            or (bank>.40 and ribbon>.53 and seam<2.75)
            or (fan>.62 and ribbon>-.46 and 4.4<seam<6.1))


def walk(closed,a,b,avoid=frozenset()):
    """Reciprocal dry voxel movement, fixed old endpoints and real headroom."""
    q=deque([a]);par={a:None}
    while q:
        x,y,z=p=q.popleft()
        if p==b:
            path=[p]
            while par[path[-1]] is not None:path.append(par[path[-1]])
            return path[::-1]
        for dx,dz in ADJ:
            u,v=x+dx,z+dz
            if not LIMITS[0]<=u<=LIMITS[1] or not LIMITS[2]<=v<=LIMITS[3]:continue
            for h in (y,y-1,y+1):
                n=u,h,v
                if n in par or n in avoid or (u,h-1,v) not in closed or any((u,h+j,v) in closed for j in range(3)):continue
                if (h>y and (x,y+3,z) in closed) or (h<y and (u,h+3,v) in closed):continue
                par[n]=p;q.append(n)
    return []


def make(base,mask_path,ash_path,scoria_path,*,material_v2_enabled=False):
    pinned(base.read_bytes(),BASE)
    ash=json.loads(pinned(ash_path.read_bytes(),ASH));scoria=json.loads(pinned(scoria_path.read_bytes(),SCORIA))
    with ZipFile(base) as z:
        raw={n:z.read(n) for n in NAMES}
    old={n:read_region(raw[n],i-3,1) for i,n in enumerate(NAMES)}
    static=old[NAMES[0]]|old[NAMES[1]]
    top={}
    for x,y,z in static:top[x,z]=max(top.get((x,z),-64),y)
    mask=parse_masks(json.loads(decompress(pinned(mask_path.read_bytes(),MASK))))['moltres']
    area=footprint(top,mask);outline=anchors(area,top)
    hmap={};ground={};zones=Counter();legacy_surface={};v2_colors=Counter()
    sample={p:sculpt(*p,*v) for p,v in outline.items()} if material_v2_enabled else {}
    for (x,z),(base_h,d) in outline.items():
        y,wash,ridge,fan=sample[x,z] if material_v2_enabled else sculpt(x,z,base_h,d)
        hmap[x,z]=y
        quartz=abs(x+1192+.5*(z-806)+11*sin(z/18))<2.8 and ridge>5 and 761<z<861
        if quartz:
            surface='calcite';zones['cut mineral rib']+=1
        elif wash>.64:
            surface='tuff' if sin(z/9+x/12)>.02 else 'cobblestone'
            zones['scoured wash']+=1
        elif ridge>5 and sin(x/13+z/20)>.15:
            surface='basalt' if ridge>7 else 'blackstone';zones['cooled hogback']+=1
        elif fan>.34 or sin(x/34+z/27)>.1:
            surface='terracotta';zones['oxidized outwash']+=1
        else:
            surface='tuff' if sin(z/13+x/26)>.25 else 'andesite';zones['dry lee slope']+=1
        legacy_surface[x,z]=surface
        slope=any(y-(sample[p][0] if p in sample else top.get(p,y))>=1 for p in near((x,z))) if material_v2_enabled else False
        if material_v2_enabled:
            surface=material_v2(x,z,y,0,wash,ridge,fan,quartz,slope)
            v2_colors[surface]+=1
        for h in range(y-7,y+1):
            # Thin dark cooling seams follow the profile; unlike random ore
            # markers, all light bands are geological solids without drops.
            m='tuff' if (h+round(2*sin(z/31)+sin(x/19)))%6<=2 else 'basalt'
            if quartz and h in (y-1,y-2):m='calcite'
            if material_v2_enabled and h!=y:
                m=material_v2(x,z,h,y-h,wash,ridge,fan,quartz,slope)
            ground[x,h,z]=surface if h==y else m
    ecology={};trees=[]
    for i,(a,b) in enumerate(GROVES):
        for z0 in range(b-12,b+13,7):
            for x0 in range(a-21,a+22,8):
                x=x0+round(2*sin(x0*.65+z0*.91));z=z0+round(2*cos(z0*.44-x0*.76))
                if (x,z) not in area:continue
                y=hmap[x,z]
                fringe={(x+dx,z+dz) for dx in range(-2,3) for dz in range(-2,3)}
                if (outline[x,z][1]<10 or legacy_surface[x,z] not in ('andesite','tuff') or
                        any(p not in area for p in fringe) or any(hypot(x-u,z-v)<6 for u,_,v in trees)):
                    continue
                n=4+(x+z+i)%3
                for k in range(1,n+1):ecology[x,y+k,z]='spruce_log'
                for k,w in enumerate((1,1,2,1)):
                    for dx in range(-w,w+1):
                        for dz in range(-w,w+1):
                            p=x+dx,y+n-k,z+dz
                            if abs(dx)+abs(dz)<=w+1 and p not in ground:
                                ecology.setdefault(p,'spruce_leaves')
                ecology[x,y+n+1,z]='spruce_leaves'
                trees.append((x,y+1,z))
    added=ground|ecology
    composed=static|added
    req(len(area)>=50_000 and not static.keys()&added.keys(),'tiny footprint or old solids edited')
    req(not top.keys()&{p[::2] for p in added},'previous column overwritten')
    signed={tuple(p) for path in scoria['routes']+[ash['main_route'],ash['optional_route']] for p in path
            if LIMITS[0]<=p[0]<=LIMITS[1] and LIMITS[2]<=p[2]<=LIMITS[3]}
    witness={(x,y+j,z) for x,y,z in signed for j in (-1,0,1,2)}
    req(len(signed)>200 and all(static.get(p)==composed.get(p) for p in witness),
        'signed route changed')
    start=(BASIN_ORIGIN[0],hmap[BASIN_ORIGIN]+1,BASIN_ORIGIN[1])
    scoria_return=(-1077,99,663)
    ashford_return=tuple(next(p for p in ash['main_route'] if p[0]==-1487 and 650<=p[2]<=700))
    east=walk(composed,start,scoria_return)
    west=walk(composed,start,ashford_return,avoid=set(east[1:]))
    req(east and west,f'At least one independent retreat fails reciprocal headroom: {len(east)}, {len(west)}')
    overlap=set(east)&set(west)
    req(len(overlap)==1,'Retreat options collapse into the same ground route')
    reach_back=reach(composed,start,LIMITS)
    reachable=sum((x,h+1,z) in reach_back for (x,z),h in hmap.items())
    req(reachable>=len(area)*.90,'terrain has insufficient dry reachable area')
    output={}
    for i,k in enumerate(NAMES):
        region_new={p:m for p,m in added.items() if p[0]//512==i-3}
        newer,_=write_packets(raw[k],records(raw[k]),region_new)
        req(read_region(newer,i-3,1)==old[k]|region_new,'native encoded block mismatch')
        output[k]=newer
    proof=dict(schema='origins/scoria-runoff-basin/1',source=BASE,land_use='dry Moltres geomorphology only',
               columns=len(area),ground_voxels=len(ground),spruce=len(trees),signed_route_stances_preserved=len(signed),
               old_occupied_columns_edited=0,landforms=dict(zones),fluids=False,spawns=False,
               resource_nodes=False,activation_authorized=False,reachable_surface_columns=reachable,
               retreats=dict(from_basin=start,to_scoria=east,to_cinderline_bound_ashford=west,
                             scoria_steps=len(east)-1,ashford_steps=len(west)-1,shared_feet=len(overlap),
                             existing_ashford_edges_to_quarry_apron=len(ash['main_route'])-1-ash['main_route'].index(list(ashford_return)),
                             quarry_apron=ash['end']),
               no_class_dungeon_gate_test=True,
               regions={n:dict(source=sha(raw[n]),sha256=sha(output[n]),chunks=len(records(output[n])),
                               dry_blocks=len(read_region(output[n],i-3,1))) for i,n in enumerate(NAMES)})
    if material_v2_enabled:
        proof['surface_variant']='erosional-strata-v2'
        proof['surface_material_distribution']=dict(v2_colors)
    return output,proof,hmap,static,composed


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','mask','ash-proof','scoria-proof','out'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--material-v2',action='store_true',help='Separate offline material-only review; stock V1 preserved')
    a=p.parse_args()
    regions,proof,_,_,_=make(a.base,a.mask,a.ash_proof,a.scoria_proof,material_v2_enabled=a.material_v2)
    with ZipFile(a.out,'x') as z:
        for name,raw in regions.items():zip_item(z,name,raw)
        zip_item(z,'Scoria-Runoff-Basin-Proof.json',(json.dumps(proof,indent=2,sort_keys=True)+'\n').encode())
    print(json.dumps({k:v for k,v in proof.items() if k!='retreats'},indent=2,sort_keys=True))
