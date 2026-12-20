"""Dry ecological surface review: retain every support, replace selected top cubes only."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
import zlib

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'qa'),str(ROOT/'platform')]
from east_thunderhead_substrate import native_decode
from galespine_lee_spall import records,payload
from rimefold_basin import zip_item
from offline_anvil import chunk_nbt
from realm_footprint import GEOMETRY_REGION

OLD='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
SOURCE='0c5146dee99e1a9d86c56e4e3b9126a3c5c75b82fe5ebc924be456cee3487845'
PARENTS={
 '9c92ff138be8f53ef6c458b08ecd61a4ead00ec43067d2c323bfe422029fa5ee',
 'bed78e7a9ccd2d4cafb18865d7a23aebcf5e8800fffd898477a6069b4099da8a',
}
BOUNDS=(1728,-1536,2848,-224) # x/z lower inclusive, x/z upper exclusive; margin for most terrain-aware gradients
MAT=('andesite','tuff','moss_block','clay','basalt','smooth_basalt','blackstone')
SHAPE=(BOUNDS[3]-BOUNDS[1],BOUNDS[2]-BOUNDS[0])
NODATA=-1024
DIRECTIONS=((-1,0),(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1))

def need(ok,message):
    if not ok:raise ValueError(message)

def digest(raw):return sha256(raw).hexdigest()

def area(cx,cz):return cz*16-BOUNDS[1],cx*16-BOUNDS[0]

def fields(clean):
    """From measured top elevations, not low-resolution map textures."""
    valid=clean!=NODATA
    near=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    h=clean[tuple(near)].astype(np.float32)
    fine=gaussian_filter(h,2.4);g=np.gradient(fine)
    slope=np.hypot(*g)
    basin=gaussian_filter(h,21)-gaussian_filter(h,4.5)
    # Low-frequency accumulation routes strictly downhill on the smoothed
    # height surface. No artificial river position, and no invented water.
    flat=fine.ravel()
    target=np.full(flat.shape,-1,dtype=np.int32)
    fall=np.zeros(fine.shape,dtype=np.float32)
    index=np.arange(flat.size,dtype=np.int32).reshape(fine.shape)
    for dz,dx in DIRECTIONS:
        neighbor=np.roll(fine,(-dz,-dx),axis=(0,1))
        allowed=np.roll(valid,(-dz,-dx),axis=(0,1))&valid
        allowed[[0,-1],:]=False;allowed[:,[0,-1]]=False
        gradient=(fine-neighbor)/(1.41421356 if dx and dz else 1)
        choose=allowed&(gradient>fall+1e-5)
        fall[choose]=gradient[choose];target[choose.ravel()]=np.roll(index,(-dz,-dx),axis=(0,1))[choose]
    acc=valid.ravel().astype(np.int32)
    direct=np.flatnonzero(target>=0)
    for i in direct[np.argsort(-flat[direct],kind='stable')]:
        acc[target[i]]+=acc[i]
    drainage=np.log1p(acc.reshape(h.shape)).astype(np.float32)
    wet=gaussian_filter(drainage,8.0)
    draw=distance_transform_edt(~((drainage>4.05)&valid))
    edge=distance_transform_edt(valid)
    return valid,h,slope,basin,wet,draw,edge

def material_field(clean):
    valid,h,slope,basin,wet,draw,edge=fields(clean)
    # Slow transitions determined by two bounded relief-relative indices:
    # strong exposed slopes lose organics; protected low concavities collect
    # shaded mats or dry silt. Tall domes keep dark fractured outcrops.
    grove=(wet-3.10)*1.10+basin*.19-(h-107)*.023-slope*.75
    crest=(h-124)*.07+slope*.75-basin*.14
    silt=(draw<3.5)&(basin>0.81)&(h<113)&(slope<.25)&(edge>5)&(wet>3.1)
    scree=(edge<10)&(slope>.22)
    result=np.zeros(clean.shape,dtype=np.uint8)
    result[((wet-3.4)*.25+basin*.16+slope*.90>.30)|(slope>.39)|(basin>1.25)]=1   # porous tuff weathering apron
    result[(grove>.35)&(slope<.26)&(edge>13)]=2     # dry woodland-floor indicator, not added forest
    result[silt]=3                                 # narrow dry mineral-rich runoff beds
    result[(crest>1.45)&(grove<.5)]=4                # basalt outcrops
    result[(crest>2.35)&(basin<-.34)&(slope<.37)]=5 # weathered high ridge faces
    result[(crest>2.12)&(slope>.56)]=6               # very limited exposed fractured basalt
    result[scree&(result<3)]=1
    result[~valid]=0
    return result,(valid,h,slope,basin,wet,draw,edge)

def input_regions(old,current,source):
    inventory=json.loads(source.read('substrate-receipt.json'))['regions']
    old_names=set(old.namelist())
    table={}
    for name,m in sorted(inventory.items()):
        rx,rz=map(int,GEOMETRY_REGION.fullmatch(name).groups())
        old_packets=records(old.read(name)) if name in old_names else {}
        src=records(source.read(name))
        cur=records(current.read(name))
        need(not src.keys()-cur.keys() and all(src.get(k)==v for k,v in old_packets.items()),'Bad substrate ancestry')
        fresh=src.keys()-old_packets.keys()
        need(len(fresh)==m['newChunks'],'Substrate chunk inventory mismatch')
        table[name]=(rx,rz,old_packets,src,cur,fresh)
    return table

def load_surface(table):
    heights=np.full(SHAPE,NODATA,dtype=np.int16)
    initial=np.zeros(SHAPE,dtype=np.uint8)
    for rx,rz,older,src,cur,fresh in table.values():
        for i in sorted(fresh):
            cx,cz=32*rx+i%32,32*rz+i//32;a,b=area(cx,cz)
            vox=native_decode(payload(src[i]),cx,cz)
            tops={}
            for (x,y,z),m in vox.items():
                if (x,z) not in tops or y>tops[x,z][0]:tops[x,z]=y,m
            for (x,z),(y,m) in tops.items():
                need(0<a+z<SHAPE[0]-1 and 0<b+x<SHAPE[1]-1 and heights[a+z,b+x]==NODATA,'Surface out of exact bounds or duplicate')
                heights[a+z,b+x]=y
                initial[a+z,b+x]=MAT.index(m.removeprefix('minecraft:'))
    need(np.count_nonzero(heights!=NODATA)==807366,'Zapdos surface census drift')
    return heights,initial

def encode(raw):
    data=zlib.compress(raw,6)
    packet=(len(data)+1).to_bytes(4,'big')+b'\x02'+data
    return packet+bytes((-len(packet))%4096)

def rebuild_region(original,packets):
    sector=2;header=bytearray(4096);stream=[]
    for i,blob in sorted(packets.items()):
        n=len(blob)//4096;need(0<n<256,'bad native packet size')
        header[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n])
        sector+=n;stream.append(blob)
    return bytes(header)+original[4096:8192]+b''.join(stream)

def write_region(original,row,heights,materials):
    rx,rz,old,src,current,fresh=row
    final=dict(current);changes=Counter();old_swaps=0
    for i in sorted(fresh):
        if current[i]!=src[i]:
            # Preserve exact two seam packet changes as published, including
            # support cubes and their immediately adjacent original material.
            old_swaps+=1;continue
        cx,cz=32*rx+i%32,32*rz+i//32;a,b=area(cx,cz)
        decoded=native_decode(payload(src[i]),cx,cz)
        revised=decoded.copy()
        need(chunk_nbt(cx,cz,decoded)==payload(src[i]),'Existing packet metadata not reproducible')
        for (x,y,z),m in decoded.items():
            if y!=heights[a+z,b+x]:continue
            mat='minecraft:'+MAT[materials[a+z,b+x]]
            if mat==m:continue
            changes[m.removeprefix('minecraft:')+'→'+mat.removeprefix('minecraft:')]+=1
            revised[x,y,z]=mat
        if revised!=decoded:
            raw=chunk_nbt(cx,cz,revised)
            need(native_decode(raw,cx,cz)==revised and decoded.keys()==revised.keys(),'Native before/after occupancy changed')
            final[i]=encode(raw)
    need(all(final[i]==p for i,p in current.items() if i not in fresh or p!=src[i]),'Changed an inherited or seam packet')
    native=rebuild_region(original,final)
    need(records(native)==final,'Rebuilt region lookup differs')
    return native,changes,old_swaps,sum(final[i]!=p for i,p in current.items())

def summary(original,revised,valid):
    base=Counter({m:int(np.count_nonzero(valid&(original==i))) for i,m in enumerate(MAT)})
    study=Counter({m:int(np.count_nonzero(valid&(revised==i))) for i,m in enumerate(MAT)})
    return {'before':dict(base),'proposed':dict(study)}

def build(old,source,parent,out=None,diagnostic=None):
    parent_sha=digest(parent.read_bytes())
    need(digest(old.read_bytes())==OLD and digest(source.read_bytes())==SOURCE and parent_sha in PARENTS,'Unreviewed ecological source')
    with ZipFile(old) as previous,ZipFile(source) as substrate,ZipFile(parent) as joined:
        table=input_regions(previous,joined,substrate)
        heights,initial=load_surface(table)
        material,measures=material_field(heights)
        valid=measures[0]
        stats=summary(initial,material,valid)
        if diagnostic:
            np.savez_compressed(diagnostic,height=heights,before=initial,proposed=material,valid=valid)
        if out is None:return stats
        manifest=json.loads(joined.read('geometry-receipt.json'))
        all_changes=Counter();updated=[];skipped=packets=0
        with ZipFile(out,'x') as dest:
            for name in sorted(manifest['regions']):
                data=joined.read(name)
                need(digest(data)==manifest['regions'][name]['sha256'],'Parent region digest changed')
                if name in table:
                    new,changes,seam,made=write_region(data,table[name],heights,material)
                    all_changes.update(changes);skipped+=seam;packets+=made
                    if made:
                        updated.append(name);data=new
                        manifest['regions'][name]['sha256']=digest(data)
                zip_item(dest,name,data)
            need(skipped==1 and packets>2000,'Unexpected exact protected seam or rewrite scope')
            stats.update({
              'parent':parent_sha,'source':SOURCE,'occupiedCoordinatesUnchanged':True,'oldPacketsUntouched':True,
              'seamPacketsUntouched':True,'changedSurfaceVoxels':sum(all_changes.values()),'rewrittenPackets':packets,
              'protectedModifiedSubstratePackets':skipped,'changedRegions':updated,'transitions':dict(all_changes),
              'visualApproval':False,'waterActivated':False,'runtimeVerified':False})
            manifest['composition']={'zapdosEcologicalStudy':stats,'notAPlayableSave':True}
            zip_item(dest,'geometry-receipt.json',json.dumps(manifest,sort_keys=True).encode()+b'\n')
            zip_item(dest,'README.txt',b'Ecological surface review only. No world, runtime, native traversal or visual approval.\n')
        return {**stats,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','source','parent'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--out',type=Path);p.add_argument('--diagnostic',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2,sort_keys=True))
