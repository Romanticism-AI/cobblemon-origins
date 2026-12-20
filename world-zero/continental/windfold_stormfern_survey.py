"""Three distinct OFF Herbalist workfaces and a native dry resource circuit."""
from argparse import ArgumentParser
from collections import Counter,deque
from math import dist
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'platform')]
from windfold_tread_review import SOILS,PLANTS,load,sha,chunk,encode,rebuild_region,zip_item
from zapdos_windfold_grove import need
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk,chunk_nbt

PARENT='5e75f7f7d5228219ee7e3cad32619c37f7a9142c8aad9b350c81b995de608d06'
ECO='b798b3f9646525b9fdcb5d6c89b68c482f742c0d4fb5a80b1b22faf9d6067997'
BOX=(2469,-985,2586,-931)
# North of the route, in distinct glade niches rather than beside each other.
SITES=(
 ('Runnel Shelf',(2564,-951),(2564,-955),2,3,(-1,1)),
 ('Split Rib Seam',(2538,-965),(2538,-970),3,3,(1,1)),
 ('Stonebraid Seep',(2504,-960),(2500,-960),2,3,(-1,1)),
)
# Irregular two faces separated by a native-width moss split; flanking
# spurs stitch into the earth rather than forming freestanding slabs.
RIB=(
 (2534,-976,2,1,3),(2533,-975,2,2,4),(2534,-974,2,1,4),
 (2534,-973,1,1,4),(2535,-972,1,2,3),(2534,-971,1,1,2),
 (2540,-976,1,2,2),(2541,-975,2,1,3),(2542,-974,1,2,4),
 (2542,-973,1,1,4),(2541,-972,1,1,3),(2541,-971,1,1,2),
)
STONES=((2567,-957,2,1,2),(2567,-954,1,1,2),(2566,-957,1,2,2),
        (2502,-964,1,2,2),(2498,-963,2,1,3),(2497,-962,1,2,2))
CARDINAL=((1,0),(-1,0),(0,1),(0,-1))

def ground(base):
    tops={}
    for (x,y,z),m in base.items():
        if m in SOILS:tops[x,z]=max(tops.get((x,z),-65),y)
    return tops

def clear(w,p):return w.get(p,'minecraft:air') in PLANTS|{'minecraft:air'}
def standable(w,p):
    x,y,z=p
    return not clear(w,(x,y-1,z)) and clear(w,p) and clear(w,(x,y+1,z))

def walking(w,start,end,forbidden=frozenset()):
    need(standable(w,start) and standable(w,end),'Circuit endpoint not dry or head blocked')
    q=deque([start]);seen={start:None}
    while q and end not in seen:
        x,y,z=p=q.popleft()
        for dx,dz in CARDINAL:
            for dy in (0,1,-1):
                t=x+dx,y+dy,z+dz
                if t in seen or (t[0],t[2]) in forbidden or not standable(w,t):continue
                if dy>0 and not clear(w,(x,y+2,z)):continue
                if dy<0 and not clear(w,(t[0],y+1,t[2])):continue
                q.append(t);seen[t]=p
    need(end in seen,'No dry ordinary circuit between '+str(start)+' and '+str(end))
    p=end;path=[p]
    while p!=start:p=seen[p];path.append(p)
    return path[::-1]

def sight(w,stand,target):
    x,y,z=stand;X,Y,Z=target
    start=x+.5,y+1.62,z+.5;end=X+.5,Y+.48,Z+.5
    # Exact grid-entry traversal: don't assume a dense sample cannot skip
    # a thin corner crossing. At edge/corner hits step simultaneous axes.
    cell=[int(v//1) for v in start]
    delta=[b-a for a,b in zip(start,end)]
    sign=[1 if t>0 else -1 if t<0 else 0 for t in delta]
    next_face=[((c+(d>0))-o)/t if d else float('inf')
               for c,d,o,t in zip(cell,sign,start,delta)]
    quantum=[abs(1/t) if t else float('inf') for t in delta]
    while True:
        if tuple(cell)==target:break
        if not clear(w,tuple(cell)):return None
        nxt=min(next_face)
        if nxt>1.0:return None
        for i,t in enumerate(next_face):
            if abs(t-nxt)<1e-12:
                cell[i]+=sign[i];next_face[i]+=quantum[i]
    return round(dist(start,end),3)

def design(before,base,trail):
    floor=ground(base);placed={};caps={}
    guards={(x+dx,z+dz) for x,y,z in trail for dx in (-1,0,1) for dz in (-1,0,1)}
    def emit(x,y,z,m):
        if (x,z) in guards or (x,y,z) in before:return False
        if (x,z) not in floor:return False
        placed[x,y,z]='minecraft:'+m;return True
    def moss(x,z):
        p=x,floor[x,z],z
        need(p in before and before[p] in SOILS,'Invalid original workface surface')
        if before[p]!='minecraft:moss_block':caps[p]='minecraft:moss_block'
    for x,z,rx,rz,n in RIB+STONES:
        level=floor[x,z]
        for dz in range(-rz,rz+1):
            for dx in range(-rx,rx+1):
                a,b=x+dx,z+dz
                e=(dx/rx)**2+(dz/rz)**2
                if e>1.03 or (a,b) not in floor:continue
                cap=level+round(n*(1-e*.73))
                for y in range(floor[a,b]+1,cap+1):
                    k='basalt' if y>=level+2 and (dx+dz+y)%7!=2 else ('tuff' if y<=level+1 else 'andesite')
                    emit(a,y,b,k)
    rows=[];forbidden=set()
    for name,stand,bed,rx,rz,slate in SITES:
        x,z=bed;need(bed not in guards,'Workface overlaps marked dry trail')
        patch=[]
        for dz in range(-rz,rz+1):
            for dx in range(-rx,rx+1):
                a,b=x+dx,z+dz
                if ((dx+slate[0]*dz*.30)/rx)**2+(dz/rz)**2>1.03 or (a,b) in guards:continue
                y=floor[a,b]
                if (a,y+1,b) in before or (a,y+1,b) in placed:continue
                moss(a,b)
                if (dx,dz)==(0,0) or (dx*7+dz*9+z)%7 in (1,2,5,6):
                    emit(a,y+1,b,'fern')
                    patch.append([a,y+1,b])
                forbidden.add((a,b))
        bed_pos=(x,floor[x,z]+1,z)
        need(placed.get(bed_pos)=='minecraft:fern' and len(patch)>=6,'Stormfern geometry not recognizable')
        feet=(stand[0],floor[stand]+1,stand[1])
        forbidden.discard(stand)
        rows.append({'name':name,'stand':list(feet),'plantTarget':list(bed_pos),
                     'fernWitnesses':patch,'profession':'Herbalist','material':'Stormfern Fiber',
                     'status':'proposed_off','qualityAssigned':False,'dropsIssued':False})
    world=before|caps|placed
    for row in rows:
        view=sight(world,tuple(row['stand']),tuple(row['plantTarget']))
        need(view is not None and 2.0<=view<=5.75,'Blocked/herbalist out-of-range at '+row['name']+': '+str(view))
        row['eyeTargetDistance']=view
    enter,leave=tuple(trail[81]),tuple(trail[195])
    nodes=[enter,*[tuple(r['stand']) for r in rows],leave]
    branches=[]
    for a,b in zip(nodes,nodes[1:]):
        route=walking(world,a,b,forbidden)
        branches.append(route)
    marked=[tuple(w) for w in trail[81:196]][::-1]
    need(all(standable(world,w) for w in marked) and len(marked)>100,'Signed return lost')
    counts=[len(p)-1 for p in branches]
    need(counts[1]>=22 and counts[2]>=22 and max(counts)<=100,'Resource stands insufficiently spaced or disconnected')
    need(sum(counts)+len(marked)-1>=200,'No meaningful closed gathering circuit')
    return placed,caps,{'sites':rows,'branchPaths':[[list(p) for p in a] for a in branches],
              'markedReturnFeet':[list(w) for w in marked],'branchSteps':counts,
              'markedReturnSteps':len(marked)-1,'totalDryCircuitSteps':sum(counts)+len(marked)-1,
              'landmark':{'name':'Split Rib','naturalSplitBasalt':True,'centerXZ':[2538,-973]},
              'registered':False,'nativePlayer':False,'visualApproval':False}

def build(parent,ecology,out):
    need(sha(parent.read_bytes())==PARENT and sha(ecology.read_bytes())==ECO,'Wrong exact resource substrate')
    opts={'persistent_spruce':True,'wetland_plants':True,'extra_dry':{'moss_block'}}
    with ZipFile(parent) as p,ZipFile(ecology) as original:
        meta=json.loads(p.read('geometry-receipt.json'))
        trail=meta['composition']['windfoldGrove']['centerLineFeet']
        all_packets,worlds=load((p,original),BOX)
        additions,caps,proof=design(worlds[p],worlds[original],trail)
        changed={}
        for (x,y,z),m in (caps|additions).items():
            name,i=chunk(x//16,z//16)
            changed.setdefault(name,{}).setdefault(i,{})[x%16,y,z%16]=m
        added=0
        with ZipFile(out,'x') as dst:
            for name,state in sorted(meta['regions'].items()):
                data=p.read(name);need(sha(data)==state['sha256'],'Parent region digest drift')
                if name in changed:
                    rx,rz=map(int,name.removesuffix('.mca').split('.')[1:])
                    before=all_packets[p][name];after=dict(before);n=0
                    for i,patch in changed[name].items():
                        cx,cz=32*rx+i%32,32*rz+i//32
                        previous=parse_chunk(payload(before[i]),cx,cz,**opts)
                        raw=chunk_nbt(cx,cz,previous|patch,persistent_spruce=True,wetland_plants=True)
                        current=parse_chunk(raw,cx,cz,**opts)
                        need(current==previous|patch,'Native workface differs after encode')
                        n+=len(current)-len(previous);after[i]=encode(raw)
                    data=rebuild_region(data,after);need(records(data)==after,'Anvil address replay differs')
                    state['sha256']=sha(data);state['dry_blocks']+=n;added+=n
                zip_item(dst,name,data)
            need(added==len(additions),'Unexpected baseline occupancy change')
            proof.update({'parent':PARENT,'voxelsAdded':added,'mossCaps':len(caps),'affectedRegions':{n:len(v) for n,v in changed.items()},
                'naturalVoxelCounts':dict(Counter(additions.values()))})
            meta['dry_blocks']+=added
            meta['composition']['windfoldStormfernSurvey']=proof
            zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(dst,'README.txt',b'OFF proposed Stormfern workfaces. No loot, work provider, access gate or gameplay.\n')
    return {**proof,'sha256':sha(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','ecology','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
