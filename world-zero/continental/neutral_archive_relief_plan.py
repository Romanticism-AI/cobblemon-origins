"""Explicit separate OFF neutral Archive basin polygon, outside all signed realm masks.
Three natural land compartments around existing native center spokes.
No automatic realm-mask or Stage33 authority transfer.
"""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys,subprocess
import numpy as np
from scipy.ndimage import distance_transform_edt,uniform_filter,maximum_filter,minimum_filter,binary_dilation,label
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_surface_plan import X0,Z0,SZ,EMPTY
from macro_native_relief_plan import C,PALETTE,PROTECTED,SURFACE
from mid_corridor_landform_infill import h,need,D4
GATES='75a2980e76167ed75257e05444f08e389999588a1654f604bb887eae0989462d'
BASE='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39'
BOUNDS=(-650,400,-620,560)
POLYGON=((-520,-500),(-270,-560),(-30,-445),(115,-300),(260,-210),(345,-65),(310,155),(210,345),(30,500),(-240,480),(-470,345),(-580,110),(-595,-210))
def plan(surface,macroRaw,macroTop,guards,gates,out):
    need((h(surface.read_bytes()),h(guards.read_bytes()),h(gates.read_bytes()))==(SURFACE,PROTECTED,GATES),'wrong exact neutral scope input');proof=json.loads(macroRaw.read_bytes());need(proof['archive']==BASE and h(macroTop.read_bytes())==proof['actualNativeAddedTopRaster'],'wrong exact independently decoded V2 macro source')
    s=np.load(surface);a=np.load(macroTop);owner=s['owner'];baseOld=s['top'];macro=a['height'];composite=np.where(macro!=EMPTY,macro,baseOld);x0,x1,z0,z1=BOUNDS;sl=(slice(z0-Z0,z1-Z0),slice(x0-X0,x1-X0));oldTop=composite[sl];old=oldTop!=EMPTY;legacy=baseOld[sl];O=owner[sl];height,width=old.shape;Z,X=np.ogrid[z0:z1,x0:x1];X=X.astype(np.float32);Z=Z.astype(np.float32)
    p=np.zeros(old.shape,bool)
    for (a,b),(c,d) in zip(POLYGON,POLYGON[1:]+POLYGON[:1]):
        if b!=d:p^=((b>Z)!=(d>Z))&(X<a+(c-a)*(Z-b)/(d-b))
    p=uniform_filter(p.astype(np.float32),size=41)>(.5+.08*np.sin(X/90+Z/115)+.07*np.cos(Z/100-X/130));f=p&(O==0)&~old
    for x,z in json.loads(guards.read_bytes())['columns']:
        if x0<=x<x1 and z0<=z<z1:f[z-z0,x-x0]=False
    L,n=label(f);counts=np.bincount(L.ravel());keep=counts>=5000;keep[0]=False;f=keep[L];L,n=label(f);need(n==3 and int(f.sum())==434732,'neutral footprint actual component census differs');need(not np.any(f&(O!=0)),'neutral polygon overlaps signed realm')
    seed=np.zeros_like(L,dtype=np.uint8);pin=np.full_like(oldTop,EMPTY,dtype=np.int16);frontages=[]
    G=json.loads(gates.read_bytes())['gates']
    for row in G:
        k=row['component'];verts=set(map(tuple,row['oldGateVertices']));candidates={};actual=set();cells=[]
        for X1,Z1,Y in row['newGateCells']:
            x,z=X1-x0,Z1-z0;need(L[z,x]==k,'neutral exact old gate not in intended full component');neighbors=[]
            for dx,dz in D4:
                xx,zz=x+dx,z+dz
                if 0<=xx<width and 0<=zz<height and old[zz,xx]:
                    q=X1+dx,int(oldTop[zz,xx])+1,Z1+dz;need(q in verts and legacy[zz,xx]!=EMPTY,'neutral gate touches unintended macro/old stance');neighbors.append(q)
            heights=[v[1]-1 for v in neighbors];need(heights and max(heights)-min(heights)<=2,'neutral gate old support range mismatch');candidates[x,z]=(max(heights)-1,min(heights)+1,neighbors)
        dropped=[]
        while candidates:
            values={p:max(candidates[q][0]-abs(p[0]-q[0])-abs(p[1]-q[1]) for q in candidates) for p in candidates};bad=[p for p in candidates if values[p]>candidates[p][1]]
            if not bad:break
            p=max(bad,key=lambda p:(values[p]-candidates[p][1],p));dropped.append((p[0]+x0,p[1]+z0));del candidates[p]
        for (x,z),Y in values.items() if candidates else ():
            seed[z,x]=k;pin[z,x]=Y;actual.update(candidates[x,z][2]);cells.append((x+x0,z+z0,Y))
        need(len(cells)>30,'neutral old gate frontage too narrow');frontages.append({'id':k,'oldVertices':sorted(actual),'newCells':sorted(cells),'closedIncompatibleNewGateCells':dropped,'center':row['center'],'actualArchiveDistanceRange':row['archiveDistanceRange']})
    dist,ind=distance_transform_edt(~old,return_indices=True);near=oldTop[ind[0],ind[1]].astype(np.float32);smooth=uniform_filter(near,size=51,mode='nearest');natural=smooth+.22*(near-smooth)*np.exp(-dist/55);del near,smooth,ind
    # Contested central crown, three shallow watershed bowls, and
    # weathered natural ridge shoulders between realm landmasses.
    mound=19*np.exp(-((X+120)/118)**2-((Z+105)/145)**2)
    hollows=9*np.exp(-((X+360)/170)**2-((Z+20)/185)**2)+12*np.exp(-((X-65)/140)**2-((Z-190)/160)**2)+8*np.exp(-((X-15)/130)**2-((Z+235)/115)**2)
    grade=4*np.sin(X/75+Z/100)+3*np.cos(Z/68-X/115);natural=np.rint(natural+(mound-hollows+grade)*np.minimum(1,dist/55)).clip(35,145).astype(np.int16);natural[~f]=EMPTY
    oldSeam=f&maximum_filter(old,size=3);outer=f&~minimum_filter(old|f,size=3);barrier=oldSeam|outer;nearGate=binary_dilation(seed>0,iterations=2);barrier[nearGate&oldSeam&~binary_dilation(old)&~outer]=False;barrier[seed>0]=False
    with TemporaryDirectory(prefix='neutral-archive-grid-') as tmp:
        stem=str(Path(tmp)/'neutral');helper=Path(tmp)/'grid';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(Path(__file__).with_name('MacroTerrainGrid.cpp')),'-o',str(helper)],check=True)
        for suffix,v,dtype in (('foot',f,np.uint8),('seed',seed,np.uint8),('height',natural,'<i2'),('basin',L.astype(np.uint8),np.uint8),('barrier',barrier,np.uint8),('pin',pin,'<i2')):np.ascontiguousarray(v,dtype=dtype).tofile(stem+'.'+suffix)
        subprocess.run([str(helper),'grade',str(height),str(width),stem],check=True);H=np.fromfile(stem+'.graded',dtype='<i2').reshape(old.shape);reach=np.fromfile(stem+'.reachable',np.uint8).reshape(old.shape).astype(bool)
    need(np.all(reach[seed>0]) and reach.sum()>f.sum()*.85,'neutral accessible component grade failed')
    nearby=maximum_filter(np.where(old,oldTop,np.where(reach,H,EMPTY)),size=3,mode='constant',cval=EMPTY);H=np.where(reach,H,np.maximum(natural+4,nearby+4)).astype(np.int16);H[~f]=EMPTY;bottom=np.minimum(H-10,minimum_filter(np.where(old,oldTop,np.where(f,H,300)),size=3,mode='constant',cval=300)-6).astype(np.int16);bottom[~f]=EMPTY
    phase=np.sin(X/70+Z/95)+.63*np.cos(Z/66-X/119)+.25*np.sin((X-Z)/25);cap=np.where((mound>13)&(phase>.35),C['calcite'],np.where((hollows>8)&(phase>-.1),C['moss_block'],np.where(phase>.42,C['andesite'],np.where(phase<-.54,C['stone'],C['tuff'])))).astype(np.uint8);sub=np.where(phase>0,C['andesite'],C['tuff']).astype(np.uint8);core=np.full(old.shape,C['stone'],np.uint8);cap[~f]=sub[~f]=core[~f]=0
    for gate in frontages:
        k=gate['id'];gx,gz=gate['center'];dd=(X-gx)**2+(Z-gz)**2;options=np.argwhere(reach&(L==k)&(dd>=40**2)&(dd<=75**2));need(len(options),'neutral gate route marker inaccessible');idx=options[len(options)//2];z,x=map(int,idx);gate['newExplorationFeet']=(x+x0,int(H[z,x])+1,z+z0)
    out.mkdir();file=out/'neutral.npz';np.savez_compressed(file,foot=f,height=H,bottom=bottom,cap=cap,sub=sub,core=core,reachable=reach,basin=L.astype(np.uint8),seed=seed,offset=np.array([x0,z0],np.int32));contacts={str(k):int((binary_dilation(f)&old&(O==k)).sum()) for k in (1,2,3)}
    result={'schema':'origins/neutral-archive-relief-plan/1','base':BASE,'legacySurface':SURFACE,'macroNativeTop':proof['actualNativeAddedTopRaster'],'protectedColumns':PROTECTED,'gateManifest':GATES,'explicitNeutralPolygon':POLYGON,'signedRealmOverlapColumns':0,'newTerrainColumns':int(f.sum()),'prospectiveReachableColumns':int(reach.sum()),'nativeVoxelVolumeProspective':int((H[f]-bottom[f]+1).astype(np.int64).sum()),'nativeExistingRealmNeighborColumns':contacts,'landComponents':3,'gates':frontages,'nativeReliefData':h(file.read_bytes()),'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False,'nativeEncoded':False};(out/'Neutral-Archive-Relief-Plan.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');return result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('surface','macroRaw','macroTop','guards','gates','out'):p.add_argument(k,type=Path)
    print(json.dumps(plan(**vars(p.parse_args())),sort_keys=True,indent=2))
