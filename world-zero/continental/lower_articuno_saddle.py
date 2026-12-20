"""Broad, irregular Articuno approach terrain candidate, not a production map."""
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from gzip import decompress
from hashlib import sha256
from math import exp,floor,hypot,sin,cos
from statistics import median
from random import Random
from pathlib import Path
from zipfile import ZipFile
import json,sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform'),str(ROOT/'qa')]
from galespine_lee_spall import records,payload
from frostpine_deadice_fan import write_packets
from offline_anvil import parse_chunk
from build_exploration_save import zip_item
from realm_footprint import owners,bounded_read

BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
REGION='region/r.-2.-1.mca'
REGION_SHA='e4497c27c71574206676e0c2df93fcea48895ef152190c18c0c55b1ec9505ac0'
GUIDE='c547c93314e19f303de97bc6c73e2fa3c0fd2469f48b8d06fe88d3210095d15b'
# Hand-placed broad contour across the lower pass, not rectangular map boundaries.
BANDS=((-511,-902,-682),(-499,-940,-611),(-479,-949,-594),(-450,-937,-573),
       (-426,-890,-559),(-401,-842,-550),(-379,-802,-544),(-362,-712,-531),(-350,-631,-529))
ADJ=((1,0),(-1,0),(0,1),(0,-1))
def digest(b):return sha256(b).hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def flat(raw):
    p=records(raw);blocks={}
    for i,blob in p.items():
        cx,cz=-64+i%32,-32+i//32
        for (x,y,z),m in parse_chunk(payload(blob),cx,cz,persistent_spruce=True,extra_dry={'moss_block'}).items():
            blocks[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return p,blocks

def area():
    return {(x,z) for (a,l,r),(b,u,v) in zip(BANDS,BANDS[1:]) for z in range(a,b+1)
            for x in range(round(l+(u-l)*(z-a)/(b-a)),round(r+(v-r)*(z-a)/(b-a))+1)}

def interpolate(guide,x,z):
    # Bilinear interpolation around cell centers avoids a 16-block staircase.
    fx=(x-7.5)/16;fz=(z-7.5)/16;a=floor(fx);b=floor(fz);dx=fx-a;dz=fz-b
    weighted=[((a,b),(1-dx)*(1-dz)),((a+1,b),dx*(1-dz)),
              ((a,b+1),(1-dx)*dz),((a+1,b+1),dx*dz)]
    valid=[(guide[k],w) for k,w in weighted if k in guide and w>0]
    if not valid:raise ValueError('missing exact relief context')
    return sum(y*w for y,w in valid)/sum(w for _,w in valid)

def reach(blocks,start,window=None):
    floors=defaultdict(set)
    for (x,y,z),m in blocks.items():
        if m in ('spruce_leaves','spruce_log') or (window and not window[0]<=x<=window[1]):continue
        if all((x,y+h,z) not in blocks for h in (1,2,3)):floors[x,z].add(y+1)
    if start[1] not in floors.get(start[::2],()):return {}
    q=deque([start]);out={start:0}
    while q:
        x,y,z=p=q.popleft()
        for dx,dz in ADJ:
            a,c=x+dx,z+dz
            for h in floors.get((a,c),()):
                r=a,h,c
                if r in out or abs(h-y)>1 or (h>y and (x,y+3,z) in blocks) or (h<y and (a,h+3,c) in blocks):continue
                out[r]=out[p]+1;q.append(r)
    return out

def build(terrain,mask,guide_file,out):
    need(digest(terrain.read_bytes())==BASE,'unreviewed native baseline')
    mask_data,_=owners(bounded_read(mask))
    guide_raw=guide_file.read_bytes();need(digest(guide_raw)==GUIDE,'exact coarse relief guide required')
    guide_doc=json.loads(decompress(guide_raw))
    guide={(x,z):y for x,z,y,*_ in guide_doc['fields']['articuno']}
    with ZipFile(terrain) as z:raw=z.read(REGION)
    need(digest(raw)==REGION_SHA,'wrong lower approach region')
    packets,old=flat(raw)
    tops={}
    for (x,y,z),m in old.items():
        if y>tops.get((x,z),(-99,''))[0]:tops[x,z]=(y,m)
    def owned(x,z):
        return bool(mask_data.get((x//16,z//16),{}).get('articuno',(0,)*16)[z%16]&(1<<(x%16)))
    selected={p for p in area() if p not in tops and owned(*p)}
    need(len(selected)>24000,'broad area must stay irregular and substantial')
    # Existing native road topography, not arbitrary points, anchors the seam.
    nearest={};q=deque()
    for p in sorted(selected):
        x,z=p
        contacts=[tops[(x+dx,z+dz)][0] for dx,dz in ADJ if (x+dx,z+dz) in tops]
        if contacts:
            local=[tops[(x+a,z+b)][0] for a in range(-3,4) for b in range(-3,4) if (x+a,z+b) in tops]
            nearest[p]=(0,round(median(local or contacts)));q.append(p)
    need(q,'no existing native seam')
    while q:
        x,z=p=q.popleft();d,y=nearest[p]
        if d>=25:continue
        for dx,dz in ADJ:
            b=x+dx,z+dz
            if b in selected and b not in nearest:nearest[b]=(d+1,y);q.append(b)
    heights={};ecology={}
    for x,z in selected:
        scaffold=interpolate(guide,x,z)
        # Hand-authored glacial basin: asymmetrical north moraine, a little
        # sheltered eastern shoulder, and gradual oblique melt-scoured wash.
        ridge=16*exp(-((x+826)/93)**2-((z+502)/22)**2)
        shoulder=10*exp(-((x+620)/48)**2-((z+431)/36)**2)
        channel=-467+(x+850)*.32+7*sin((x+790)/48)
        cut=7*exp(-((z-channel)/14)**2)
        erosion=1.8*sin((x+z*1.7)/19)+1.1*cos((z-x*.7)/13)
        proposed=scaffold+ridge+shoulder-cut+erosion
        d,y=nearest.get((x,z),(100,0))
        w=max(0,1-d/22)
        h=round(proposed*(1-w)+y*w)
        heights[x,z]=h;ecology[x,z]=(ridge,shoulder,cut)
    # Round the Voronoi seams between disparate old road/cut heights.
    # Old blocks are untouched. Boundary samples are local terrain medians,
    # not individual poles or roof tips, and smoothing preserves broad relief.
    for _ in range(9):
        smooth={}
        for x,z in selected:
            p=x,z;d,y=nearest.get(p,(100,0))
            neighbors=[heights[x+a,z+b] for a,b in ADJ if (x+a,z+b) in heights]
            if not neighbors:smooth[p]=heights[p];continue
            avg=sum(neighbors)/len(neighbors)
            current=heights[p]
            if d<2:
                target=.4*y+.6*avg
            else:
                target=.75*avg+.25*current
            smooth[p]=target
        heights=smooth
    heights={p:round(y) for p,y in heights.items()}
    new={}
    for x,z in selected:
        h=heights[x,z]
        nearby=[abs(h-heights[x+dx,z+dz]) for dx,dz in ADJ if (x+dx,z+dz) in heights]
        slope=max(nearby,default=0);ridge,shoulder,cut=ecology[x,z]
        # Broad connected materials tied to altitude, drainage and exposed rock.
        drift=h+3*sin((x-z)/36)+2*cos(z/23)
        rockband=sin((x+z*.64)/29)+.35*cos((x-z)/13)
        mossbelt=sin((x-z*.35)/32)+.4*cos(z/18)
        material='snow_block' if drift>112 and slope<3 else ('calcite' if slope>=2 and rockband>.5 else 'andesite')
        if cut>3 and slope<2:material='tuff'
        elif h<108 and slope<=1 and cut<5 and (mossbelt>.2 or rockband<-.45):material='moss_block'
        for level in range(h-12,h):
            new[x,level,z]='stone' if level<h-2 else ('tuff' if material=='moss_block' else 'andesite')
        new[x,h,z]=material
    # Rooted small grove patches only on sufficiently broad low benches;
    # never on old support or exposed upper rock.
    trees=[]
    # Build woods from explicit stable low-soil clusters, not isolated trees
    # placed on steep faces. Center candidates are broad shallow benches.
    eligible=[]
    for (x,z),h in sorted(heights.items()):
        if h>108 or new.get((x,h,z))!='moss_block' or nearest.get((x,z),(100,0))[0]<4:
            continue
        bench=[heights.get((x+a,z+b)) for a in range(-3,4) for b in range(-3,4)]
        if any(v is None or abs(v-h)>2 for v in bench):continue
        eligible.append((x,z))
    rng=Random(218044)
    forest_seeds=[(-901,-486),(-860,-449),(-805,-474),(-752,-427),(-692,-481),(-629,-429),(-596,-390)]
    for sx,sz in forest_seeds:
        candidates=[p for p in eligible if (p[0]-sx)**2+(p[1]-sz)**2<38**2]
        if not candidates:continue
        candidates.sort(key=lambda p:((p[0]-sx)**2+(p[1]-sz)**2,p))
        center=candidates[0];rng.shuffle(candidates)
        accepted=0
        for x,z in candidates:
            if (x-center[0])**2+(z-center[1])**2>30**2:continue
            if any((x-a)**2+(z-b)**2<7**2 for a,_,b in trees):continue
            h=heights[x,z];tree=rng.randint(7,11)
            for y in range(1,tree+1):new[x,h+y,z]='spruce_log'
            for i in range(tree//3,tree+2):
                radius=3 if i<tree//2 else 2 if i<tree-2 else 1
                if i in (tree//2+1,tree-3):radius=max(1,radius-1)
                for a in range(-radius,radius+1):
                    for b in range(-radius,radius+1):
                        u,v=x+a,z+b
                        if abs(a)+abs(b)<=radius+1 and (u,v) in heights and h+i>heights[u,v]+2:
                            new.setdefault((u,h+i,v),'spruce_leaves')
            trees.append([x,h+1,z]);accepted+=1
            if accepted>=9:break
    need(not old.keys()&new.keys(),'old voxel replaced')
    combined=old|new
    # Representative pre-existing traversable endpoints on the same approach.
    old_feet=sorted((x,y+1,z) for (x,z),(y,m) in tops.items()
                    if -927<x<-528 and z<-349 and m not in ('spruce_leaves','spruce_log'))
    need(old_feet,'no exact old approach supports')
    a=min(old_feet,key=lambda p:p[0]);old_reach=reach(old,a)
    if len(old_reach)<200:
        a=max(old_feet,key=lambda p:sum((p[0]+dx,p[1],p[2]+dz) in old_feet for dx,dz in ADJ))
        old_reach=reach(old,a)
    need(len(old_reach)>100,'existing corridor proof missing')
    b=max(old_reach,key=lambda p:old_reach[p])
    new_reach=reach(combined,a)
    need(b in new_reach and set(old_reach)<=new_reach.keys(),'old corridor became inaccessible')
    reachable={(x,z) for x,y,z in new_reach if (x,z) in selected}
    need(len(reachable)>len(selected)*.55,'new field mostly not walkable')
    encoded,touched=write_packets(raw,packets,new)
    after,readback=flat(encoded)
    need(readback==combined and all(after[i]==v for i,v in packets.items() if i not in {((x//16)%32)+32*((z//16)%32) for x,z in selected}),'native write altered protected voxel or packet')
    out.mkdir(parents=True,exist_ok=False)
    report={'schema':'origins/low-articuno-saddle-offline/1','source':BASE,'oldRegion':REGION_SHA,'region':REGION,'candidateRegion':digest(encoded),
            'newColumns':len(selected),'walkableNewColumns':len(reachable),'newVoxels':len(new),'oldVoxelsChanged':0,'oldRouteStart':a,'oldRouteEnd':b,
            'oldRouteEdges':old_reach[b],'newRouteEdges':new_reach[b],'oldReachableStances':len(old_reach),'newRetainedOldStances':len(set(old_reach)&new_reach.keys()),
            'rootedSpruce':len(trees),'touchedPackets':touched,'geometryOnly':True,'nativeClientVerified':False,'mounted':False,'waterActivated':False}
    with ZipFile(out/'Lower-Articuno-Saddle.zip','x') as z:
        zip_item(z,REGION,encoded);zip_item(z,'proof.json',json.dumps(report,indent=2).encode())
    receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(after),'dry_blocks':len(readback),'regions':{REGION:{'chunks':len(after),'dry_blocks':len(readback),'sha256':digest(encoded)}}}
    with ZipFile(out/'Lower-Articuno-Saddle-DO-NOT-INSTALL.zip','x') as z:
        zip_item(z,REGION,encoded);zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode());zip_item(z,'README.txt',b'Offline codec input only.')
    return report

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('terrain','mask','guide-file','out'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
