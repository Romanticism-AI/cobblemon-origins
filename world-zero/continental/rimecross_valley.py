"""Rimecross Valley: additive glacial basin and pass on the real Articuno approach."""
from argparse import ArgumentParser
from collections import Counter, defaultdict, deque
from gzip import decompress
from math import exp, hypot, sin
import json
from pathlib import Path
from random import Random
import sys
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'platform')]

from coldroot_drift_fan import first_hit
from galespine_lee_spall import records,payload
from frostpine_deadice_fan import write_packets
from rimefold_basin import digest, line, pinned, req, zip_item
from offline_anvil import SECTOR,parse_chunk
from sparse_world import parse_masks

HOST='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
SOURCE='558dcfab6027e298305cd11d326ae09658df7eccd8667d67b961dd20f0c58e35'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.-4.-2.mca'
OLD_ROAD=(-1750,92,-630)
OLD_LIP=(-1750,100,-646)
TOE=(-1750,100,-647)
GULLY=(TOE,(-1750,99,-658),(-1764,96,-671),(-1776,91,-689),
       (-1797,91,-715),(-1812,94,-743),(-1802,101,-776),(-1785,108,-802))
MORAINE=(GULLY[3],(-1758,100,-704),(-1755,111,-722),(-1756,123,-741),
         (-1768,132,-761),(-1781,128,-778),(-1785,116,-792),(-1785,108,-801),GULLY[-1])
# Unequal scarps widening toward the upper glacial cirque, not a rectangular fill.
# The lobe stays west of the older optional Rimefold proposal near the road.
BANDS=((-955,-1884,-1673),(-945,-1906,-1648),(-930,-1922,-1621),(-910,-1927,-1614),
       (-891,-1917,-1628),(-866,-1911,-1609),(-849,-1920,-1624),(-824,-1917,-1629),
       (-807,-1908,-1651),(-793,-1901,-1675),(-778,-1905,-1699),(-752,-1913,-1716),
       (-731,-1907,-1728),(-704,-1897,-1727),(-682,-1888,-1720),(-662,-1879,-1732),
       (-648,-1872,-1736),(-628,-1857,-1744))
BENCHES=((-1830,-732,94,24,19),(-1807,-749,94,22,24),(-1783,-764,96,21,24),
         (-1795,-801,104,23,17),(-1762,-775,100,19,24),(-1775,-806,105,20,19))
GROVES=((-1830,-732,25,10),(-1807,-749,25,11),(-1783,-764,26,12),
        (-1795,-801,25,8),(-1762,-775,26,11),(-1775,-806,26,7))
VIEWS={
    'old-rim-into-valley':(OLD_LIP,(-1779.5,136,-894.5)),
    'low-outwash-upstream':(GULLY[4],(-1807.5,105,-783.5)),
    'east-moraine-overlook':(MORAINE[4],(-1830.5,115,-797.5)),
}
ADJ=((1,0),(-1,0),(0,1),(0,-1))


def bounds():
    return {(x,z) for (z0,l0,r0),(z1,l1,r1) in zip(BANDS,BANDS[1:])
            for z in range(z0,z1+1)
            for x in range(round(l0+(l1-l0)*(z-z0)/(z1-z0)),round(r0+(r1-r0)*(z-z0)/(z1-z0))+1)}


def read(raw,regions=(-4,-2)):
    packets=records(raw);cells={}
    for i,p in packets.items():
        cx,cz=regions[0]*32+i%32,regions[1]*32+i//32
        for (x,y,z),mat in parse_chunk(payload(p),cx,cz,persistent_spruce=True,
                                      extra_dry={'moss_block'}).items():
            cells[16*cx+x,y,16*cz+z]=mat.removeprefix('minecraft:')
    return packets,cells


def top(blocks):
    surface={}
    for x,y,z in blocks:surface[x,z]=max(y,surface.get((x,z),-64))
    return surface


def floors(blocks):
    out=defaultdict(set)
    for x,y,z in blocks:
        if (x,y+1,z) not in blocks and (x,y+2,z) not in blocks and blocks[x,y,z]!='spruce_leaves':
            out[x,z].add(y+1)
    return out


def neighbors(blocks,stand,p):
    x,y,z=p
    for dx,dz in ADJ:
        a,b=x+dx,z+dz
        for h in stand.get((a,b),()):
            if abs(h-y)<=1 and not (h>y and (x,y+2,z) in blocks or h<y and (a,h+2,b) in blocks):
                yield a,h,b


def distances(blocks,stand,start):
    req(start[1] in stand.get(start[::2],()),'Signed standing position is not dry')
    got={start:0};q=deque([start])
    while q:
        p=q.popleft()
        for t in neighbors(blocks,stand,p):
            if t not in got:got[t]=got[p]+1;q.append(t)
    return got


def broken_rock(x,z,scale,seed):
    """Repeatable interpolated weathering, independent of the road's coordinates."""
    a,b=x//scale,z//scale
    sx,sz=(x%scale)/scale,(z%scale)/scale
    sx=sx*sx*(3-2*sx);sz=sz*sz*(3-2*sz)
    def field(xx,zz):
        h=((xx*374761393)^(zz*668265263)^seed)&0xffffffff
        return (((h^(h>>13))*1274126177)&0xffffffff)/2147483648-1
    return sum(field(a+i,b+j)*wx*wz for i,wx in ((0,1-sx),(1,sx)) for j,wz in ((0,1-sz),(1,sz)))


def sector(old,territory):
    original=top(old)
    legs=[line(path) for path in (GULLY,MORAINE)]
    track={(x,z):y for path in legs for x,y,z in path}
    req(all(track[x,z]==y for path in legs for x,y,z in path),'Conflicting shared trail elevations')
    req(not track.keys()&original.keys(),'Candidate tread intersects old material')
    area=bounds()-original.keys()
    req(59000<=len(area)<=79000 and track.keys()<=area,'Valley lost its intended scale or route')
    req(all((x//512,z//512)==(-4,-2) and territory.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16))
            for x,z in area),'Valley leaves reserved Articuno territory')
    terra={}
    for (x,z),y in track.items():
        for dx in range(-11,12):
            for dz in range(-11,12):
                d=hypot(dx,dz);p=(x+dx,z+dz)
                if d<=11 and p in area:terra[p]=min((d,y),terra.get(p,(80,0)))
    rng=Random(993106)
    add={};surface={};types={}
    for x,z in sorted(area):
        axis=-1784-27*sin((z+721)/69)+11*sin((z+670)/31)
        u=x-axis
        # The dry melt chute is cut into a sloping floor. Two eroded side
        # moraines rise unequally; the far wall is a crescent, not one dome.
        channel=13*exp(-(u/15)**2)*exp(-((z+754)/106)**2)
        west=42*exp(-((u+73+9*sin(z*.029))/30)**2)*exp(-((z+817)/102)**2)
        east=47*exp(-((u-88-13*sin(z*.031))/44)**2)*exp(-((z+842)/105)**2)
        head=54*exp(-((z+899-.0019*u*u)/38)**2)*exp(-(u/111)**2)
        knoll=12*exp(-((x+1862)/24)**2-((z+783)/31)**2)
        soft=(3.8*broken_rock(x,z,31,121079)+2.4*broken_rock(x,z,16,89321)
              +.85*broken_rock(x,z,7,23809))
        # This glacial deposit is an asymmetric broad ridge with a bouldery
        # back. It carries the high traverse instead of stretching it onto
        # a knife-thin strip that rises from unrelated lower floor.
        drift_axis=-1758+.25*(z+743)+5*sin((z+740)*.07)
        lateral=31*exp(-((x-drift_axis)/27)**2-((z+755)/48)**2)
        split=6*exp(-((x-drift_axis-13)/8)**2-((z+783)/17)**2)
        natural=92+.044*(-z-646)+west+east+head+knoll+lateral-split-channel+soft
        # Deposition creates low, irregular benches within the gully. The
        # next generation of timber grows here, not across exposed scree.
        bench,low=max((exp(-((x-bx)/sx)**2-((z-bz)/sz)**2),y) for bx,bz,y,sx,sz in BENCHES)
        fill=max(0,bench-.20)*1.15
        if abs(u)<7:fill*=.38
        natural=natural*(1-fill)+(low+.55*soft+.028*(z+752))*fill
        d,route_y=terra.get((x,z),(80,0))
        w=max(0,1-d/11)**1.32
        grade=track.get((x,z),round(natural*(1-w)+route_y*w))-1
        rim=[original[x+a,z+b] for a,b in ADJ if (x+a,z+b) in original]
        if rim and (x,z)!=TOE[::2]:
            # The existing rim may overlook new land but has no additional
            # traversable seam. Its rock is not altered to create a shortcut.
            grade=max(max(rim)+4,grade) if natural>max(rim)+4 else min(min(rim)-4,grade)
        surface[x,z]=grade
        cliff=west+east+head
        fracture=abs(u+46-.38*(z+810)+3*sin((z+800)*.15))
        shadow=1.9*broken_rock(x,z,11,17071)+1.3*broken_rock(x,z,5,16163)
        scree_axis=.44*(z+836)-26+8*broken_rock(x,z,47,298021)
        scree=(abs(u-scree_axis)<14+8*broken_rock(x,z,33,896)
               or 18+5*broken_rock(x,z,31,945)<u-scree_axis<33+9*broken_rock(x,z,47,873))
        high_fan=west+east+head>23 and scree and bench<.42
        if d<1.6:mat='tuff' if sin(z*.21+x*.13)<.67 else 'andesite'
        elif channel>7 and abs(u)<3.5+shadow*.5 and (z<-726 or u<0):mat='packed_ice'
        elif cliff>20 and fracture<2.7+shadow*.4:mat='calcite'
        elif grade>128+3.3*broken_rock(x,z,21,170033) and (-z+u*.23)>774 and not (high_fan and grade<148):mat='snow_block'
        elif high_fan:mat='andesite' if broken_rock(x,z,18,610)>.22 else 'tuff'
        elif bench>.57 and grade<108:mat='clay' if soft+shadow<-.3 else 'moss_block'
        elif cliff>23 and broken_rock(x,z,15,71017)+soft*.14>.06:mat='andesite'
        elif grade<111 and abs(u)>14 and soft+shadow>1.5:mat='moss_block'
        elif channel>5 or cliff<10:mat='tuff'
        else:mat='stone'
        types[x,z]=mat
        depth=16+int(cliff/12)
        for y in range(grade-depth,grade+1):
            if y==grade:m=mat
            elif y>=grade-3 and mat=='snow_block':m='snow_block'
            elif y>=grade-2 and mat in ('packed_ice','moss_block','clay'):m='tuff'
            elif cliff>23 and fracture<6 and y>grade-9:m='calcite' if fracture<2.2 else 'andesite'
            elif y%11<2:m='andesite'
            else:m='stone'
            add[x,y,z]=m

    # The outer wash catches separated glacial rocks. Each crown is anchored
    # to a real bank, deliberately absent from the signed traverses.
    erratics=[]
    for bx,bz,spread in ((-1816,-705,16),(-1785,-735,23),(-1848,-772,24),(-1712,-845,24),(-1796,-875,22)):
        local=[]
        for _ in range(70):
            if len(local)>=8:break
            x,z=bx+rng.randrange(-spread,spread+1),bz+rng.randrange(-spread,spread+1)
            if (x,z) not in surface or terra.get((x,z),(80,0))[0]<4.5 or (x,z) in track:continue
            if any(hypot(x-xx,z-zz)<5 for xx,zz in local):continue
            h=surface[x,z]
            if any((x+a,z+b) not in area or abs(surface[x+a,z+b]-h)>2 for a,b in ADJ):continue
            size=rng.randrange(1,4); local.append((x,z));erratics.append((x,z,size))
            rock='andesite' if len(erratics)%4 else 'calcite'
            for dx,dz,rise in ((0,0,size),(-1,0,size-1),(0,1,size-1)):
                y=surface[x+dx,z+dz]
                for step in range(1,rise+1):add[x+dx,y+step,z+dz]=rock

    # Scattered spruce in bounded lee clusters. Heights taper on the high
    # margins; one dominant branch direction faces away from the northerly.
    trees=[]
    for gx,gz,rad,wanted in GROVES:
        made=0
        for _ in range(wanted*15):
            if made>=wanted:break
            x,z=gx+rng.randrange(-rad,rad+1),gz+rng.randrange(-rad,rad+1)
            if (x,z) not in surface or hypot(x-gx,z-gz)>rad or terra.get((x,z),(80,0))[0]<3.4:continue
            y=surface[x,z]
            if y>106 or types[x,z] not in ('moss_block','clay') or any(hypot(x-a,z-b)<5 for a,b,_ in trees):continue
            if any(hypot(x-a,z-b)<3 for a,b,_ in erratics):continue
            if any((x+aa,z+bb) not in area or abs(surface[x+aa,z+bb]-y)>1
                   for aa,bb in ADJ):continue
            if any((x+aa,z+bb) not in area or abs(surface[x+aa,z+bb]-y)>3
                   for aa,bb in ((-4,0),(4,0),(0,-4),(0,4),(-3,-3),(-3,3),(3,-3),(3,3))):continue
            height=(rng.randrange(7,12) if y<109 else rng.randrange(5,8))
            crown={}
            for h in range(1,height+1):crown[x,y+h,z]='spruce_log'
            for h in range(max(3,height-5),height+2):
                radius=1+max(0,(height-h)//2) if h<=height else 0
                for dx in range(-radius,radius+1):
                    for dz in range(-radius,radius+1):
                        if abs(dx)*1.05+abs(dz)*.89>radius+.25 or (dx==dz==0 and h<=height):continue
                        p=(x+dx,y+h,z+dz+(1 if dx and h<height else 0))
                        if p[::2] in area and terra.get(p[::2],(80,0))[0]>1.4 and p not in add:crown[p]='spruce_leaves'
            add.update(crown);trees.append((x,z,height));made+=1
    req(len(trees)>=33,'Proposed lee timber has no coherent canopy clusters')
    combined=old|add
    os,ns=floors(old),floors(combined)
    routes=[tuple(p) for path in legs for p in path]
    ready=distances(combined,ns,OLD_ROAD)
    req(all(p in ready for p in routes),'A signed valley trail is not reversible from the road')
    dry=sum((x,surface[x,z]+1,z) in ready for x,z in area)
    req(dry>=.80*len(area),'Most of the valley is unreachable')
    crossings=set()
    for x,z in area:
        if not any((x+a,z+b) in original for a,b in ADJ):continue
        for h in ns.get((x,z),()):
            crossings.update((p,(x,h,z)) for p in neighbors(combined,ns,(x,h,z)) if p[::2] in original)
    req({p for p,_ in crossings}=={OLD_LIP},f'Old road crossed elsewhere: {sorted(crossings)[:9]}')
    before=distances(old,os,OLD_ROAD)
    req(all(ready.get(p)==n for p,n in before.items()),'A canonical shortest dry distance changed')
    cameras={}
    for name,(feet,aim) in VIEWS.items():
        req(feet in ready,'Standing-eye camera lost a route')
        x,y,z=feet;eye=(x+.5,y+1.62,z+.5)
        hit=first_hit(combined,eye,aim)
        cameras[name]={'feet':feet,'eyes':eye,'aim':aim,'solidFirstHit':hit,'material':combined.get(hit)}
    req(cameras['old-rim-into-valley']['solidFirstHit'] in add,'Old rim cannot see the new geographic surface')
    return add, dict(newColumns=len(area),newBlocks=len(add),reachableDryGround=dry,
         signedTrails=[len(path)-1 for path in legs],preservedReachableOldStances=len(before),newTrees=len(trees),glacialErratics=len(erratics),
         materials=dict(Counter(types.values())),groundBounds=[min(surface.values()),max(surface.values())],
         oldRimApproachSteps=before[OLD_LIP],outwashFromRoadSteps=ready[GULLY[4]],
         crossings=sorted(crossings),cameras=cameras)


def codec_archive(path,native,chunks,blocks):
    """The stock codec expects a standard, geometry-only count receipt."""
    report={'schema':'origins.world-zero.offline-anvil-receipt.v1',
            'terrain_chunks':chunks,'dry_blocks':blocks,'has_world_metadata':False,
            'regions':{REGION:{'sha256':digest(native),'chunks':chunks,'dry_blocks':blocks}}}
    with ZipFile(path,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'geometry-receipt.json',json.dumps(report,sort_keys=True).encode()+b'\n')
        zip_item(z,'README.txt',b'OFFLINE ARTICUNO VALLEY CODEC FIXTURE. No server, save, or installation.\n')


def build(host,mask,out,codec=None):
    with ZipFile(host) as source:
        pinned(host.read_bytes(),HOST)
        raw=pinned(source.read(REGION),SOURCE)
    ownership=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['articuno']
    packets,old=read(raw,(-4,-2))
    addition,proof=sector(old,ownership)
    native,changed=write_packets(raw,packets,addition)
    new,readback=read(native,(-4,-2))
    affected={(x//16)%32+32*((z//16)%32) for x,_,z in addition}
    req(readback==old|addition and changed==len(affected)
        and native[SECTOR:2*SECTOR]==raw[SECTOR:2*SECTOR]
        and all(new[k]==v for k,v in packets.items() if k not in affected),'Previous native cells or untouched chunks changed')
    proof.update(schema='origins/private-rimecross-valley/1',source=HOST,sourceRegion=SOURCE,candidateRegion=digest(native),
                 changedNativeChunks=changed,unchangedNativeChunks=sum(k not in affected for k in packets),
                 nativeClient=False,serverStarted=False,newSpawns=False,installed=False)
    with ZipFile(out,'x') as z:
        zip_item(z,REGION,native)
        zip_item(z,'Rimecross-Valley-Proof.json',json.dumps(proof,indent=2,sort_keys=True).encode()+b'\n')
    if codec:codec_archive(codec,native,len(new),len(readback))
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('host','mask','out'):p.add_argument(key,type=Path)
    p.add_argument('--codec-zip',type=Path)
    a=p.parse_args()
    print(json.dumps(build(a.host,a.mask,a.out,a.codec_zip),indent=2,sort_keys=True))
