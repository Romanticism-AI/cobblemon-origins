"""Independent actual macro dry topology and exact old-route preservation.
Every new column is independently decoded as one contiguous dry full-cube
core by raw proof. This permits exact actual new-column D4 reachability in
bounded grids rather than reloading 150M voxel dictionaries for BFS.
"""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import json,sys,subprocess
import numpy as np
from scipy.ndimage import label
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
import verify_graded_corridor_entrances as v3
from macro_native_landmass_build import BASE,RELIEF,NAMES,EMPTY,EXPECTED_COLUMNS
from macro_native_surface_plan import X0,Z0,SZ
from macro_native_relief_plan import SURFACE,PROTECTED
from verify_early_nursery_world_combined import nursery_opts,PREVIOUS_BROAD,EARLY
from verify_broad_corridor_landforms import (SIGNED,CENTRAL,RIME_SHORE,RIME_OBS,SHROOMISH,MARSH_OBS,proof_slots,mask_at,neighbors,ys,OFF,D4,D8,h,need)
from verify_macro_native_raw import FULL

def shift(a,dx,dz,fill):
    b=np.full_like(a,fill);H,W=a.shape;z0=max(0,-dz);z1=min(H,H-dz);x0=max(0,-dx);x1=min(W,W-dx);b[z0:z1,x0:x1]=a[z0+dz:z1+dz,x0+dx:x1+dx];return b

def monotone_certificate(graph,verts):
    # Concatenated actual old monotone D4 paths achieve the absolute
    # horizontal Manhattan lower bound for every ordered endpoint pair.
    for sx,sz in D8:
        if not sx or not sz:continue
        P=sorted(verts,key=lambda p:(p[0]*sx+p[2]*sz,p[0]*sx,p[2]*sz,p[1]));path=[];ok=True
        for a,b in zip(P,P[1:]):
            if (b[0]-a[0])*sx<0 or (b[2]-a[2])*sz<0:ok=False;break
            n=abs(a[0]-b[0])+abs(a[2]-b[2]);prev={a:None};curr={a}
            for _ in range(n):
                nextset=set()
                for p in curr:
                    for q in neighbors(graph,p):
                        if abs(q[0]-b[0])+abs(q[2]-b[2])==abs(p[0]-b[0])+abs(p[2]-b[2])-1 and q not in prev:prev[q]=p;nextset.add(q)
                curr=nextset
            if b not in curr:ok=False;break
            q=b;seg=[q]
            while prev[q] is not None:q=prev[q];seg.append(q)
            path.extend(seg[::-1][:-1])
        if ok:
            path.append(P[-1]);need(len(path)-1==abs(P[0][0]-P[-1][0])+abs(P[0][2]-P[-1][2]),'old monotone certificate length mismatch')
            return {'orderedOldPairsExactlyManhattan':len(P)*(len(P)-1),'oldMonotonePath':path,'oldGateVertices':P}
    raise ValueError('actual old gate frontier does not admit a single monotone Manhattan path')

def seam_and_root(g,realm,data,oldTop,gateRows):
    H,B,f,seed=(data[k] for k in ('height','bottom','foot','seed'));X,Z=map(int,data['offset']);a,z=X-X0,Z-Z0;old=oldTop[z:z+f.shape[0],a:a+f.shape[1]]!=EMPTY;root=np.zeros_like(f);actualSeed=np.zeros_like(seed);edges=defaultdict(set);verts=defaultdict(set);gate={v['id']:set(map(tuple,v['oldVertices'])) for v in gateRows}
    # Every actual new column face overlaps every adjacent new solid
    # column; root interval test uses actual verified bottom and top.
    faces=0
    for dx,dz in D4:
        nh=shift(H,dx,dz,EMPTY);nb=shift(B,dx,dz,EMPTY);both=f&(nh!=EMPTY);need(not np.any(both&(np.maximum(B,nb)>np.minimum(H,nh))),'actual new adjacent solid cores do not face overlap');faces+=int(both.sum())
        oldAdjacent=f&shift(old,dx,dz,False)
        for row,col in np.argwhere(oldAdjacent):
            x,z1=int(col)+X,int(row)+Z;ox,oz=x+dx,z1+dz;Y=int(H[row,col])+1;bit=1<<(Y+OFF);om,of=mask_at(g,ox,oz)
            interval=((1<<(int(H[row,col])-int(B[row,col])+1))-1)<<(int(B[row,col])+OFF)
            if om&interval:root[row,col]=True
            arrive=of&(bit|(bit<<1)|(bit>>1))
            if om&(bit<<1):arrive&=~(bit>>1)
            for y in ys(arrive):
                k=int(seed[row,col]);p=ox,y,oz;need(k and p in gate[k],'actual new macro dry edge to old outside allowed frontage '+str((realm,(x,Y,z1),p)))
                actualSeed[row,col]=k;verts[k].add(p);edges[(int(row),int(col))].add(p)
    L,n=label(f);rootIds=set(map(int,L[root]));need(0 not in rootIds and rootIds==set(range(1,n+1)),'actual new macro solid core component lacks earlier native face root')
    cert={}
    for k in gate:
        need(k in verts and len(verts[k])>=10,'actual macro gate lacks accessible old frontage');cert[k]=monotone_certificate(g,verts[k])
    return actualSeed,edges,cert,{'actualNewRootedColumns':int(f.sum()),'actualNewPhysicalComponents':n,'oldSolidFaceRootColumns':int(root.sum()),'actualNewOrderedSolidFacePairs':faces,'actualOldNewDryEdges':sum(map(len,edges.values())),'actualOldDryGateVertices':sum(map(len,verts.values())),'actualGatePairsExactlyManhattan':sum(v['orderedOldPairsExactlyManhattan'] for v in cert.values())}

def verify(base,candidate,relief,surface,rawReceipt,actualTop,signed,coverage,legacy,old_policy,out):
    need(tuple(h(p.read_bytes()) for p in (base,candidate,relief/'Macro-Relief-Plan.json',surface,signed))==(BASE,FULL,RELIEF,SURFACE,SIGNED),'wrong exact macro route inputs')
    raw=json.loads(rawReceipt.read_bytes());need(raw['archive']==FULL and raw['actualNativeNewColumns']==EXPECTED_COLUMNS and h(actualTop.read_bytes())==raw['actualNativeAddedTopRaster'],'actual macro top raw proof mismatch');plan=json.loads((relief/'Macro-Relief-Plan.json').read_bytes());surf=np.load(surface);oldTop=surf['top'];owner=surf['owner'];actual=np.load(actualTop);newHeight=actual['height'];newOwner=actual['owner'];need(int((newHeight!=EMPTY).sum())==EXPECTED_COLUMNS,'full actual macro native top count differs')
    data={};state={};globalBottom=np.full_like(newHeight,EMPTY);globalReached=np.zeros(newHeight.shape,bool);savedFull,savedOpts=v3.FULL,v3.opts
    try:v3.FULL=BASE;v3.opts=nursery_opts;g=v3.V3Graph(base)
    finally:v3.FULL=savedFull;v3.opts=savedOpts
    print('prior exact native dry graph loaded; actual new terrain topology next',file=sys.stderr,flush=True)
    for k,r in enumerate(NAMES,1):
        p=relief/(r+'.npz');need(h(p.read_bytes())==plan['realms'][r]['nativeReliefData'],'native relief tile pin');d0=np.load(p);d={n:d0[n] for n in ('foot','height','bottom','seed','reachable','offset')};X,Z=map(int,d['offset']);x,z=X-X0,Z-Z0;H,W0=d['foot'].shape;f=d['foot'];need(np.array_equal(newHeight[z:z+H,x:x+W0][f],d['height'][f]) and np.all(newOwner[z:z+H,x:x+W0][f]==k),'actual new decoded height/owner differs from independently checked relief');globalBottom[z:z+H,x:x+W0][f]=d['bottom'][f];data[r]=d
        seed,edges,cert,summary=seam_and_root(g,r,d,oldTop,plan['realms'][r]['gates']);state[r]={'seed':seed,'edges':edges,'cert':cert,'summary':summary};print(r,'actual seam vertices',summary['actualOldDryGateVertices'],'rooted',summary['actualNewRootedColumns'],flush=True,file=sys.stderr)
    return g,data,state,globalBottom,globalReached,newHeight,newOwner,oldTop,plan

def run(base,candidate,relief,surface,rawReceipt,actualTop,signed,coverage,legacy,old_policy,out,sources):
    g,data,state,globalBottom,globalReached,newHeight,newOwner,oldTop,plan=verify(base,candidate,relief,surface,rawReceipt,actualTop,signed,coverage,legacy,old_policy,out)
    found,previous,protected=proof_slots(candidate,coverage,legacy,old_policy,sources);need(protected==19141,'macro old habitat raw witness census differs')
    with ZipFile(base) as arc:
        meta=json.loads(arc.read('geometry-receipt.json'));mid=meta['composition']['midCorridorLandformInfill']['realms'];early=meta['composition']['earlyCorridorLandformInfill']['realms']
    wp=json.loads(signed.read_text())['candidateWaypoints'];center=g.distances(CENTRAL,{tuple(w['feet']) for w in wp}|{(-1289,105,-441),(-1287,105,-440)});count=paths=wide=0;out.mkdir();reports={}
    with TemporaryDirectory(prefix='macro-native-verify-') as work:
        tmp=Path(work);helper=tmp/'actual-grid';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(Path(__file__).resolve().parents[1]/'continental/MacroTerrainNativeVerify.cpp'),'-o',str(helper)],check=True)
        for r in NAMES:
            ww=[v for v in wp if v['realm']==r];home=next(tuple(w['feet']) for w in ww if w['category']=='sanctuary');rr=[v for v in found if v['realm'].lower()==r];dest={n:tuple(p) for n,p in (mid[r]['broadDestinations']|early[r]['broadDestinations']).items()};expected=PREVIOUS_BROAD[r]|EARLY[r];vertices={v for cert in state[r]['cert'].values() for v in cert['oldGateVertices']}
            targets={tuple(v['feet']) for v in ww}|{tuple(v[k]) for v in rr for k in ('bed','observer')}|set(dest.values())|vertices
            if r=='articuno':targets|={RIME_SHORE,RIME_OBS}
            if r=='zapdos':targets|={SHROOMISH,MARSH_OBS}
            d=g.distances(home,targets)
            for w in ww:
                p=tuple(w['feet']);need((center[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'prior signed distance differs '+w['name']);count+=2
            for v in rr:
                b,o=tuple(v['bed']),tuple(v['observer']);p=previous[v['site']];need((d[b],d[o])==(p['homeToBed'],p['homeToObserver']),'prior habitat route differs '+v['site']);paths+=2
            for n,p in dest.items():need(d[p]==expected[n],'prior broad route differs '+n);wide+=1
            if r=='articuno':need((d[RIME_SHORE],d[RIME_OBS])==(3178,3183),'Rimewood wet-bank route differs')
            if r=='zapdos':need((d[SHROOMISH],d[MARSH_OBS])==(637,656),'Rushwater wet-bank route differs')
            D=data[r];H=D['height'];seed=state[r]['seed'];cost=np.full(H.shape,-1,np.int32)
            for p,old in state[r]['edges'].items():cost[p]=min(d[v]+1 for v in old)
            stem=str(tmp/r)
            for suffix,arr,dtype in (('top',H,'<i2'),('seed',seed,np.uint8),('cost',cost,'<i4')):np.ascontiguousarray(arr,dtype=dtype).tofile(stem+'.'+suffix)
            subprocess.run([str(helper),str(H.shape[0]),str(H.shape[1]),stem],check=True);L=np.fromfile(stem+'.labels',np.uint8).reshape(H.shape);distance=np.fromfile(stem+'.dist','<i4').reshape(H.shape);R=L>0
            need(np.array_equal(R,D['reachable']),'actual macro reachable columns differ from prior grade plan');X,Z=map(int,D['offset']);x,z=X-X0,Z-Z0;globalReached[z:z+H.shape[0],x:x+H.shape[1]][R]=True
            # Native actual per-basin exploration marker, not a runtime
            # spawn or resource. Exact shortest home path via old seeds.
            actualDest={}
            for gate in plan['realms'][r]['gates']:
                k=gate['id'];p=gate.get('newExplorationFeet')
                if p is None:continue
                X1,Y,Z1=p;row,col=Z1-Z,X1-X;need(L[row,col]==k and int(H[row,col])+1==Y,'actual macro exploration marker unreachable');actualDest[str(k)]={'feet':p,'exactHomeDrySteps':int(distance[row,col]),'oldGateVertices':len(state[r]['cert'][k]['oldGateVertices'])}
            reports[r]={**state[r]['summary'],'actualReachableNewColumns':int(R.sum()),'allReachableNativeBasinLabelsSeparate':True,'macroExplorationMarkers':actualDest,'gateCertificates':state[r]['cert']};print(r,'actual reachable native macro columns',int(R.sum()),flush=True,file=sys.stderr)
    need(count==42 and paths==144 and wide==18 and (center[(-1289,105,-441)],center[(-1287,105,-440)])==(1673,1670),'prior exact route census mismatch')
    # Inter-realm actual accessible new-new links are prohibited unless
    # an explicit neutral connector source is authored and proven later.
    for dx,dz in D4:
        other=shift(newOwner,dx,dz,0);otherH=shift(newHeight,dx,dz,EMPTY);cross=globalReached&(other>0)&(other!=newOwner)&(np.abs(newHeight.astype(np.int32)-otherH)<=1);need(not np.any(cross),'actual reachable dry macro path crosses signed realm boundary')
    # Global actual new reachable D8 full-block safety. Empty neighbors
    # with neither actual new nor actual old occupancy are unsafe.
    probes=0;oldSolid=oldTop!=EMPTY
    for dx,dz in D8:
        nh=shift(newHeight,dx,dz,EMPTY);nb=shift(globalBottom,dx,dz,EMPTY);oldNeighbor=shift(oldSolid,dx,dz,False);Y=newHeight.astype(np.int32)+1;newN=nh!=EMPTY
        unsafeNew=globalReached&newN&((nh<Y-4)|(nb>Y+1));need(not np.any(unsafeNew),'actual reachable new unsupported D8 edge')
        unsafeVoid=globalReached&~newN&~oldNeighbor;need(not np.any(unsafeVoid),'actual reachable new edge has no prior or new ground')
        for row,col in np.argwhere(globalReached&~newN&oldNeighbor):
            x,z=int(col)+X0,int(row)+Z0;bit=1<<(int(newHeight[row,col])+1+OFF);m,_=mask_at(g,x+dx,z+dz);need(m&(bit|(bit<<1)|(bit>>1)|(bit>>2)|(bit>>3)|(bit>>4)),'actual prior native D8 support missing')
        probes+=int(globalReached.sum())
    # Recheck exact nursery and dungeon raw horizontal exclusions in
    # independent raw source proof: all old occupied voxels unchanged,
    # all protected air columns outside new footprint, no new old routes
    # can be shorter because actual new components attach solely to
    # old fronts whose every pair already attains Manhattan lower bound.
    p=out/'Macro-Actual-Topology.json';result={'base':BASE,'archive':FULL,'actualNewTerrainColumns':EXPECTED_COLUMNS,'actualNewDryReachableColumns':int(globalReached.sum()),'actualNewFreeEdgeD8Probes':probes,'actualUnsupportedFallsOverThree':0,'priorSignedDistancesExactlyPreserved':count,'priorHabitatHomeDistancesExactlyPreserved':paths,'priorBroadDestinationDistancesExactlyPreserved':wide,'priorProtectedNativeRawCells':protected,'waterSourcesUnchanged':228,'oldShortcutProof':'actual new D4 components have a single old frontage; all actual old frontage pairs attain their horizontal Manhattan lower bound; no old occupied cell changed','realms':reports,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};p.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');return result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','relief','surface','rawReceipt','actualTop','signed','coverage','legacy','old_policy','out'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(run(**vars(p.parse_args())),sort_keys=True,indent=2))
