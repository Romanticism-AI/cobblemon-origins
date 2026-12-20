"""Whiteout's leeward glacial slot, additive native geometry only."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import json, math

from articuno_moraine_ecology import REGION,X0,Z0,OPTS,digest,need,decode,coords,noise,OLD
from galespine_lee_spall import records,payload
from offline_anvil import chunk_nbt,parse_chunk
from zapdos_ecological_surface import rebuild_region,encode,zip_item
from rimeglass_kettle import SOLIDS
SOLIDS=SOLIDS|{"minecraft:snow_block"}

PARENT='818b5666fc55277ea1354937716686c1fa0e6086285e9e00c9f4d15a78383f1f'
# Absolute Z / central estimated X / scallop scour depth / ice cover bias.
# At jogs, read actual east and west native banks; never predict their heights.
BANDS=((-2385,-1361,4,0),(-2376,-1358,5,0),(-2368,-1367,8,1),
       (-2356,-1388,11,1),(-2344,-1401,9,1),(-2331,-1419,6,0),
       (-2317,-1424,5,0),(-2303,-1430,7,0),(-2289,-1437,12,1),
       (-2275,-1446,9,1),(-2258,-1456,6,0),(-2244,-1464,8,1),
       (-2233,-1477,6,0),(-2220,-1478,3,0))
BOX=(-1520,-2392,-1301,-2210)
FORMS={'andesite','stone','tuff','calcite','snow_block','packed_ice','blue_ice'}
DRY={'minecraft:'+m for m in FORMS}

def intervals(z):
    for p,q in zip(BANDS,BANDS[1:]):
        if p[0]<=z<=q[0]:
            u=(z-p[0])/(q[0]-p[0]);return tuple(p[i]*(1-u)+q[i]*u for i in (1,2,3))
    raise ValueError('Unsurveyed escarpment cross section')

def site(z,old,new):
    mid,depth,frozen=intervals(z)
    # Select measured outward bank pairs near the authored cross section.
    nearby=range(math.floor(mid)-31,math.ceil(mid)+33)
    pairs=[]
    for x in nearby:
        if (x,z) not in old:continue
        for A in range(x+5,x+45):
            if (A,z) in old:break
            if (A,z) in new:
                pairs.append((abs((x+A)/2-mid),x,A))
                break
    if not pairs:return None
    _,x,X=min(pairs)
    return x,X,old[x,z],new[X,z],depth,frozen

def plan(old,new,occupied):
    planned={};solids={};sections=[];heights={}
    for z in range(BANDS[0][0],BANDS[-1][0]+1):
        row=site(z,old,new)
        if row is None:continue
        west,east,yw,ye,depth,frozen=row
        W=east-west
        # Only the two termini taper obliquely, so the repaired shoulder
        # dissolves into the pending neighboring region rather than stopping
        # at a straight transverse wall.
        reveal=max(0.,min(1.,(z-BANDS[0][0])/12.,(BANDS[-1][0]-z)/12.))
        # In the center, a below-lip grit ramp curves into the lee ice bench.
        # Old edge receives a stepped drop rather than a new raised road.
        for x in range(west+1,east):
            if (x,z) in occupied:continue
            t=(x-west)/W
            if reveal<.85 and t < (1-reveal)*(.80+noise(x,z,9)*.13):continue
            s=t*t*(3-2*t)
            ledge=1.8*math.sin(math.pi*t)**2
            trough=(depth+ledge)*math.sin(math.pi*t)**1.2
            base=(yw-4)*(1-s)+ye*s-trough
            joint_noise=(noise(x,z,6)-.5)*(.45+1.15*math.sin(math.pi*t))
            Y=round(base+joint_noise)
            close=[old[x+u,z+v] for u,v in ((-1,0),(1,0),(0,-1),(0,1)) if (x+u,z+v) in old]
            if close:Y=min(Y,min(close)-4)
            saddle=abs(t-.57)
            pattern=noise(x,z,5)*.51+noise(x,z,13)*.49
            if frozen>.50 and .08<saddle<.29 and .38<pattern<.54:
                top='blue_ice' if pattern>.49 else 'packed_ice'
            elif frozen>.35 and saddle<.21 and pattern>.48:top='packed_ice'
            elif t>.69 and pattern>.51:top='snow_block'
            elif pattern>.54 and abs(.31-t)<.23:top='calcite'
            elif pattern<.43:top='tuff'
            else:top='andesite'
            # From the neighbors' deep bed up through the 16-block native
            # substrate layer. Thick construction closes the actual void;
            # no overhang, curtain or planted geometry hides it.
            bottom=min(yw,ye,Y)-16
            for y in range(bottom,Y+1):
                m=(top if y==Y else 'tuff' if y>=Y-5 and .22<t<.45 and pattern<.52
                   else 'calcite' if y>=Y-7 and .53<t<.68 and pattern>.57 else 'andesite')
                planned[x,y,z]='minecraft:'+m
            solids[x,z]=(bottom,Y);heights[x,z]=top
        if row and any((x,z) in solids for x in range(west+1,east)):
            sections.append((z,west,east,yw,ye,sum((x,z) in solids for x in range(west+1,east))))
    need(len(sections)>=130 and len(solids)>2000,'Scar lacks coherent authored coverage')
    need(any(v=='blue_ice' for v in heights.values()),'Scour strata failed')
    return planned,solids,sections,dict(Counter(heights.values()))

def native_tables(packets,historic):
    old={};new={};occupied=set()
    x0,z0,x1,z1=BOX
    for z in range(z0//16,z1//16+1):
        for x in range(x0//16,x1//16+1):
            i=x%32+(z%32)*32
            if i not in packets:continue
            output=old if i in historic else new
            for (xx,y,zz),m in decode(i,packets[i]).items():
                p=x*16+xx,z*16+zz
                occupied.add(p)
                if m in SOLIDS:output[p]=max(y,output.get(p,-1024))
    return old,new,occupied

def write(original,parent,out):
    need((digest(original.read_bytes()),digest(parent.read_bytes()))==(OLD,PARENT),'Wrong exact escarpment ancestry')
    with ZipFile(original) as o,ZipFile(parent) as a,ZipFile(out,'x') as dst:
        receipt=json.loads(a.read('geometry-receipt.json'))
        raw=a.read(REGION);before=records(raw);historic=records(o.read(REGION))
        need(all(before.get(k)==v for k,v in historic.items()),'Protected old input changed')
        old,new,occupied=native_tables(before,historic)
        addition,columns,sections,capcounts=plan(old,new,occupied)
        grouped={}
        for (x,y,z),m in addition.items():
            i=x//16%32+32*(z//16%32);grouped.setdefault(i,{})[x%16,y,z%16]=m
        outp=dict(before)
        settings={k:v for k,v in OPTS.items() if k!='extra_dry'}
        for i,cells in sorted(grouped.items()):
            prior=decode(i,before[i]) if i in before else {}
            cx,cz=coords(i)
            occupied_prior={(u,v) for u,_,v in prior}
            need(not any((x,z) in occupied_prior for x,_,z in cells),'Changes an occupied native column')
            written=chunk_nbt(cx,cz,prior|cells,**settings)
            need(parse_chunk(written,cx,cz,**OPTS)==prior|cells,'Changed source native occupancy')
            outp[i]=encode(written)
        native=rebuild_region(raw,outp)
        need(records(native)==outp and all(v==outp[i] for i,v in before.items() if i not in grouped),'Unmodified packet bytes changed')
        delta=len(outp)-len(before)
        regions=receipt['regions'];regions[REGION]['sha256']=digest(native)
        regions[REGION]['chunks']+=delta;regions[REGION]['dry_blocks']+=len(addition)
        receipt['terrain_chunks']+=delta;receipt['dry_blocks']+=len(addition)
        proof={'parent':PARENT,'region':REGION,'newNativeColumns':len(columns),'exactNativeAdditions':len(addition),
            'alteredOccupiedColumns':0,'retouchedHistoricPacketCount':len(historic.keys()&grouped.keys()),
            'changedPackets':len(grouped),'newPackets':delta,'capTypes':capcounts,'crossSections':sections,
            'oldCoreTrailAltered':False,'newLiquid':False,'nativeClient':False,'visualApproval':False,'runtimeEnabled':False}
        receipt['composition']['whiteoutLeeEscarpment']=proof
        for name,row in sorted(regions.items()):
            v=native if name==REGION else a.read(name)
            need(digest(v)==row['sha256'],'Nonlocal region checksum failed')
            zip_item(dst,name,v)
        zip_item(dst,'geometry-receipt.json',json.dumps(receipt,sort_keys=True).encode()+b'\n')
        zip_item(dst,'README.txt',b'Whiteout Lee Escarpment additive dry geometry review only. No world, no installation.\n')
    return {**proof,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('original','parent','out'):p.add_argument(key,type=Path)
    print(json.dumps(write(**vars(p.parse_args())),indent=2))
