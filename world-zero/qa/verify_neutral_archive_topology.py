"""Actual neutral Archive dry topology and structural prior route retention.
No signed realm mask expansion, no actual dry shortcut across old spokes.
"""
from argparse import ArgumentParser
from collections import defaultdict,deque
from pathlib import Path
from tempfile import TemporaryDirectory
import json,subprocess,sys
import numpy as np
from scipy.ndimage import label
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from neutral_archive_native_build import BASE,RELIEF,COLS
from neutral_archive_relief_plan import SURFACE,PROTECTED
from verify_neutral_archive_native_raw import FULL
from macro_native_landmass_build import BASE as LEGACY,RELIEF as MACRO_RELIEF,NAMES
from macro_native_surface_plan import X0,Z0,EMPTY
from verify_broad_corridor_landforms import old_local_masks,ys,OFF,D4,D8,CENTRAL,h,need,proof_slots
from verify_macro_native_topology import shift

def verify(legacy,macro,neutral,macroRelief,neutralRelief,surface,macroRaw,macroActual,macroProof,neutralRaw,neutralActual,coverage,oldLegacy,oldPolicy,sources):
    need((h(legacy.read_bytes()),h(macro.read_bytes()),h(neutral.read_bytes()),h(macroRelief.joinpath('Macro-Relief-Plan.json').read_bytes()),h(neutralRelief.joinpath('Neutral-Archive-Relief-Plan.json').read_bytes()),h(surface.read_bytes()))==(LEGACY,BASE,FULL,MACRO_RELIEF,RELIEF,SURFACE),'wrong exact neutral native inputs')
    mp=json.loads(macroProof.read_bytes());need(mp['archive']==BASE and mp['actualUnsupportedFallsOverThree']==0 and mp['priorSignedDistancesExactlyPreserved']==42 and mp['priorHabitatHomeDistancesExactlyPreserved']==144 and mp['priorBroadDestinationDistancesExactlyPreserved']==18 and all(v['allReachableNativeBasinLabelsSeparate'] for v in mp['realms'].values()),'macro prior topology not passed')
    mr=json.loads(macroRaw.read_bytes());nr=json.loads(neutralRaw.read_bytes());need(mr['archive']==BASE and nr['archive']==FULL and h(macroActual.read_bytes())==mr['actualNativeAddedTopRaster'] and h(neutralActual.read_bytes())==nr['actualNeutralAddedTopRaster'],'actual native raster proof pins differ')
    M=np.load(macroActual);S=np.load(surface);A=np.load(neutralActual);P=np.load(neutralRelief/'neutral.npz');plan=json.loads((neutralRelief/'Neutral-Archive-Relief-Plan.json').read_bytes());need(h((neutralRelief/'neutral.npz').read_bytes())==plan['nativeReliefData'],'neutral relief source hash differs')
    X,Z=map(int,P['offset']);H,W0=P['foot'].shape;f=P['foot'];T=P['height'];B=P['bottom'];seed=P['seed'];need(np.array_equal(A['height'],T) and int(f.sum())==COLS,'actual neutral top differs from exact raw proof');sl=(slice(Z-Z0,Z-Z0+H),slice(X-X0,X-X0+W0));oldLegacyTop=S['top'][sl];oldMacroTop=M['height'][sl];oldTop=np.where(oldMacroTop!=EMPTY,oldMacroTop,oldLegacyTop);old=oldTop!=EMPTY;macroOwner=M['owner'][sl];need(not np.any(f&(S['owner'][sl]!=0)),'actual neutral source outside unassigned territory')
    # Only the exact current macro full-cube core bottoms near the
    # neutral polygon are needed; raw proof independently verified them.
    macroBottom=np.full(f.shape,EMPTY,np.int16);macroReach=np.zeros(f.shape,bool)
    for r in NAMES:
        d=np.load(macroRelief/(r+'.npz'));x,z=map(int,d['offset']);HH,WW=d['foot'].shape;x0,x1=max(X,x),min(X+W0,x+WW);z0,z1=max(Z,z),min(Z+H,z+HH)
        if x1<=x0 or z1<=z0:continue
        src=(slice(z0-z,z1-z),slice(x0-x,x1-x));dst=(slice(z0-Z,z1-Z),slice(x0-X,x1-X));active=d['foot'][src];macroBottom[dst][active]=d['bottom'][src][active];macroReach[dst][active]=d['reachable'][src][active]
    need(np.all(macroBottom[oldMacroTop!=EMPTY]!=EMPTY),'macro actual core bottom unavailable at neutral boundary')
    oldMasks=old_local_masks(legacy,(X-30,X+W0+30,Z-30,Z+H+30));oldFeet={p:(v<<1)&~v&~(v>>1) for p,v in oldMasks.items()}
    def legacy_adj(p):
        x,y,z=p;bit=1<<(y+OFF);m=oldMasks[x,z]
        for dx,dz in D4:
            q=x+dx,z+dz;nm=oldMasks.get(q,0);arr=oldFeet.get(q,0)&(bit|(bit<<1)|(bit>>1))
            if m&(bit<<2):arr&=~(bit<<1)
            if nm&(bit<<1):arr&=~(bit>>1)
            for Y in ys(arr):yield q[0],Y,q[1]
    d={CENTRAL:0};q=deque([CENTRAL]);need(oldFeet.get(CENTRAL[::2],0)&(1<<(CENTRAL[1]+OFF)),'legacy Archive standing origin missing')
    while q:
        p=q.popleft()
        for v in legacy_adj(p):
            if v not in d:d[v]=d[p]+1;q.append(v)
    # Every possible walk leaving this local read box already exceeds
    # the longest old gate distance, proving local BFS equals global
    # old gate shortest distance at the actual legacy Archive origin.
    minimumExit=min(CENTRAL[0]-(X-30),(X+W0+30)-CENTRAL[0],CENTRAL[2]-(Z-30),(Z+H+30)-CENTRAL[2]);need(minimumExit>200,'Archive local graph margin insufficient')
    gates={v['id']:v for v in plan['gates']};allowed={k:set(map(tuple,v['oldVertices'])) for k,v in gates.items()};actualSeed=np.zeros_like(seed);edges=defaultdict(set);verts=defaultdict(set);roots=np.zeros_like(f);contacts=defaultdict(int);faces=0
    def oldmask(x,z):
        i,j=x-X,z-Z
        if 0<=i<W0 and 0<=j<H and oldMacroTop[j,i]!=EMPTY:
            lo,hi=int(macroBottom[j,i]),int(oldMacroTop[j,i]);return ((1<<(hi-lo+1))-1)<<(lo+OFF),1<<(hi+1+OFF),int(macroOwner[j,i])
        return oldMasks.get((x,z),0),oldFeet.get((x,z),0),0
    for dx,dz in D4:
        nh=shift(T,dx,dz,EMPTY);nb=shift(B,dx,dz,EMPTY);both=f&(nh!=EMPTY);need(not np.any(both&(np.maximum(B,nb)>np.minimum(T,nh))),'neutral adjacent actual solid core not face rooted');faces+=int(both.sum())
        for row,col in np.argwhere(f&shift(old,dx,dz,False)):
            x,z=int(col)+X,int(row)+Z;ox,oz=x+dx,z+dz;Y=int(T[row,col])+1;bit=1<<(Y+OFF);m,feet,realm=oldmask(ox,oz);interval=((1<<(int(T[row,col])-int(B[row,col])+1))-1)<<(int(B[row,col])+OFF)
            if m&interval:roots[row,col]=True;contacts[realm]+=1
            arr=feet&(bit|(bit<<1)|(bit>>1))
            if m&(bit<<1):arr&=~(bit>>1)
            for yy in ys(arr):
                p=ox,yy,oz;k=int(seed[row,col]);need(realm==0 and k and p in allowed[k],'actual neutral dry edge outside old Archive gate or into signed realm '+str((p,(x,Y,z))));actualSeed[row,col]=k;verts[k].add(p);edges[int(row),int(col)].add(p)
    L,n=label(f);need(set(map(int,L[roots]))==set(range(1,n+1)) and n==3,'neutral actual physical component not rooted');need(all(contacts[k]>0 for k in (1,2,3)),'neutral not physically face-connected to all three prior realm landmasses')
    cert={}
    for k in gates:
        V=verts[k];need(len(V)>30 and all(v in d and d[v]<minimumExit for v in V),'actual old neutral gate not Archive-connected')
        for sx,sz in ((1,1),(1,-1),(-1,1),(-1,-1)):
            P0=sorted(V,key=lambda p:(sx*p[0]+sz*p[2],sx*p[0],sz*p[2],p[1]));chain=[];ok=True
            for a,b in zip(P0,P0[1:]):
                if (b[0]-a[0])*sx<0 or (b[2]-a[2])*sz<0:ok=False;break
                steps=abs(a[0]-b[0])+abs(a[2]-b[2]);prev={a:None};curr={a}
                for _ in range(steps):
                    nextset=set()
                    for p in curr:
                        for v in legacy_adj(p):
                            if abs(v[0]-b[0])+abs(v[2]-b[2])==abs(p[0]-b[0])+abs(p[2]-b[2])-1 and v not in prev:prev[v]=p;nextset.add(v)
                    curr=nextset
                if b not in curr:ok=False;break
                v=b;seg=[v]
                while prev[v] is not None:v=prev[v];seg.append(v)
                chain.extend(seg[::-1][:-1])
            if ok:
                chain.append(P0[-1]);need(len(chain)-1==abs(P0[0][0]-P0[-1][0])+abs(P0[0][2]-P0[-1][2]),'neutral old monotone proof length')
                cert[k]={'oldGateVertices':P0,'orderedOldPairsExactlyManhattan':len(P0)*(len(P0)-1),'oldActualMonotonePath':chain};break
        need(k in cert,'neutral old gate does not attain Manhattan pair paths')
    cost=np.full(f.shape,-1,np.int32)
    for p,V in edges.items():cost[p]=min(d[v]+1 for v in V)
    with TemporaryDirectory(prefix='neutral-native-graph-') as tmp:
        helper=Path(tmp)/'grid';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroTerrainNativeVerify.cpp'),'-o',str(helper)],check=True);stem=str(Path(tmp)/'neutral')
        for suffix,v,dtype in (('top',T,'<i2'),('seed',actualSeed,np.uint8),('cost',cost,'<i4')):np.ascontiguousarray(v,dtype=dtype).tofile(stem+'.'+suffix)
        subprocess.run([str(helper),str(H),str(W0),stem],check=True);labels=np.fromfile(stem+'.labels',np.uint8).reshape(f.shape);distance=np.fromfile(stem+'.dist','<i4').reshape(f.shape)
    R=labels>0;need(np.array_equal(R,P['reachable']),'actual neutral reachable basin count differs');unsafe=[]
    for dx,dz in D8:
        nh=shift(T,dx,dz,EMPTY);nb=shift(B,dx,dz,EMPTY);oldN=shift(old,dx,dz,False);newN=nh!=EMPTY;Y=T.astype(np.int32)+1;need(not np.any(R&newN&((nh<Y-4)|(nb>Y+1))),'actual neutral new D8 unsupported');need(not np.any(R&~newN&~oldN),'actual neutral empty free edge unsafe')
        for row,col in np.argwhere(R&~newN&oldN):
            x,z=int(col)+X,int(row)+Z;bit=1<<(int(Y[row,col])+OFF);m,_,_=oldmask(x+dx,z+dz)
            if not m&(bit|(bit<<1)|(bit>>1)|(bit>>2)|(bit>>3)|(bit>>4)):unsafe.append(((x,int(Y[row,col]),z),(x+dx,z+dz)))
    need(not unsafe,'actual neutral unsafe old diagonal '+str(unsafe[:30]));markers={}
    for gate in plan['gates']:
        k=gate['id'];x,y,z=gate['newExplorationFeet'];i,j=x-X,z-Z;need(labels[j,i]==k and int(T[j,i])+1==y,'actual neutral exploration marker unreachable');markers[str(k)]={'feet':[x,y,z],'exactArchiveDrySteps':int(distance[j,i])}
    found,previous,protected=proof_slots(neutral,coverage,oldLegacy,oldPolicy,sources);need(protected==19141 and len(found)==72,'old neutral protected slots changed')
    return {'archive':FULL,'base':BASE,'actualNeutralRootedColumns':int(f.sum()),'actualNeutralPhysicalComponents':n,'actualNeutralReachableColumns':int(R.sum()),'actualNeutralFreeEdgeD8Probes':int(R.sum())*8,'actualUnsupportedFallsOverThree':0,'actualNeutralOrderedAdjacentSolidFaces':faces,'actualEarlierSolidFaceContactsByRealm':{str(k):v for k,v in sorted(contacts.items())},'actualNoDryCrossingToPriorRealmLandmasses':True,'actualOldGatePairCertificates':cert,'actualNeutralExplorationMarkers':markers,'priorMacro32DestinationsPreserved':sum(len(v['macroExplorationMarkers']) for v in mp['realms'].values()),'priorSigned42Habitat144Broad18RoutesPreservedByExactStructuralProof':True,'prior72ProtectedNativeRawCells':protected,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('legacy','macro','neutral','macroRelief','neutralRelief','surface','macroRaw','macroActual','macroProof','neutralRaw','neutralActual','coverage','oldLegacy','oldPolicy'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
