"""Stormbent floodplain: native seasonal upland runoff and dry riparian fringe."""
from argparse import ArgumentParser
from collections import Counter,deque
from pathlib import Path
from zipfile import ZipFile
import json

import numpy as np
from scipy.ndimage import distance_transform_edt
from articuno_moraine_ecology import OLD,OPTS,digest,noise,prng
from zapdos_ecological_surface import need,records,payload,encode,rebuild_region,zip_item
from offline_anvil import parse_chunk,chunk_nbt
from zapdos_windfold_grove import tree

PARENT='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
ORIGINAL_REGION='7464fea4bc7409ee2d04fb201bcd63d30954c7f56555bd7f5a16b1a544dcb093'
REGION='region/r.3.-3.mca'
X0,Z0=1536,-1536
MATS=('andesite','tuff','moss_block','basalt','smooth_basalt','blackstone','clay','stone','granite')
# Downhill from the high southern head into the lower NE outlet. The
# distinct cross sections carry east/west width, cut depth and bench rise.
TRUNK=((-1099,1996,7,5,2,1),(-1114,2006,11,12,7,3),(-1133,1991,13,10,8,5),
  (-1151,1975,14,16,9,8),(-1171,1967,13,18,9,7),(-1193,1968,19,14,8,5),
  (-1215,1957,17,13,9,6),(-1236,1943,14,16,10,7),(-1255,1939,14,16,10,8),
  (-1275,1949,16,17,9,6),(-1296,1968,19,12,9,5),(-1317,1978,15,14,8,5),
  (-1338,1978,12,15,8,7),(-1358,1972,11,13,7,6),(-1378,1965,10,14,7,6),
  (-1398,1969,9,13,6,5),(-1416,1984,10,13,5,4),(-1435,2001,12,10,4,3),
  (-1448,2021,4,4,1,1))
BRANCH=((-1148,1836,4,5,1,1),(-1162,1845,7,8,4,3),(-1181,1863,9,9,5,4),
  (-1198,1882,11,9,6,4),(-1218,1902,12,9,7,5),(-1237,1922,13,10,9,4),
  (-1255,1939,12,12,8,3))
# Chosen within separate upper-bank riparian benches. Arrays describe
# biological shelter, not rows of trees or a stamping grid.
THICKETS=((1984,-1381,16,24,.8),(1949,-1349,21,23,.83),(1999,-1312,16,20,.91),
  (1950,-1287,19,20,1.1),(1975,-1241,25,23,.85),(1920,-1224,21,24,1.1),
  (1940,-1190,24,24,.9),(1989,-1172,27,23,.93),(1900,-1177,22,19,.75),
  (1959,-1135,26,25,.70),(1967,-1109,22,21,.62))
ADJ=((1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,1,0),(0,-1,0))

def xy(i): return 96+i%32,-96+i//32

def decode(i,p):return parse_chunk(payload(p),*xy(i),**OPTS)

def survey(chunks):
    h=np.full((512,512),-1024,dtype=np.int16);m=np.full(h.shape,-1,dtype=np.int8)
    for i,p in chunks.items():
        x0,z0=i%32*16,i//32*16;v=decode(i,p)
        for (x,y,z),kind in v.items():
            if y>h[z+z0,x+x0]:
                h[z+z0,x+x0]=y;m[z+z0,x+x0]=MATS.index(kind[10:])
    return h,m

def fit(z,rows):
    for a,b in zip(rows,rows[1:]):
        if max(a[0],b[0])>=z>=min(a[0],b[0]):
            u=(z-a[0])/(b[0]-a[0]);return tuple(a[i]+u*(b[i]-a[i]) for i in range(1,6))

def shaping(h,m):
    j,i=np.indices(h.shape);X=i+X0;Z=j+Z0
    native=h!=-1024;edg=distance_transform_edt(native)
    legal=native&(edg>=5)&(i>8)&(i<502)&(j>8)&(j<502)
    cut=np.zeros(h.shape);nearest=np.full(h.shape,10.)
    bench=np.zeros(h.shape);depth=np.full(h.shape,100.)
    for row in range(512):
        z=row+Z0
        for spec in (TRUNK,BRANCH):
            f=fit(z,spec)
            if not f:continue
            x,wl,wr,d,t=f
            spread=np.where(X[row]<x,wl,wr)
            r=abs(X[row]-x)/spread;nearest[row]=np.minimum(nearest[row],r)
            trough=d*np.maximum(0.,1-r**1.35)
            cut[row]=np.maximum(cut[row],trough)
            # Enclosed higher benches on opposite bends, not symmetrical levees.
            side=np.sin((z+1280)/38.5+.75*(spec==BRANCH))
            steep=np.where(X[row]<x,max(0.,side),max(0.,-side))
            raise_bank=t*steep*np.maximum(0.,1-((r-1.25)/.48)**2)**1.4
            bench[row]=np.maximum(bench[row],raise_bank)
            # Elevation relative to channel bed, not absolute biome Y.
            ref=h[row,max(0,min(511,round(x)-X0))]
            if ref>-1024:
                depth[row]=np.minimum(depth[row],h[row]-(ref-d)+np.maximum(r-1.7,0)*20)
    twist=np.zeros(h.shape);grain=np.zeros(h.shape);organic=np.zeros(h.shape)
    for zz,x in zip(*np.nonzero(legal)):
        twist[zz,x]=(noise(int(X[zz,x]),int(Z[zz,x]),19)-.5)
        grain[zz,x]=(noise(int(X[zz,x]),int(Z[zz,x]),5)-.5)
    for x,z,rx,rz,weight in THICKETS:
        organic+=weight*np.exp(-1.7*((X-x-.22*(Z-z))/rx)**2-1.7*((Z-z)/rz)**2)
    change=np.rint(np.maximum(0.,bench+2*twist+grain)*(bench>.3)-
                  np.maximum(0.,cut+2.9*twist+1.1*grain)*(cut>.15)).astype(np.int16)
    change[~legal]=0;H=h+change
    # Slopes avoid fake flooded plains: sediment accumulates at the bottoms,
    # wet gravel on the low bars, fertile sheltered soil above the cut.
    dy,dx=np.gradient(np.where(native,H,161).astype(np.float32))
    lean=np.hypot(dx,dy);relative=depth+change
    cap=m.copy()
    treatment=legal&(nearest<2.3)
    cap[treatment&(relative<3.4)&(nearest<.55)&(lean<1.35)]=6
    cap[treatment&(relative<7.1)&(nearest<.94)&(cap!=6)]=1
    cap[treatment&(relative>2.5)&(relative<8.4)&(nearest<1.28)&(lean<1.32)&(grain>.04)]=7
    cap[treatment&(lean>1.28)&(relative>2.6)&(nearest>1.02)&(grain<.11)]=3
    cap[treatment&(nearest>1.12)&(nearest<1.66)&(bench>2.2)&(grain>.17)]=8
    soil=treatment&(relative>=3.2)&(relative<15.0)&(nearest>.84)&(lean<1.05)&(organic>.38)&(grain+twist*.36>-.11)
    cap[soil]=2
    return H,cap,soil,organic,nearest

def ecology(h,c,soil,patch,nearest):
    j,i=np.where(soil)
    coordinates=sorted(((int(x),int(z)) for x,z in zip(i,j)),key=lambda p:-float(patch[p[1],p[0]])*.36-prng(*p,53))
    ground={(int(x)+X0,int(z)+Z0):int(h[z,x]) for z,x in zip(*np.where(h!=-1024))}
    selected={};nearby=set();plants={}
    for i,j in coordinates:
        x,z=i+X0,j+Z0;y=ground[x,z]
        if nearest[j,i]<1.05:continue
        spacing=7+int(prng(x,z,121)*5)
        if any((x+a,z+b) in nearby for a in range(-spacing,spacing+1) for b in range(-spacing,spacing+1)
               if a*a+b*b<spacing*spacing):continue
        if any(abs(ground.get((x+a,z+b),-999)-y)>2 for a,b in ((-1,0),(1,0),(0,-1),(0,1),(-2,0),(2,0))):continue
        theta=prng(x,z,42);form='fork' if theta<.48 else ('tall' if theta<.84 else 'flag')
        broad=3+int(theta>.35 and theta<.61);high=7+int(prng(x,z,16)*5);bend=round(theta*5-2)
        def block(X,Y,Z,k,p):
            if (X,Z) not in ground or Y<=ground[X,Z] or X-X0<7 or X-X0>501:return
            if p>=plants.get((X,Y,Z),('',-1))[1]:plants[X,Y,Z]='minecraft:'+k,p
        tree(ground,(x,z,high,broad,bend,int(theta<.42),5 if high>8 else 4,form),block,set())
        selected[x,y+1,z]=form;nearby.add((x,z))
    rooted={p for p,(k,_) in plants.items() if k=='minecraft:spruce_log' and p[1]-1==ground[p[0],p[2]]}
    queue=deque(rooted);seen=set(rooted)
    while queue:
        px,py,pz=queue.popleft()
        for a,b,d in ADJ:
            n=px+a,py+b,pz+d
            if n in plants and n not in seen:seen.add(n);queue.append(n)
    need(all(p in seen for p in selected) and all(plants[p][0]!='minecraft:spruce_log' for p in plants.keys()-seen),
         'Riparian trees fail exact root connectivity')
    plants={p:plants[p][0] for p in seen}
    reeds=0
    for i,j in coordinates:
        x,z=i+X0,j+Z0;y=ground[x,z]
        # Small irregular groups along the old flood edge, not grid-scatter.
        r=nearest[j,i];chance=prng(x,z,13)
        if .85<r<1.38 and chance>.81 and (.15<noise(x,z,8)<.65) and (x,y+1,z) not in plants:
            plants[x,y+1,z]='minecraft:fern' if chance>.89 else 'minecraft:short_grass';reeds+=1
    return plants,selected,reeds

def build(original,parent,out,diagnostic=None):
    need((digest(original.read_bytes()),digest(parent.read_bytes()))==(OLD,PARENT),'Wrong exact Stormbent ancestry')
    with ZipFile(original) as old,ZipFile(parent) as base:
        raw=base.read(REGION);need(REGION not in old.namelist() and digest(raw)==ORIGINAL_REGION,'Target sector is not independent')
        chunks=records(raw);h,m=survey(chunks);H,c,soil,organic,r=shaping(h,m)
        plants,trees,reeds=ecology(H,c,soil,organic,r)
        grouped={}
        for (x,y,z),mat in plants.items():grouped.setdefault(x//16%32+32*(z//16%32),{})[x%16,y,z%16]=mat
        new=dict(chunks);stats=Counter();changed=0
        for i,packet in sorted(chunks.items()):
            old=decode(i,packet);v=old.copy();x0,z0=i%32*16,i//32*16
            for x in range(16):
                for z in range(16):
                    a,b=x+x0,z+z0;y0,y1=int(h[b,a]),int(H[b,a])
                    if y0==-1024:continue
                    if y1<y0:
                        for k in range(y1+1,y0+1):del v[x,k,z];stats['excavated']+=1
                    for k in range(y0+1,y1+1):
                        v[x,k,z]='minecraft:basalt' if k<y1-2 else 'minecraft:tuff';stats['raisedBankFill']+=1
                    mat='minecraft:'+MATS[c[b,a]]
                    if v[x,y1,z]!=mat:v[x,y1,z]=mat;stats['cap:'+MATS[c[b,a]]]+=1
            p=grouped.get(i,{})
            need(not p.keys()&v.keys(),'Plant placement overwrites exact new terrain')
            v.update(p)
            if v==old:continue
            N=chunk_nbt(*xy(i),v,persistent_spruce=True,wetland_plants=True)
            need(parse_chunk(N,*xy(i),**OPTS)==v,'Native floodplain readback differs')
            new[i]=encode(N);changed+=1
        blob=rebuild_region(raw,new);need(records(blob)==new,'Floodplain native region lookup differs')
        g=json.loads(base.read('geometry-receipt.json'));members=g['regions']
        net=stats['raisedBankFill']-stats['excavated']+len(plants)
        members[REGION]['sha256']=digest(blob);members[REGION]['dry_blocks']+=net;g['dry_blocks']+=net
        proof={'parent':PARENT,'region':REGION,'nativeColumnsSurveyed':int(np.count_nonzero(m>=0)),
               'nativePacketsChanged':changed,'deltas':dict(stats),'riparianTrees':dict(Counter(trees.values())),
               'smallUnderstoryAndReeds':reeds,'aboveGroundGrowthVoxels':len(plants),
               'cutColumns':int(np.count_nonzero(H<h)),'bankColumnsRaised':int(np.count_nonzero(H>h)),
               'deepestChannel':int(np.max(h-H)),'highestAdditionalBank':int(np.max(H-h)),
               'oldAuthoredPacketsInRegion':0,'liquidAdded':False,'runtimeEnabled':False,'visualApproval':False,'nativeClient':False}
        if diagnostic:
            np.savez_compressed(diagnostic,oldHeight=h,newHeight=H,oldMaterial=m,newMaterial=c,
                                treeRoots=np.asarray(list(trees.keys())))
        g['composition']['stormbentFloodplain']=proof
        with ZipFile(out,'x') as z:
            for name,row in sorted(members.items()):
                v=blob if name==REGION else base.read(name)
                need(digest(v)==row['sha256'],'Nonlocal region bytes differ')
                zip_item(z,name,v)
            zip_item(z,'geometry-receipt.json',json.dumps(g,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'Dry Stormbent native review only; water and runtime not installed.\n')
    return {**proof,'sha256':digest(out.read_bytes())}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','out'):p.add_argument(k,type=Path)
    p.add_argument('--diagnostic',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),indent=2))
