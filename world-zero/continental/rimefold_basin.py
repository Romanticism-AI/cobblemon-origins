"""Optional Rimefold Basin addition for the exact six-region private rehearsal."""
import argparse,json,sys
from collections import Counter
from gzip import decompress
from hashlib import sha256
from math import exp,hypot
from pathlib import Path
from zipfile import ZipFile

from frostpine_deadice_fan import write_packets
from build_exploration_save import zip_item
from galespine_lee_spall import records,payload,walk
from offline_anvil import SECTOR,parse_chunk
from sparse_world import parse_masks

HOST='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
SOURCE='558dcfab6027e298305cd11d326ae09658df7eccd8667d67b961dd20f0c58e35'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
REGION='region/r.-4.-2.mca'
WORLD='ORIGINS-Private-Rehearsal'
WEST=(-1690,95,-634)
EAST=(-1585,83,-622)
BANDS=[(-736,-1662,-1630),(-725,-1688,-1604),(-705,-1712,-1588),(-679,-1715,-1578),
       (-653,-1708,-1584),(-642,-1698,-1586)]
W=(-1690,95,-648)
E=(-1593,90,-649)
WEST_STUB=(WEST, W)
EAST_STUB=(EAST,(-1585,86,-635),(-1586,88,-642),E)
UPPER=(W,(-1701,97,-669),(-1695,103,-690),(-1678,106,-706),(-1652,105,-717),
       (-1628,101,-707),(-1612,96,-685),E)
LOWER=(W,(-1679,92,-659),(-1660,87,-671),(-1640,86,-683),(-1620,87,-680),(-1607,89,-665),E)
# Zigzag placement follows the lee toe: no spruce on the exposed calcite tread or central wash.
GROVE=((-1681,-681,8),(-1676,-688,11),(-1669,-691,10),(-1662,-693,12),
       (-1654,-694,9),(-1647,-702,11),(-1639,-702,9),(-1632,-699,8),
       (-1629,-692,7),(-1626,-687,8),(-1636,-667,6),(-1645,-664,8),
       (-1654,-662,7),(-1670,-650,6),(-1621,-660,6))
BOULDERS=((-1688,-679,4),(-1681,-694,5),(-1672,-700,4),(-1610,-659,3),(-1648,-687,3))
def req(ok,msg):
    if not ok:raise ValueError(msg)
def digest(raw):return sha256(raw).hexdigest()
def pinned(raw,sha):
    req(digest(raw)==sha,'source bytes differ')
    return raw

def read(raw,states=False):
    packets=records(raw); cells={}
    for key,packet in packets.items():
        cx,cz=-128+key%32,-64+key//32
        for (x,y,z),m in parse_chunk(payload(packet),cx,cz,persistent_spruce=states).items():
            cells[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,cells

def line(points):
    route=[]
    for (x,y,z),(a,h,c) in zip(points,points[1:]):
        # Cardinal joins interleaved by normalized traversal progress.
        dx,dz=abs(a-x),abs(c-z)
        n=dx+dz; sx=(a>x)-(a<x); sz=(c>z)-(c<z)
        for i in range(n):
            u=round(i*dx/n)
            route.append((x+sx*u,round(y+(h-y)*i/n),z+sz*(i-u)))
    return route+[points[-1]]

def footprint():
    return {(x,z) for (z0,left0,right0),(z1,left1,right1) in zip(BANDS,BANDS[1:])
            for z in range(z0,z1+1)
            for x in range(round(left0+(left1-left0)*(z-z0)/(z1-z0)),
                           round(right0+(right1-right0)*(z-z0)/(z1-z0))+1)}

def build(host,mask,out):
    pinned(host.read_bytes(),HOST)
    maskcells=parse_masks(json.loads(decompress(pinned(mask.read_bytes(),MASK))))['articuno']
    with ZipFile(host) as z:raw=pinned(z.read(WORLD+'/'+REGION),SOURCE)
    packets,old=read(raw)
    columns={(x,z) for x,y,z in old}
    paths=[line(p) for p in (WEST_STUB,EAST_STUB,UPPER,LOWER)]
    paths[2]=[(x,90 if (x,z)==(-1595,-652) else y,z) for x,y,z in paths[2]]
    req(set(paths[2][7:-7]).isdisjoint(paths[3][7:-7]),'the distinct loops merged prematurely')
    route={(x,z):y for p in paths for x,y,z in p}
    route.pop((WEST[0],WEST[2]));route.pop((EAST[0],EAST[2]))
    core=footprint()
    req(len(core)==10970 and not core&columns,'new core touches previous world')
    # Stub shoulders only where vacant; full authored tread may not touch an old column.
    req(not route.keys()&columns,'signed approach stub intersects existing terrain')
    stubs={(x+i,z+j) for x,z in route if (x,z) not in core
           for i,j in ((0,0),(1,0),(-1,0),(0,1),(0,-1))
           if (x+i,z+j) not in columns}
    area=core|stubs
    req(all(maskcells.get((x//16,z//16),(0,)*16)[z%16]&(1<<(x%16)) for x,z in area),'territorial mask overflow')
    req(not area&columns and len(area)<11500,'unbounded or overlapping expansion')
    blend={}
    for (x,z),y in route.items():
        for a in range(-7,8):
            for c in range(-7,8):
                q=(x+a,z+c);d=hypot(a,c)
                if d<=7 and q in area:blend[q]=min((d,y),blend.get(q,(99,0)))
    blocks={}; tops={}
    upper_cells={(x,z) for x,y,z in paths[2]}
    for x,z in sorted(area):
        # The creek curves along a scoured inner depression; upper rim rises as
        # two staggered shoulders, rather than generating decorative terraces.
        channel=-1677+max(0,(-z-650))*.54
        ravine=exp(-((x-channel)/17)**2-((z+683)/29)**2)
        west_rim=exp(-((x+1690)/21)**2-((z+697)/30)**2)
        headwall=exp(-((x+1647)/28)**2-((z+728)/15)**2)
        raw_y=91+15*west_rim+19*headwall-8*ravine+(x+1650)*-.038
        d,trail=blend.get((x,z),(99,0))
        weight=max(0,1-d/7)
        top=route.get((x,z),round(raw_y*(1-weight)+trail*weight))-1
        tops[x,z]=top
        upper=west_rim>.32 or headwall>.28
        expose=upper and (abs(x+1691+(-z-698)*.25)<6 or abs(z+720)<4)
        face=('polished_tuff' if (x,z) in upper_cells else 'andesite') if (x,z) in route else (
             'calcite' if expose else 'tuff' if ravine>.42 else 'snow_block' if upper else 'andesite')
        for y in range(top-(5 if (x,z) in route else 3),top):
            blocks[x,y,z]='stone' if y<top-2 else 'tuff'
        blocks[x,top,z]=face
    for x,z,h in BOULDERS:
        for dx,dz,dh in [(0,0,h),(1,0,h-1),(0,1,h-1),(-1,0,h-2),(0,-1,h-2),(1,1,1)]:
            a,c=x+dx,z+dz
            req((a,c) in core and blend.get((a,c),(99,0))[0]>2,'boulder overlaps trail clearance')
            top=tops[a,c]
            for y in range(1,dh+1):blocks[a,top+y,c]='calcite' if y==dh and dh>2 else 'tuff'
    for x,z,h in GROVE:
        if (x,z) not in core or blend.get((x,z),(99,0))[0]<3.5:continue
        top=tops[x,z]
        for y in range(1,h+1):blocks[x,top+y,z]='spruce_log'
        for i in range(h//2,h+2):
            radius=2 if i<h else 1
            for a in range(-radius,radius+1):
                for c in range(-radius,radius+1):
                    u,v=x+a,z+c
                    if (u,v) not in core or abs(a)+abs(c)>radius+1 or top+i<=tops[u,v]+2:continue
                    if (u,v) in route and top+i<=route[u,v]+3:continue
                    blocks.setdefault((u,top+i,v),'spruce_leaves')
    combined=old|blocks
    for path in paths:
        for x,y,z in path:
            req((x,y-1,z) in combined and all((x,y+i,z) not in combined for i in (0,1)),
                f'blocked tread at {(x,y,z)}')
        for (x,y,z),(a,h,c) in zip(path,path[1:]):
            req(abs(x-a)+abs(z-c)==1 and abs(y-h)<=1 and
                all((u,min(y,h)+2,v) not in combined for u,v in ((x,z),(a,c))),f'unsafe grade {(x,y,z),(a,h,c)}')
    local=lambda m:{p:b for p,b in m.items() if -1720<=p[0]<=-1568 and -739<=p[2]<=-607}
    oldlocal,newlocal=local(old),local(combined)
    for a,b in [((-1680,91,-626),WEST),((-1604,89,-620),EAST)]:
        req(walk(oldlocal,a,b)==walk(newlocal,a,b),'signed old attachment walk changed')
    for p in paths[2:]:
        req(p[0]==W and p[-1]==E,'branch does not link both junctions')
    encoded,touched=write_packets(raw,packets,blocks)
    newpackets,readback=read(encoded,True)
    req(readback==combined and raw[SECTOR:2*SECTOR]==encoded[SECTOR:2*SECTOR],'Anvil differential failed')
    unchanged=sum(newpackets[k]==p for k,p in packets.items())
    req(len(newpackets)-unchanged==touched,'untouched packet changed')
    report={'schema':'origins/private-rimefold-basin/1','source':HOST,'mask':MASK,'oldRegion':SOURCE,
            'newRegion':digest(encoded),'region':REGION,'newColumns':len(area),'addedBlocks':len(blocks),
            'oldBlocksReplaced':0,'unchangedPackets':unchanged,'touchedPackets':touched,
            'contacts':[WEST,EAST],'junctions':[W,E],'paths':paths,
            'materials':dict(Counter(blocks.values())),'runtimeChanged':False,'serverStarted':False}
    out.mkdir()
    with ZipFile(out/'Rimefold-Basin-Private.zip','x') as z:
        zip_item(z,REGION,encoded);zip_item(z,'Rimefold-Basin-Proof.json',(json.dumps(report,indent=2)+'\n').encode())
    with ZipFile(out/'Rimefold-Basin-Anvil-Audit-Input.zip','x') as z:
        receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(newpackets),
                 'dry_blocks':len(readback),'regions':{REGION:{'chunks':len(newpackets),'dry_blocks':len(readback),'sha256':digest(encoded)}}}
        zip_item(z,REGION,encoded);zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode())
        zip_item(z,'README.txt',b'Private Rimefold terrain only. Not a save or server installation.\n')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('host','mask','output'):p.add_argument(k,type=Path)
    a=p.parse_args()
    print(json.dumps({k:v for k,v in build(a.host,a.mask,a.output).items() if k!='paths'},indent=2))
