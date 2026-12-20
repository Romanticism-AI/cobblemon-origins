"""Render native before/after caps from two geometrically identical archives."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from zipfile import ZipFile

import numpy as np
from PIL import Image,ImageDraw,ImageFont
from combined_native_atlas import palette
from zapdos_ecological_surface import (PARENTS,OLD,SOURCE,MAT,NODATA,SHAPE,area,input_regions,
    records,payload,native_decode,need)

def native_caps(inherited,parent,review,substrate):
    a=np.full(SHAPE,NODATA,dtype=np.int16);before=np.zeros(SHAPE,dtype=np.uint8);after=np.zeros(SHAPE,dtype=np.uint8)
    with ZipFile(inherited) as earlier,ZipFile(parent) as old,ZipFile(review) as new,ZipFile(substrate) as fixed:
        r0=json.loads(old.read('geometry-receipt.json'));r1=json.loads(new.read('geometry-receipt.json'))
        changed=r1['composition']['zapdosEcologicalStudy']['changedRegions']
        stock=json.loads(fixed.read('substrate-receipt.json'))['regions']
        need(set(changed)<=set(stock) and r0['dry_blocks']==r1['dry_blocks'],'Not exact terrain-only change')
        for name,(rx,rz,origin,source,current,fresh) in input_regions(earlier,old,fixed).items():
            variant=new.read(name)
            need(sha256(variant).hexdigest()==r1['regions'][name]['sha256'],'Changed native region digest')
            p=records(variant);need(current.keys()==p.keys(),'Changed native packet inventory')
            cells=0
            for i in sorted(fresh):
                cx,cz=32*rx+i%32,32*rz+i//32;z0,x0=area(cx,cz)
                left=native_decode(payload(source[i]),cx,cz)
                local={}
                for (x,y,z),m in left.items():
                    if (x,z) not in local or y>local[x,z][0]:local[x,z]=(y,m)
                right=native_decode(payload(p[i]),cx,cz)
                for (x,z),(y,m) in local.items():
                    need((x,y,z) in right,'Missing top support in native output')
                    a[z0+z,x0+x]=y
                    before[z0+z,x0+x]=MAT.index(m.removeprefix('minecraft:'))
                    after[z0+z,x0+x]=MAT.index(right[x,y,z].removeprefix('minecraft:'))
                cells+=len(local)
            need(cells==stock[name]['newColumns'],'Unexpected substrate/native column inventory')
        need(np.count_nonzero(a!=NODATA)==807366,'Changed full top raster column inventory')
    return a,before,after

def hillshade(heights,arr,pigments):
    valid=heights!=NODATA;h=heights.astype(np.float32)
    ns=[]
    for dz,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        v=np.roll(h,(dz,dx),axis=(0,1));ns.append(np.where(v==NODATA,h,v))
    g=(ns[0]-ns[1]+ns[2]-ns[3])*.5
    shade=np.clip(.94+g*.065,.55,1.26)
    data=np.clip(pigments[arr]*shade[...,None],0,255).astype(np.uint8)
    data[~valid]=(20,31,40)
    return Image.fromarray(data,'RGB')

def build(inherited,parent,review,substrate,client,out,report):
    need(sha256(inherited.read_bytes()).hexdigest()==OLD and sha256(parent.read_bytes()).hexdigest() in PARENTS and sha256(substrate.read_bytes()).hexdigest()==SOURCE,'Untrusted render sources')
    a,old,new=native_caps(inherited,parent,review,substrate)
    colors=palette(client,{'minecraft:'+m for m in MAT})
    pigments=np.array([colors['minecraft:'+m] for m in MAT],dtype=np.float32)
    before,after=(hillshade(a,v,pigments) for v in (old,new))
    canvas=Image.new('RGB',(1256,768),'#14202a');d=ImageDraw.Draw(canvas)
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    big=ImageFont.truetype(font,24);normal=ImageFont.truetype(font,15)
    d.text((18,12),'EAST THUNDERHEAD  /  NATIVE SURFACE STUDY',font=big,fill='#eed5ae')
    for x,im,title in ((18,before,'BEFORE · BASE SUBSTRATE'),(640,after,'AFTER · RUNOFF, WOODLAND FLOOR AND SCREE')):
        d.text((x,52),title,font=normal,fill='#e0e3e0')
        im.thumbnail((598,665),Image.Resampling.LANCZOS);canvas.paste(im,(x,76))
    d.text((18,738),'Same dry height and volume. Stock 1.21.1 texture averages. Offline review. Terrain outline not changed.',font=normal,fill='#aebdc6')
    canvas.save(out)
    r={'actualNativeColumnsCompared':int(np.count_nonzero(a!=NODATA)),
       'surfaceTransitions':int(np.count_nonzero((a!=NODATA)&(old!=new))),
       'imageSha256':sha256(out.read_bytes()).hexdigest(),'clientRender':False}
    with report.open('x') as f:f.write(json.dumps(r,indent=2)+'\n')
    return r

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('inherited','parent','review','substrate','client','out','report'):p.add_argument('--'+k,type=Path,required=True)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
