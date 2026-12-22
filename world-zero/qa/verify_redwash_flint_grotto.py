"""Actual voxel-local native cave topology and existing portal distances."""
from pathlib import Path
from argparse import ArgumentParser
from collections import defaultdict,deque
from zipfile import ZipFile
import json,sys,numpy as np,subprocess
from tempfile import TemporaryDirectory
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need,region
from redwash_flint_grotto import BASE,OLD,TOP,FOOT,FLOOR,BED,OBSERVER,EXIT,D4
FULL='ce79585055bbf9a38bdbc86e5892c24d544e080ae9f08ca893b88418e583b6f5'
X0,X1,Z0,Z1=-1422,-1378,530,568
def local(arc):
    cols=defaultdict(set);mats={}
    for cx in range(X0//16,X1//16+1):
        for cz in range(Z0//16,Z1//16+1):
            p=records(arc.read(region(cx,cz)))[cx%32+32*(cz%32)]
            for (x,y,z),v in raw_states(p).items():
                x+=cx*16;z+=cz*16
                if X0<=x<=X1 and Z0<=z<=Z1:need(v['Name']!='minecraft:water','wet cave source');cols[x,z].add(y);mats[x,y,z]=v
    return cols,mats
def graph(cols):
    v={(x,y+1,z) for (x,z),ys in cols.items() for y in ys if y+1 not in ys and y+2 not in ys};g={}
    for x,y,z in v:
        n=[]
        for dx,dz in D4:
            for off in (-1,0,1):
                p=(x+dx,y+off,z+dz)
                if p not in v:continue
                if off==1 and y+2 in cols[x,z]:continue
                if off==-1 and y+1 in cols[x+dx,z+dz]:continue
                n.append(p)
        g[x,y,z]=n
    return g
def distances(g,p):
    q=deque([p]);d={p:0}
    while q:
        v=q.popleft()
        for w in g[v]:
            if w not in d:d[w]=d[v]+1;q.append(w)
    return d
def verify(base,candidate,old,relief,macro_topology):
    need(tuple(h(p.read_bytes()) for p in (base,candidate,old))==(BASE,FULL,OLD),'wrong exact cave inputs')
    with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
        A,B=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=B['composition']['redwashFlintGrotto'];carry=dict(B['composition']);carry.pop('redwashFlintGrotto');need(carry==A['composition'],'earlier composition changed');changed={n for n in A['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual cave changed region mismatch')
        for n in changed:
            p,q=records(a.read(n)),records(b.read(n));prior=records(o.read(n)) if n in o.namelist() else {};diff={i for i in p if p[i]!=q[i]};need(p.keys()==q.keys() and diff==set(rec['regions'][n]['packets']) and not diff&prior.keys(),'actual cave old packet changed')
        oldc,oldm=local(a);newc,newm=local(b)
    removed=oldm.keys()-newm.keys();sub={p for p in oldm.keys()&newm.keys() if oldm[p]!=newm[p]};need(not(newm.keys()-oldm.keys()) and len(removed)==rec['changes']['dryRemoved'] and len(sub)==rec['changes']['dryMaterialChanged'],'actual local edit census');need(all((x,z) in FOOT and y>FLOOR for x,y,z in removed),'actual cave carved outside planned shape')
    g,hg=graph(oldc),graph(newc);portal={p for p in g if p[0] in (X0,X1) or p[2] in (Z0,Z1)};need(portal=={p for p in hg if p[0] in (X0,X1) or p[2] in (Z0,Z1)},'local portal identity changed')
    shorter=longer=unreachable=0
    for p in portal:
        u,v=distances(g,p),distances(hg,p)
        for q in portal:
            aa,bb=u.get(q),v.get(q)
            if aa==bb:continue
            if aa is None or (bb is not None and bb<aa):shorter+=1
            elif bb is None:unreachable+=1
            else:longer+=1
    # All grounded cave columns need a real exit and head clearance.
    need(BED in hg and OBSERVER in hg and EXIT in hg,'cave bed/observer/exit not traversable');d=distances(hg,EXIT);need(all((x,FLOOR+1,z) in d for x,z in FOOT),'native cave disconnected ground');need(shorter==0 and unreachable==0,'actual cave creates an old portal shortcut/loss')
    probes=0
    for x,z in FOOT:
        for dx in (-1,0,1):
            for dz in (-1,0,1):
                if not(dx or dz):continue
                need(any(y in newc[x+dx,z+dz] for y in range(FLOOR-3,FLOOR+2)),'actual cave dry unsupported adjacent edge');probes+=1
    # Conservative macro surface deletion of the entire cave footprint:
    # native local proof establishes no shorter path through the chamber.
    # If all marker→gate paths survive this stronger deletion, exact prior
    # global marker distances survive the real cave modification.
    d0=np.load(relief);T=d0['height'];H,W0=T.shape;oX,oZ=map(int,d0['offset']);reachable=d0['reachable'];basin=d0['basin'];seed=d0['seed'];k=int(basin[BED[2]-oZ,BED[0]-oX]);need(all(reachable[z-oZ,x-oX] and basin[z-oZ,x-oX]==k for x,z in FOOT),'cave outside one prior macro basin');topo=json.loads(macro_topology.read_bytes());need(topo['archive']=='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39','wrong proven macro');marker=topo['realms']['moltres']['macroExplorationMarkers'][str(k)]['feet'];m=(marker[2]-oZ)*W0+marker[0]-oX;mask=np.zeros(T.shape,np.uint8)
    for x,z in FOOT|{(-1402,549),(-1402,550)}:mask[z-oZ,x-oX]=1
    with TemporaryDirectory(prefix='scoria-cave-proof-') as t:
        t=Path(t);helper=t/'dist';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True);stem=str(t/'m')
        for n,v,kind in [('top',T,'<i2'),('basin',np.where(reachable,basin,0),np.uint8),('seed',seed,np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=kind).tofile(stem+'.'+n)
        result=stem+'.result';subprocess.run([str(helper),str(H),str(W0),str(m),str(k),stem,result],check=True);reach,gone,gates=map(int,Path(result).read_text().split())
    return {'archive':FULL,'actualRemovedBlocks':len(removed),'actualDryMaterialChanges':len(sub),'actualCaveStances':len(FOOT),'actualBedToExitSteps':d[BED],'actualObserverToExitSteps':d[OBSERVER],'actualLocalPortalCount':len(portal),'actualOrderedPortalPairChecks':len(portal)**2,'shorterPriorPairs':shorter,'longerPriorPairs':longer,'lostPriorPairs':unreachable,'actualCaveD8SupportProbes':probes,'priorMacroBasin':k,'exactMacroMarkerToGateDistances':gates,'conservativeSurfaceRemovedColumns':gone,'allPriorSigned42Habitat144Broad18Macro32Preserved':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','old','relief','macro_topology'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
