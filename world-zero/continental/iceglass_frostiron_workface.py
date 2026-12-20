"""Add a dry, inert Frostiron geological trial on the connected Iceglass west bank."""
from argparse import ArgumentParser
from collections import Counter
from gzip import decompress
from math import floor,sin
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'qa').is_dir():sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'platform')]
from iceglass_moraine_sill import REG,ROWS as FIRST_ROWS,chunk_key,digest,h,local,need,records,top,write_region,zip_item
from iceglass_west_fan import dimensions as west_chunks
from sparse_world import parse_masks

PARENT='5ee09b910ce76bd92a55dae98b03233ba44449297b399028980d82c8f8f611c6'
PARENT_REGION='8bf35a28b4229292ed97c78cd63369461afa424581a9ff2d4c586891dc27a06e'
MASK='6b1c4fc1ea08f957619ded766040073577c012febd0fca04af5c1bf21ea71658'
HOST=(-1694,86,-1967)
WORK_XZ=(-1693,-1967)
LOOK_XZ=(-1683,-1964)
# Irregular head, raked eastern face and longer lee toe. X is the west
# limit of the additive bed; h is the local rib above the excavated bench.
BANDS=((-1988,-1683,0),(-1984,-1692,1),(-1979,-1702,4),(-1974,-1709,6),
       (-1968,-1715,7),(-1963,-1709,7),(-1958,-1711,5),(-1954,-1701,4),
       (-1950,-1693,2),(-1946,-1685,1),(-1944,-1677,0))
XRANGE=(-1721,-1662)
ZRANGE=(-1992,-1940)
D4=((-1,0),(1,0),(0,-1),(0,1))


def dims():
    return {(x//16,z//16) for x in range(*XRANGE) for z in range(*ZRANGE)}


def in_reserve(mask,x,z):
    return bool(mask.get((x//16,z//16),(0,)*16)[z%16] & (1<<(x%16)))


def author(prior,mask):
    existing=top(prior)
    solids={};floors={};materials=Counter()
    for (za,xa,ha),(zb,xb,hb) in zip(BANDS,BANDS[1:]):
        for z in range(za,zb):
            border=min(x for x,t in existing if t==z and -1690<x<-1660)
            old_y=existing[border,z]
            f=(z-za)/(zb-za)
            west=round(xa+f*(xb-xa)+1.5*sin((z+1967)/3))
            rib=round(ha+f*(hb-ha))
            scarp=-1694+round((z+1967)*.15+1.1*sin((z+1967)/4.6))
            for x in range(west,border):
                need((x,z) not in existing,'Frostiron bank overlaps an old occupied column')
                need(in_reserve(mask,x,z),'authoring escapes pinned Articuno reserve')
                offset=border-x
                terrace=old_y-min(2,offset//12)
                # Gentle apron on the east; short fault-facing rise on the
                # west with a fractured second rib, not a single straight wall.
                if x<=scarp:
                    drop=min(4,max(0,scarp-x-4)//3)
                    height=terrace+max(0,rib-drop+(1 if (x-z)%11==1 and rib>=3 else 0))
                else:
                    wash=-1685+round((z+1964)*.20+1.6*sin(z/4))
                    notch=1 if abs(x-wash)<=1 and offset>=5 and -1980<=z<-1949 else 0
                    height=terrace-notch
                floors[x,z]=height
                shade=(x*13+z*7+(x*z)%11)%17
                on_face=x<=scarp+1 and rib>=3
                if on_face and shade<8:mat='tuff'
                elif abs(x+1689+(z+1967)//7)<=2 and 4<=shade<=13:mat='calcite'
                elif on_face and shade>13:mat='cobbled_deepslate'
                elif shade in (10,11,12):mat='tuff'
                else:mat='andesite'
                materials[mat]+=1
                depth=14 if offset<=5 else 15+min(7,max(0,rib))
                for y in range(height-depth+1,height+1):
                    if y==height:m=mat
                    elif y>=height-2:m='tuff'
                    else:m='andesite'
                    fracture=86+(z+1967)//5
                    if on_face and 0<=scarp-x<=1 and -1972<=z<=-1960 and abs(y-fracture)<=1:
                        # Three pinching oxide pockets interrupt the stony
                        # fracture, rather than painting a continuous band.
                        pocket=(y==fracture and z in (-1971,-1970,-1967,-1966,-1963,-1962))
                        lower=(y==fracture-1 and z in (-1970,-1967,-1962) and x==scarp)
                        if pocket or lower:m='terracotta'
                        elif (z+2*y+3*x)%7 in (0,1,3):m='granite'
                        elif (x+y+z)%5==0:m='cobbled_deepslate'
                    elif on_face and y>=height-5 and (y+z//4)%6==0:
                        m='cobbled_deepslate'
                    solids[x,y,z]=m
    need(len(floors)>650 and len(floors)<1900,'unexpected reserve bank scale')
    need(solids.get(HOST)=='terracotta','exact iron-stained inspection host disappeared')
    need(all((x,floors[x,z]+dy,z) not in solids for x,z in (WORK_XZ,LOOK_XZ) for dy in (1,2)),'work/approach headroom differs')
    return solids,floors,materials


def first_hit(geometry,feet,target):
    origin=(feet[0]+.5,feet[1]+1.62,feet[2]+.5)
    end=tuple(v+.5 for v in target)
    d=tuple(a-b for a,b in zip(end,origin));cell=[floor(v) for v in origin];steps=[1 if v>0 else -1 for v in d]
    times=[((c+(s>0))-o)/v if v else float('inf') for c,s,o,v in zip(cell,steps,origin,d)]
    delta=[abs(1/u) if u else float('inf') for u in d]
    for _ in range(128):
        p=tuple(cell)
        if p in geometry:return p
        a=min(range(3),key=times.__getitem__)
        if times[a]>1:return None
        cell[a]+=steps[a];times[a]+=delta[a]
    return None


def build(parent,mask_path,out):
    need(digest(parent)==PARENT and digest(mask_path)==MASK,'exact two-sill and continental-mask input required')
    mask=parse_masks(json.loads(decompress(mask_path.read_bytes())))['articuno']
    with ZipFile(parent) as a:
        raw=a.read(REG);need(h(raw)==PARENT_REGION,'wrong native workface parent')
        before=records(raw);old=local(before,dims())
        added,heights,mats=author(old,mask)
        revised=write_region(raw,added);after=records(revised)
        points=local(after,dims())
        need(points==old|added,'native readback differs')
        touched={chunk_key(x//16,z//16) for x,z in heights}
        need(all(after.get(k)==v for k,v in before.items() if k not in touched),'untouched packet changed')
        first_scope={(x//16,z//16) for x,lo,_,hi,_,_ in FIRST_ROWS for z in range(lo,hi+1)}
        tie_scope={chunk_key(cx,cz) for cx,cz in first_scope|west_chunks()}
        need(not touched&tie_scope and all(before[k]==after[k] for k in tie_scope),'candidate edits existing sill packet')
        feet=lambda p:(p[0],heights[p]+1,p[1])
        work=feet(WORK_XZ);look=feet(LOOK_XZ)
        need(first_hit(points,work,HOST)==HOST and first_hit(points,look,HOST)==HOST,'host not first-hit from both advance and work stances')
        opposite=tuple(2*f-h for f,h in zip(work,HOST))
        need(first_hit(points,work,opposite)!=HOST,'opposite aim still registered')
        receipt=json.loads(a.read('geometry-receipt.json'));regions=receipt['regions']
        need(len(regions)==55 and set(a.namelist())==set(regions)|{'README.txt','geometry-receipt.json'},'unexpected two-sill source members')
        receipt['terrain_chunks']+=len(after)-len(before);receipt['dry_blocks']+=len(added)
        regions[REG]={'chunks':len(after),'dry_blocks':regions[REG]['dry_blocks']+len(added),'sha256':h(revised)}
        receipt['composition']={'parentTwoSills':PARENT,'changedRegion':REG,'oldOccupiedColumnsChanged':0,
                                'physicsOrPayActivated':False,'visualApproval':False,'runtimeVerified':False}
        with ZipFile(out,'x') as z:
            for n in sorted(regions):
                block=revised if n==REG else a.read(n)
                need(h(block)==regions[n]['sha256'],'unexpected input region '+n)
                zip_item(z,n,block)
            zip_item(z,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode())
            zip_item(z,'README.txt',b'Private Frostiron rock face, inert terracotta geology. No extraction or installation.')
    return {'parentTwoSills':PARENT,'archive':digest(out),'changedRegion':REG,'oldRegion':h(raw),'newRegion':h(revised),
            'unchangedRegions':54,'untouchedSignedTiePackets':len(tie_scope),'touchedChunks':len(touched),
            'newColumns':len(heights),'newVoxels':len(added),'priorOccupiedColumnsChanged':0,'nativeChunks':receipt['terrain_chunks'],
            'dryBlocks':receipt['dry_blocks'],'rockCapMaterials':dict(mats),'lookFeet':look,'workFeet':work,
            'visibleInertFace':HOST,'faceBlock':'minecraft:terracotta','firstHitBothEyes':True,'oppositeAimRejected':True,
            'economyReference':{'profession':'Miner','accessTool':'Moraine Pick (Tier II)','prospectMaterial':'Frostiron Ore',
                                'refinedMaterial':'Frostiron Ingot','existingSink':'Frostiron Brace'},
            'nodesInstalled':False,'runtimeActivated':False,'visualApproval':False,'runtimeVerified':False}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('parent','mask-path','out'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
