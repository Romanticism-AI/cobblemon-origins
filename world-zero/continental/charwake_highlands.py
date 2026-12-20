"""Moltres' far Charwake Highlands, a native erosion-and-cover study."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from zipfile import ZipFile
import json

import numpy as np
from scipy.ndimage import distance_transform_edt,gaussian_filter
from articuno_moraine_ecology import OLD,OPTS,digest,noise,prng
from zapdos_ecological_surface import need,records,payload,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt

PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
SUBSTRATE='526e44589aa5dcd57e1a6c8298f16fb4e11599c556d6bf3efb57ef25c9801f3d'
REGION='region/r.-1.3.mca'
REGION_SHA='07bacff3e1f4514deb8ded1657f7dd0a20b854cee36de988e16f5e09cd4f808d'
X0,Z0=-512,1536
MATS=('basalt','terracotta','tuff','blackstone','smooth_basalt','andesite','granite','deepslate','moss_block')
# One rough spine, sourced uphill in the southeast rather than a raster
# of volcano-like bumps. Ash scour is offset west and branches into one
# quieter, wider side wash on its lowest half.
FLOW=((-78,1994,6),(-99,1975,11),(-117,1951,16),(-135,1930,18),(-152,1910,21),
      (-172,1887,19),(-191,1868,23),(-223,1841,18),(-242,1820,15),
      (-272,1791,14),(-307,1761,9),(-329,1733,4))
WASH=((-119,2017,2),(-149,1991,4),(-168,1965,7),(-184,1947,8),(-199,1929,10),
      (-221,1908,12),(-242,1892,10),(-259,1874,9),(-283,1849,10),
      (-310,1823,8),(-337,1803,6),(-360,1780,4),(-374,1759,2))
FORK=((-263,1872,4),(-291,1864,6),(-317,1851,7),(-341,1849,6),
      (-365,1842,5),(-396,1832,3))
# Hand-set erosional buttresses of unequal lengths, tapered laterally,
# perpendicular to flow. Not rocks scattered on top of bare hills.
BUTTRESSES=((-107,1964,16,7,7,-.85),(-124,1940,29,9,14,-.61),
 (-147,1923,23,10,13,-.78),(-163,1900,16,10,10,-.46),
 (-195,1880,22,8,12,-.58),(-208,1858,19,10,9,-.64),
 (-247,1828,23,11,9,-.54),(-271,1805,18,8,8,-.68),
 (-298,1786,13,9,6,-.59),(-311,1769,15,7,5,-.53))
# Protected lee soils along the low-flow branch and away from the exposed
# parent-ridge crest. Each pocket follows substrate grade and moisture proxy.
ROOTING=((-383,1808,19,12),(-341,1827,15,10),(-320,1860,13,9),
 (-297,1825,19,13),(-360,1871,16,11),(-284,1858,10,12))

def xy(i):
    return -32+i%32,96+i//32

def decode(i,p):
    return parse_chunk(payload(p),*xy(i),**OPTS)

def raster(source):
    h=np.full((512,512),-1024,dtype=np.int16);m=np.full(h.shape,-1,dtype=np.int8)
    for i,p in source.items():
        x0,z0=i%32*16,i//32*16
        for (x,y,z),kind in decode(i,p).items():
            if y>h[z+z0,x+x0]:
                h[z+z0,x+x0]=y;m[z+z0,x+x0]=MATS.index(kind[10:])
    return h,m

def ell(col,row,x,z,rx,rz,skew):
    return ((col-x-skew*(row-z))/rx)**2+((row-z)/rz)**2

def linefield(col,row,points,radius):
    influence=np.zeros(col.shape,dtype=np.float32)
    ratio=np.full(col.shape,10.,dtype=np.float32)
    for (x,z,p),(X,Z,q) in zip(points,points[1:]):
        u=np.clip(((col-x)*(X-x)+(row-z)*(Z-z))/((X-x)**2+(Z-z)**2),0.,1.)
        d=np.hypot(col-x-u*(X-x),row-z-u*(Z-z))
        w=radius*(.46+.55*np.minimum(1.,(p+u*(q-p))/12.))
        r=d/w
        ratio=np.minimum(ratio,r)
        influence=np.maximum(influence,(p+u*(q-p))*np.maximum(0.,1-r*r)**1.24)
    return influence,ratio

def land(h,m):
    native=h!=-1024;t,z=np.indices(h.shape);row=t+Z0;col=z+X0
    ij=distance_transform_edt(~native,return_distances=False,return_indices=True)
    g=h[tuple(ij)].astype(np.float32)
    gradient=np.gradient(gaussian_filter(g,3.))
    slope=np.hypot(*gradient)
    trap=gaussian_filter(g,25)-gaussian_filter(g,5)
    near_edge=np.minimum.reduce((t,z,511-t,511-z))
    safe=native&(near_edge>12)&(distance_transform_edt(native)>12)
    organic=np.zeros(h.shape,dtype=np.float32);coherent=np.zeros(h.shape,dtype=np.float32)
    broken=np.zeros(h.shape,dtype=np.float32)
    for j,i in zip(*np.nonzero(safe)):
        x,zz=i+X0,j+Z0
        coherent[j,i]=.64*noise(x,zz,26)+.36*noise(x,zz,56)
        broken[j,i]=.61*noise(x,zz,5)+.39*noise(x,zz,11)
    spine,flow=linefield(col,row,FLOW,33)
    cut,main=linefield(col,row,WASH,22)
    fork,branch=linefield(col,row,FORK,17)
    cut=np.maximum(cut,fork*.67)
    rim=np.zeros(h.shape,dtype=np.float32)
    for x,zz,rx,rz,tall,skew in BUTTRESSES:
        rim=np.maximum(rim,tall*np.maximum(0.,1-ell(col,row,x,zz,rx,rz,skew))**.67)
    ridge=np.maximum(rim,spine*.67)
    off=(coherent-.5)*4.3+(broken-.5)*3.
    change=np.rint(np.maximum(0.,ridge+off*.55)*(ridge>.5)-np.maximum(0.,cut+off*.48)*(cut>.5)).astype(np.int16)
    change[~safe]=0
    after=h+change
    # Fine oxidized ash settles at the low lip; broken high ledges expose
    # dark volcanic surfaces. Broken pockets are indexed by actual
    # inclination, drainage pressure and paleochannel geomorphology.
    cap=m.copy();edge_feather=near_edge>9+41*coherent
    valid=native&safe&edge_feather
    ash=(coherent-.41)*2.4+(144-h)*.033+trap*.22-slope*.67
    cap[valid&(ash>.19)]=2                    # mineral ash settled on fine shoulders
    cap[valid&(ash>.57)&(coherent>.47)]=1    # ochre only where oxidation soil can accumulate
    glaze=valid&(flow<.94)&(ridge>1)
    cap[glaze]=0
    cap[glaze&(broken>.58)]=3
    cap[glaze&(broken<.39)]=4
    channel=valid&((main<.90)|(branch<.74))&(cut>1.5)
    cap[channel]=2
    cap[channel&(broken<.38)]=5
    cap[channel&(broken>.54)&(coherent>.37)]=1
    porphyry=valid&(ridge>4)&(broken>.57)&(coherent<.50)
    cap[porphyry]=7
    for x,zz,rx,rz in ROOTING:
        organic+=np.exp(-2.1*ell(col,row,x,zz,rx,rz,-.25))
    moist=valid&(organic>.23)&(np.abs(change)<=2)&(slope<.47)&(h<147)&(broken>.49)&(~glaze)
    cap[moist]=8
    return after,cap,moist,ridge,cut

def build(older,host,substrate,out,diagnostic=None):
    need(tuple(digest(p.read_bytes()) for p in (older,host,substrate))==(OLD,PARENT,SUBSTRATE),'Wrong Charwake exact archive lineage')
    with ZipFile(older) as old,ZipFile(host) as parent,ZipFile(substrate) as source:
        need(REGION not in old.namelist(),'Target region now contains authored signed packets')
        raw=parent.read(REGION);need(digest(raw)==REGION_SHA and raw==source.read(REGION),'Not exact untouched Moltres substrate')
        packets=records(raw);h,m=raster(packets);H,c,moist,_,_=land(h,m)
        final=dict(packets);delta=Counter();touched=0
        for i,p in sorted(packets.items()):
            x0,z0=i%32*16,i//32*16
            a=decode(i,p);b=a.copy()
            for zz in range(16):
                for x in range(16):
                    k,j=x+x0,zz+z0;y0,y1=map(int,(h[j,k],H[j,k]))
                    if y0==-1024:continue
                    if y1<y0:
                        for y in range(y1+1,y0+1):del b[x,y,zz];delta['removedRock']+=1
                    elif y1>y0:
                        for y in range(y0+1,y1+1):
                            rock='blackstone' if y>=y1-3 and c[j,k]==3 else ('basalt' if y>=y1-6 and c[j,k]!=7 else 'deepslate')
                            b[x,y,zz]='minecraft:'+rock;delta['addedRock']+=1
                    top=MATS[c[j,k]]
                    if b.get((x,y1,zz))!='minecraft:'+top:
                        b[x,y1,zz]='minecraft:'+top;delta['cap:'+top]+=1
                    # An ash slope is not a field of randomly scattered plants.
                    # Very sparse natural new growth in discrete cool lee soils.
                    if moist[j,k] and prng(k+X0,j+Z0,35)>.905:
                        b[x,y1+1,zz]='minecraft:fern';delta['ferns']+=1
            if a==b:continue
            packed=chunk_nbt(*xy(i),b,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(packed,*xy(i),**OPTS)==b,'Native state readback changed')
            final[i]=encode(packed);touched+=1
        native=rebuild_region(raw,final);need(records(native)==final,'Native region directory mismatch')
        manifest=json.loads(parent.read('geometry-receipt.json'));mapping=manifest['regions']
        mass=delta['addedRock']-delta['removedRock']+delta['ferns']
        mapping[REGION]['sha256']=digest(native);mapping[REGION]['dry_blocks']+=mass;manifest['dry_blocks']+=mass
        receipt={'label':'Charwake Highlands','parent':PARENT,'region':REGION,'sourceRegionSha256':REGION_SHA,
             'surveyedNativeColumns':int(np.count_nonzero(m>=0)),'treatedPackets':touched,
             'oldAuthoredPacketsInRegion':0,'deltas':dict(delta),
             'channeledColumns':int(np.count_nonzero(H<h)),'spineAndRibColumns':int(np.count_nonzero(H>h)),
             'deepestCut':int(np.max(h-H)),'highestBuiltRib':int(np.max(H-h)),
             'waterOrLavaAdded':False,'nativeClient':False,'runtimeEnabled':False,'visualApproval':False}
        manifest['composition']['charwakeHighlands']=receipt
        if diagnostic:np.savez_compressed(diagnostic,oldHeight=h,newHeight=H,oldMaterial=m,newMaterial=c)
        with ZipFile(out,'x') as z:
            for n,row in sorted(mapping.items()):
                v=native if n==REGION else parent.read(n)
                need(digest(v)==row['sha256'],'An unrelated region changed')
                zip_item(z,n,v)
            zip_item(z,'geometry-receipt.json',json.dumps(manifest,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Charwake Highlands terrain review only. No installation or server data.\n')
    return {**receipt,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for key in ('older','host','substrate','out'):p.add_argument(key,type=Path)
    p.add_argument('--diagnostic',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
