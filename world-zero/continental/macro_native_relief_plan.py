"""Hand-guided continent-scale native terrain relief and multiple accessible watersheds.
Uses actual source stances, signed reserve footprint and bounded C++ grid helper.
The output is a deterministic native voxel plan, not yet a Minecraft world.
"""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys,subprocess
import numpy as np
from scipy.ndimage import distance_transform_edt,uniform_filter,maximum_filter,minimum_filter,binary_dilation,label
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_surface_plan import BASE,MASK,NAMES,X0,Z0,SZ,EMPTY,bounds
from mid_corridor_landform_infill import h,need,D4,D8
from compose_early_nursery_world_review import CHANGED
GATES='2f4503eca3f3d32db4e194b913352e60b84d71926d6fe7039f0bbd191a27132d'
SURFACE='d041de9f93d0a95de81b6557bc89574a857a9ffbc605eecf8937e4c1dae86722'
PROTECTED='d48c70b2ae1f1e77ba83bdb2457aa14fbd7552fee0ce7b37119da23d117fc460'
# These are individually hand-guided geographic spines and drainage
# courses within each canonical realm, not unrelated per-chunk noise.
LAND={'articuno':{
 'ridge':(((-2370,-1440),(-2070,-1910),(-1730,-2380),(-1330,-2520),(-920,-2110),(-730,-1660)),240,45),
 'second':(((-2100,-790),(-1770,-1100),(-1390,-1540),(-1140,-1730)),160,24),
 'valley':(((-1660,-2400),(-1500,-1900),(-1290,-1460),(-1110,-980),(-720,-580)),115,18)},
 'zapdos':{'ridge':(((820,-1180),(1210,-1400),(1620,-1140),(1990,-890),(2310,-380)),220,28),
 'second':(((1180,-250),(1560,-410),(1990,-160),(2160,230)),140,16),
 'valley':(((920,-820),(1160,-420),(1420,-60),(1530,290),(1720,640)),145,15)},
 'moltres':{'ridge':(((-2260,1050),(-1860,1330),(-1490,1590),(-1060,1850),(-610,2070)),210,44),
 'second':(((-1680,680),(-1300,1010),(-880,1390),(-380,1790)),175,28),
 'valley':(((-1900,870),(-1550,1120),(-1240,1400),(-800,1760),(-310,2180)),135,19)}}
# Native stock full-cube IDs, 0 reserved for air in the bulk writer.
PALETTE=('air','stone','andesite','tuff','snow_block','packed_ice','blue_ice','calcite','moss_block','clay','polished_tuff','basalt','blackstone','smooth_basalt','terracotta','cobblestone')
C={m:i for i,m in enumerate(PALETTE)}
def line_distance(X,Z,points):
    result=np.full((Z.shape[0],X.shape[1]),np.inf,np.float32)
    for (a,b),(c,d) in zip(points,points[1:]):
        dx,dz=c-a,d-b;t=np.clip(((X-a)*dx+(Z-b)*dz)/(dx*dx+dz*dz),0,1)
        np.minimum(result,(X-a-t*dx)**2+(Z-b-t*dz)**2,out=result)
    return np.sqrt(result,out=result)
def relief(n,owner,top,foot,gateRows,helper,tmp):
    realm=NAMES[n-1];z0,z1,x0,x1=bounds(owner,n);o=top[z0:z1,x0:x1];old=o!=EMPTY;f=(foot[z0:z1,x0:x1]==n).copy();Z,X=np.ogrid[z0+Z0:z1+Z0,x0+X0:x1+X0];X=X.astype(np.float32);Z=Z.astype(np.float32);H,W=f.shape
    nurseryExcluded=0
    for name,indices in CHANGED.items():
        rx,rz=map(int,name[9:-4].split('.'))
        for idx in indices:
            cx,cz=rx*32+idx%32,rz*32+idx//32;xx,zz=cx*16-X0-x0,cz*16-Z0-z0
            if xx+16<=0 or zz+16<=0 or xx>=W or zz>=H:continue
            v=f[max(0,zz):min(H,zz+16),max(0,xx):min(W,xx+16)];nurseryExcluded+=int(v.sum());v[:]=False
    seed=np.zeros((H,W),np.uint8);pin=np.full((H,W),EMPTY,np.int16);gates=[]
    for row in gateRows:
        verts=set(map(tuple,row['oldGateVertices']));actual=set();cells=[];k=len(gates)+1;candidates={}
        for X1,Z1,Y in row['newGateCells']:
            x,z=X1-X0-x0,Z1-Z0-z0
            if not(0<=x<W and 0<=z<H and f[z,x]):continue
            neighbors=[]
            for dx,dz in D4:
                xx,zz=x+dx,z+dz
                if 0<=xx<W and 0<=zz<H and old[zz,xx]:
                    q=X1+dx,int(o[zz,xx])+1,Z1+dz;need(q in verts,'actual old gate neighbor outside monotone chain');need(abs(q[1]-1-Y)<=1,'gate height no longer compatible');neighbors.append(q)
            if not neighbors:continue
            heights=[q[1]-1 for q in neighbors];candidates[x,z]=(max(heights)-1,min(heights)+1,neighbors)
        # Native old gate support intervals, not fixed mean at diagonal
        # vertices. Solve integer Manhattan Lipschitz elevation; if an
        # unavoidable conflicting cell exists, keep it a closed ridge.
        dropped=[]
        while candidates:
            values={p:max(candidates[q][0]-abs(p[0]-q[0])-abs(p[1]-q[1]) for q in candidates) for p in candidates}
            bad=[p for p in candidates if values[p]>candidates[p][1]]
            if not bad:break
            p=max(bad,key=lambda p:(values[p]-candidates[p][1],p));dropped.append((p[0]+x0+X0,p[1]+z0+Z0));del candidates[p]
        for (x,z),Y in values.items() if candidates else ():
            need(not seed[z,x],'same macro gate cell selected twice');seed[z,x]=k;pin[z,x]=Y;actual.update(candidates[x,z][2]);cells.append((x+x0+X0,z+z0+Z0,Y))
        if not cells:continue
        need(len(cells)>=10,'macro gate lost most actual frontage');gates.append({'id':k,'anchor':row['anchor'],'center':row['center'],'oldVertices':sorted(actual),'newCells':sorted(cells),'closedIncompatibleNewGateCells':dropped,'actualOldArchiveDistanceRange':row['archiveDistanceRange']})
    L,components=label(f);ids=set(map(int,L[seed>0]));need(0 not in ids,'gate outside native footprint');keep=np.zeros(components+1,bool);keep[list(ids)]=True;before=int(f.sum());f&=keep[L];excluded=before-int(f.sum());need(f.sum()>2000000,'macro terrain too small after reachable footprint selection')
    # Nearest actual existing elevation, smoothed at the scale of
    # weathered landforms to avoid mirroring old individual block spikes.
    d,ind=distance_transform_edt(~old,return_indices=True);near=o[ind[0],ind[1]].astype(np.float32);del ind
    smooth=uniform_filter(near,size=73,mode='nearest');anchor=.28*near*np.exp(-d/45)+smooth*(1-.28*np.exp(-d/45));del near,smooth
    v=LAND[realm];rd=line_distance(X,Z,v['ridge'][0]);r2=line_distance(X,Z,v['second'][0]);vd=line_distance(X,Z,v['valley'][0])
    ridge=v['ridge'][2]*np.exp(-(rd/v['ridge'][1])**2)+v['second'][2]*np.exp(-(r2/v['second'][1])**2);valley=v['valley'][2]*np.exp(-(vd/v['valley'][1])**2)
    fade=np.minimum(1,d/95);texture=5*np.sin(X/98+Z/145)+3*np.cos(Z/84-X/128)+1.8*np.sin((X-Z)/35)
    natural=np.rint(anchor+(ridge-valley+texture)*fade).clip(5,215).astype(np.int16);natural[~f]=EMPTY
    weight=np.rint(np.minimum(12,ridge/5+3*(1-np.exp(-(vd/160)**2)))).astype(np.uint8)
    stem=str(tmp/realm)
    def write(name,v,kind):np.ascontiguousarray(v,dtype=kind).tofile(stem+'.'+name)
    write('foot',f,np.uint8);write('seed',seed,np.uint8);write('height',natural,'<i2');write('weight',weight,np.uint8)
    subprocess.run([str(helper),'assign',str(H),str(W),stem],check=True)
    basin=np.fromfile(stem+'.basin',dtype=np.uint8).reshape(H,W);need(np.all(basin[f]>0),'macro retained component has no actual gate')
    # Natural watershed separators have an organic broad footprint
    # following the weighted basin division. Crest is not a short-cut.
    boundary=np.zeros_like(f)
    for dx,dz in D4:
        shifted=np.roll(np.roll(basin,dz,axis=0),dx,axis=1);boundary|=f&(shifted>0)&(shifted!=basin)
    divide=binary_dilation(boundary,iterations=2)&f
    oldSeam=f&maximum_filter(old,size=3,mode='constant');outer=f&~minimum_filter(old|f,size=3,mode='constant')
    barrier=divide|oldSeam|outer
    oldCardinal=binary_dilation(old);gateNear=binary_dilation(seed>0,iterations=2)
    # Diagonal old-to-new teeth with no cardinal old neighbor must not
    # obstruct the actual gateway. Other old contact cells stay high.
    barrier[gateNear&oldSeam&~oldCardinal&~divide&~outer]=False;barrier[seed>0]=False
    write('barrier',barrier,np.uint8);write('pin',pin,'<i2')
    subprocess.run([str(helper),'grade',str(H),str(W),stem],check=True)
    graded=np.fromfile(stem+'.graded',dtype='<i2').reshape(H,W);reachable=np.fromfile(stem+'.reachable',dtype=np.uint8).reshape(H,W).astype(bool)
    need(np.all(reachable[seed>0]),'macro gate inaccessible after actual plan grade');need(np.count_nonzero(reachable)>np.count_nonzero(f)*.8,'too much macro ground inaccessible after watershed separation')
    barrier=f&~reachable
    # Crest cells next to reachable terrain/old land stand >=4 blocks
    # above both; all negative space receives actual deep solid root.
    nearby=maximum_filter(np.where(old,o,np.where(reachable,graded,EMPTY)),size=3,mode='constant',cval=EMPTY)
    final=np.where(reachable,graded,np.maximum(natural+4,nearby+4)).astype(np.int16);final[~f]=EMPTY;need(np.all(final[seed>0]==pin[seed>0]),'old macro gate height altered')
    support=np.where(old,o,np.where(f,final,300));low=minimum_filter(support,size=3,mode='constant',cval=300)
    bottom=np.minimum(final-10,low-6).astype(np.int16);bottom[~f]=EMPTY;need(np.min(bottom[f])>=-64 and np.max(final[f])<=318,'native macro vertical bounds')
    # Coherent broad geological layers. Adjacent caps are deliberately
    # grouped by valley, high ridge and large weathered mineral regions.
    phase=np.sin(X/87+Z/123)+.67*np.cos(Z/105-X/162)+.24*np.sin((X+Z)/43)
    if realm=='articuno':
        cap=np.where((final>115)&(phase>-.65)|(ridge>28),C['snow_block'],np.where((vd<11)&(d>28),C['packed_ice'],np.where(phase>.55,C['andesite'],C['tuff'])))
        cap=np.where((vd<5)&(d>30)&(phase>.84),C['blue_ice'],cap);sub=np.where(vd<20,C['packed_ice'],np.where(phase>.15,C['andesite'],C['tuff']));core=np.full(H*W,C['stone'],np.uint8).reshape(H,W)
    elif realm=='zapdos':
        cap=np.where((vd<11)&(d>24),C['clay'],np.where((valley>7)|(phase>.02)&(ridge<24),C['moss_block'],np.where(ridge>21,C['andesite'],C['tuff'])))
        sub=np.where(vd<32,C['clay'],np.where(phase>0,C['tuff'],C['andesite']));core=np.full((H,W),C['stone'],np.uint8)
    else:
        cap=np.where(vd<10,C['smooth_basalt'],np.where(ridge>23,C['blackstone'],np.where(phase>.48,C['basalt'],np.where(phase<-.6,C['tuff'],C['terracotta']))));sub=np.where(ridge>20,C['blackstone'],np.where(phase>-.3,C['basalt'],C['tuff']));core=np.where(phase>.4,C['stone'],C['basalt']).astype(np.uint8)
    cap=cap.astype(np.uint8);sub=sub.astype(np.uint8);cap[~f]=sub[~f]=core[~f]=0
    # Candidate-selected actual macro exploration marker (not spawn):
    # derive a reachable interior cell 45-70 blocks from every gate.
    for gate in gates:
        gx,gz=gate['center'];a=gx-X0-x0;b=gz-Z0-z0;k=gate['id'];cc=np.zeros((H,W),bool)
        sl=(slice(max(0,b-75),min(H,b+76)),slice(max(0,a-75),min(W,a+76)));zz,xx=np.ogrid[sl[0],sl[1]];dd=(xx-a)**2+(zz-b)**2
        local=reachable[sl]&(basin[sl]==k)&(dd>=45**2)&(dd<=75**2)
        if np.any(local):
            p=np.argwhere(local);yy,xx=p[len(p)//2];yy+=sl[0].start;xx+=sl[1].start;gate['newExplorationFeet']=(int(xx+x0+X0),int(final[yy,xx])+1,int(yy+z0+Z0))
    data={'foot':f,'height':final,'bottom':bottom,'basin':basin,'reachable':reachable,'cap':cap,'sub':sub,'core':core,'seed':seed,'offset':np.array([x0+X0,z0+Z0],np.int32)}
    receipt={'realm':realm,'newTerrainColumns':int(f.sum()),'prospectiveReachableColumns':int(reachable.sum()),'excludedUngatedNewComponents':excluded,'excludedExactNurseryPacketColumns':nurseryExcluded,'nativeGateBandCount':len(gates),'gates':gates,'heightSpan':[int(final[f].min()),int(final[f].max())],'bottomRange':[int(bottom[f].min()),int(bottom[f].max())],'ridgeColumnCount':int(barrier.sum()),'nativeVolumeProspective':int(np.sum((final[f]-bottom[f]+1).astype(np.int64))),'oldNativeColumnsRewritten':0}
    return data,receipt

def plan(surface,gates,guards,out):
    need((h(surface.read_bytes()),h(gates.read_bytes()),h(guards.read_bytes()))==(SURFACE,GATES,PROTECTED),'wrong exact native footprint/gate/guard source')
    d=np.load(surface);owner,top,foot=(d[k] for k in ('owner','top','foot'));G=json.loads(gates.read_bytes());need(G['base']==BASE,'gate base mismatch');out.mkdir()
    result={'schema':'origins/macro-native-relief-plan/1','base':BASE,'surface':SURFACE,'frontages':GATES,'protectedColumns':PROTECTED,'realms':{},'nativeEncoded':False,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False}
    with TemporaryDirectory(prefix='macro-native-grid-') as work:
        tmp=Path(work);helper=tmp/'macro-grid';source=Path(__file__).with_name('MacroTerrainGrid.cpp');subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(source),'-o',str(helper)],check=True)
        for k,r in enumerate(NAMES,1):
            data,receipt=relief(k,owner,top,foot,G['realms'][r],helper,tmp);p=out/(r+'.npz');np.savez_compressed(p,**data);receipt['nativeReliefData']=h(p.read_bytes());result['realms'][r]=receipt;print(r,receipt['newTerrainColumns'],receipt['prospectiveReachableColumns'],receipt['nativeVolumeProspective'],flush=True,file=sys.stderr)
    (out/'Macro-Relief-Plan.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('surface','gates','guards','out'):p.add_argument(k,type=Path)
    print(json.dumps(plan(**vars(p.parse_args())),sort_keys=True,indent=2))
