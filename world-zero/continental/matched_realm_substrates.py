"""Matched dry relief substrates for upper Articuno and Moltres; no playable route integration."""
from argparse import ArgumentParser
from collections import Counter
from math import ceil, hypot, sin
from pathlib import Path
from statistics import median
from tempfile import SpooledTemporaryFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import gzip
import json
import shutil
import zlib

import east_thunderhead_substrate as common
from continental import SCALE, line_dist

SCAFFOLD_SHA='c547c93314e19f303de97bc6c73e2fa3c0fd2469f48b8d06fe88d3210095d15b'
CASES={
 'articuno':{
   'label':'Upper Moraine and Whiteout watershed',
   'columns':875941,
   'poly':((-1600,-2480),(-1230,-2650),(-790,-2560),(-540,-2240),(-650,-1820),
           (-920,-1550),(-1310,-1570),(-1650,-1870),(-1740,-2210)),
   'regions':((-4,-5),(-4,-4),(-3,-6),(-3,-5),(-3,-4),(-2,-6),(-2,-5),(-2,-4)),
   'sample':(-3,-4),
 },
 'moltres':{
   'label':'Rhyolite Rim terraces west of Ashen Crown',
   'columns':855477,
   'poly':((-1130,1950),(-910,1660),(-605,1520),(-225,1590),(120,1850),
           (290,2130),(180,2440),(-185,2460),(-615,2310),(-980,2220)),
   'regions':((-3,3),(-3,4),(-2,2),(-2,3),(-2,4),(-1,3),(-1,4),(0,3),(0,4)),
   'sample':(-1,4),
 },
}
DATE=(2026,1,1,0,0,0)
def zip_info(name):
    out=ZipInfo(name,DATE);out.compress_type=ZIP_DEFLATED;out.external_attr=0o100644<<16
    return out

def outline(poly):
    pairs=tuple(zip(poly,poly[1:]+poly[:1]))
    rows={}
    for z in range(min(z for _,z in poly),max(z for _,z in poly)):
        p=z+.5
        cross=sorted(x+(u-x)*(p-y)/(v-y) for (x,y),(u,v) in pairs if min(y,v)<=p<max(y,v))
        rows[z]=tuple((ceil(a-.5),ceil(b-.5)) for a,b in zip(cross[::2],cross[1::2]))
    return rows

def guides(scaffold,realms):
    if common.digest(scaffold)!=SCAFFOLD_SHA:raise ValueError('not the exact relief scaffold')
    with gzip.open(scaffold,'rb') as f:raw=f.read(16*1024*1024+1)
    if len(raw)>16*1024*1024:raise ValueError('oversized relief scaffold')
    q=json.loads(raw)
    if (q['schema'],q['exactSource'],q['layoutSha256'],q['cellSize'],q['nativeBlocksCreated'])!=(
            'origins/terrain-relief-authoring-scaffold/1',common.CURRENT_GEOMETRY,common.PLAN_SHA,16,False):
        raise ValueError('incorrect relief scaffold provenance')
    return {r:{(cx,cz):h for cx,cz,h,mat,wet,n,anchored in q['fields'][r]} for r in realms}

def late_anchors(w,listing,regions,guide):
    anchors={}
    for rx,rz in regions:
        name=listing.get((rx,rz))
        if name is None:continue
        for cx,cz,data in common.region_chunks(w.read(name),rx,rz,decoder=common.native_decode):
            if (cx,cz) not in guide:continue
            tops={}
            for (x,y,z),m in data.items():
                if m not in common.FULL_AIR and y>tops.get((x,z),(-65,None))[0]:tops[x,z]=y,m
            full=[y for y,m in tops.values() if m in common.FLOORS]
            if len(full)>=16:anchors[cx,cz]=float(median(full))
    return anchors

def surface(realm,guide,anchors,river,cx,cz,columns):
    local=[(16*u+8,16*v+8,g) for (u,v),g in anchors.items() if abs(u-cx)<=4 and abs(v-cz)<=4]
    for a,b in columns:
        x,z=16*cx+a,16*cz+b
        base=common.interpolated(guide,x,z,cx,cz)
        d=line_dist(x/SCALE,z/SCALE,river)*SCALE
        if realm=='articuno':
            ridge=2.4*sin((x*.45-z*.77)/44)+1.3*sin((x+z*.53)/27)
            y=base+ridge-4.5*(1-common.curve((d-13)/38))
        else:
            ridge=2.2*sin((x*.61+z*.82)/50)+1.1*sin((z-.47*x)/33)
            y=base+ridge-5.4*(1-common.curve((d-10)/32))
        if local:
            dist=[(hypot(x+.5-u,z+.5-v),q) for u,v,q in local]
            weight=[(common.curve(1-dd/57)**2,q) for dd,q in dist if dd<57]
            if weight:
                fraction=1-common.curve((min(dd for dd,q in dist)-11)/44)
                y=(1-fraction)*y+fraction*sum(w*q for w,q in weight)/sum(w for w,q in weight)
        y=round(y)
        if not 43<=y<=190:raise ValueError(f'{realm} surface outside reviewed height envelope: {y}')
        if realm=='articuno':
            if y>=155:
                rock='packed_ice' if sin((.66*x-.39*z)/65)>.58 and d<125 else 'snow_block'
                below='andesite'
            elif d<27:
                rock='calcite' if y>=112 else 'clay';below='tuff'
            elif d<74:
                rock='tuff' if sin((x+z*.45)/74)>-.24 else 'andesite';below='andesite'
            else:
                rock='andesite' if y<126 else 'snow_block';below='andesite'
        elif d<23 and y<124:rock='tuff';below='andesite'
        elif y>=145:
            rock='blackstone' if sin((x-.44*z)/76)>.33 else 'basalt';below='andesite'
        elif d<84 or y<108:
            rock='terracotta' if sin((x*.36+z)/94)>-.67 else 'tuff';below='andesite'
        else:rock='tuff' if sin((x-.65*z)/64)>.28 else 'terracotta';below='basalt'
        yield a,b,y,'minecraft:'+rock,'minecraft:'+below

def packet(realm,guide,anchors,river,cx,cz,columns,stats,sample):
    cells={};tops={}
    for x,z,y,cap,sub in surface(realm,guide,anchors,river,cx,cz,columns):
        tops[x,z]=y
        stats['newColumns']+=1;stats['surface:'+cap]+=1
        stats['minY']=min(stats['minY'],y);stats['maxY']=max(stats['maxY'],y)
        for yy in range(y-13,y-2):cells[x,yy,z]='minecraft:andesite'
        cells[x,y-2,z]=cells[x,y-1,z]=sub;cells[x,y,z]=cap
    if not cells:raise ValueError('empty new candidate chunk')
    for (x,z),h in tops.items():
        for dx,dz in ((1,0),(0,1)):
            target=tops.get((x+dx,z+dz))
            if target is not None:
                step=abs(target-h);stats['examinedInternalAdjacencies']+=1
                stats['internalStepsAboveOne']+=step>1;stats['maxInternalStep']=max(stats['maxInternalStep'],step)
    stats['newVoxels']+=len(cells)
    data=common.chunk_nbt(cx,cz,cells)
    if sample and common.parse_chunk(data,cx,cz)!=cells:raise ValueError('dry Anvil chunk roundtrip failed')
    p=b'\x02'+zlib.compress(data,5);q=common.i32(len(p))+p
    n=ceil(len(q)/common.SECTOR)
    if not 1<=n<=64:raise ValueError('outside chunk packet allowance')
    return q.ljust(n*common.SECTOR,b'\0'),n

def write(archive,mask,scaffold,plan,out,*,realms=('articuno','moltres'),sample_only=False):
    if not realms or len(set(realms))!=len(realms) or not set(realms)<=CASES.keys():raise ValueError('wrong region profile')
    if archive.resolve()==out.resolve() or common.digest(archive)!=common.LATE_FRONTS or common.digest(plan)!=common.PLAN_SHA:
        raise ValueError('incorrect exact late-front source or original layout')
    maskdata=gzip.decompress(mask.read_bytes())
    masks,totals=common.owners(maskdata)
    relief=guides(scaffold,realms)
    layout=json.loads(plan.read_bytes())
    confirmed={}
    geometry={}
    outlines={r:outline(CASES[r]['poly']) for r in realms}
    for r in realms:
        case=CASES[r]
        if sample_only: confirmed[case['sample']]=r
        else:
            for key in case['regions']:
                if key in confirmed:raise ValueError('selected realm Anvil regions would overlap')
                confirmed[key]=r
    with ZipFile(archive) as parent:
        listing={}
        old=set()
        for name in parent.namelist():
            match=common.GEOMETRY_REGION.fullmatch(name)
            if not match:continue
            key=tuple(map(int,match.groups()))
            if key in listing:raise ValueError('repeated original region')
            listing[key]=name
            old.update(common.occupied(parent.read(name),*key))
        receipt={'schema':'origins/matched-detached-substrates/1','parentSha256':common.LATE_FRONTS,
            'reserveSha256':common.sha256(maskdata).hexdigest(),'scaffoldSha256':SCAFFOLD_SHA,
            'visualApproval':False,'nativeSettlementOrGameplay':False,'waterActivated':False,
            'sampleOnly':sample_only,'oldNativeChunksPreserved':len(old),'oldGeometryPacketsByteIdentical':True,
            'detachedDryRouteBufferBlocks':2,'layerThickness':14,'realms':{}}
        for r in realms:
            case=CASES[r]
            geometry[r]=late_anchors(parent,listing,case['regions'],relief[r])
            receipt['realms'][r]={'name':case['label'],'reserveColumns':totals[r],
                'outlineXZ':case['poly'],'exactLateFrontMedianAnchors':len(geometry[r]),'regions':{},'detachedSeams':[]}
        groups={k:[] for k in confirmed}
        for (cx,cz),by_realm in masks.items():
            k=cx//32,cz//32
            r=confirmed.get(k)
            if r is not None and r in by_realm and (cx,cz) not in old:groups[k].append((cx,cz,by_realm[r]))
        with out.open('xb') as f,ZipFile(f,'w',ZIP_DEFLATED,compresslevel=6) as dst:
            for key,name in sorted(listing.items()):
                if key not in confirmed:dst.writestr(zip_info(name),parent.read(name),compresslevel=6)
            for (rx,rz),r in sorted(confirmed.items()):
                name=common.member_at(rx,rz)
                baseline=parent.read(name) if (rx,rz) in listing else common.ZERO_HEADER
                head=bytearray(baseline[:8192]); case=receipt['realms'][r]
                stats=Counter(newColumns=0,newVoxels=0,newChunks=0,decodedSamples=0,minY=319,maxY=-64)
                with SpooledTemporaryFile(max_size=4*1024*1024) as body:
                    body.write(baseline[8192:])
                    for cx,cz,rows in sorted(groups[rx,rz],key=lambda v:(v[1],v[0])):
                        columns=tuple(common.chunk_columns(cx,cz,rows,old,outlines[r]))
                        if not columns:continue
                        for dx,dz,direction in common.EDGES:
                            if (cx+dx,cz+dz) in old and any(
                                (x==(2 if dx<0 else 13) if dx else z==(2 if dz<0 else 13)) for x,z in columns):
                                case['detachedSeams'].append([cx,cz,direction,cx+dx,cz+dz])
                        cell=cx%32+32*(cz%32)
                        if head[cell*4:cell*4+4]!=b'\0'*4:raise ValueError('existing native packet at a selected slot')
                        check=stats['newChunks']==0 or stats['newChunks']%256==0
                        packed,n=packet(r,relief[r],geometry[r],layout[r]['river'],cx,cz,columns,stats,check)
                        head[cell*4:cell*4+4]=(2+body.tell()//common.SECTOR).to_bytes(3,'big')+bytes((n,))
                        body.write(packed);stats['newChunks']+=1;stats['decodedSamples']+=check
                        if sample_only and stats['newChunks']>=16:break
                    for pos in range(1024):
                        former=baseline[4*pos:4*pos+4]
                        if former!=b'\0'*4 and head[4*pos:4*pos+4]!=former:raise ValueError('old native entry changed')
                    body.seek(0)
                    if body.read(len(baseline)-8192)!=baseline[8192:]:raise ValueError('old packet bytes changed')
                    body.seek(0)
                    with dst.open(zip_info(name),'w') as member:
                        member.write(head);shutil.copyfileobj(body,member,1<<20)
                case['regions'][name]=dict(stats)
            for r,case in receipt['realms'].items():
                columns=sum(row['newColumns'] for row in case['regions'].values())
                if not columns or (not sample_only and columns!=CASES[r]['columns']):
                    raise ValueError(f'inexact selected mask footprint: {r}/{columns}')
                case['newColumns']=columns
                case['detachedSeamCount']=len(case['detachedSeams'])
            dst.writestr(zip_info('substrate-receipt.json'),json.dumps(receipt,indent=2)+'\n',compresslevel=6)
            dst.writestr(zip_info('provenance/parent-geometry-receipt.json'),parent.read('geometry-receipt.json'),compresslevel=6)
    return receipt

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for name in ('archive','mask','scaffold','plan','out'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--realm',choices=('articuno','moltres','both'),default='both')
    p.add_argument('--sample-only',action='store_true')
    a=p.parse_args()
    print(json.dumps(write(a.archive,a.mask,a.scaffold,a.plan,a.out,
        realms=tuple(CASES) if a.realm=='both' else (a.realm,),sample_only=a.sample_only),indent=2))
