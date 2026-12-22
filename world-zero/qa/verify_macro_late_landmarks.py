"""Actual late landmark native raw identity, local stance/LOS and all combined macro routes."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict,deque
from zipfile import ZipFile
from fractions import Fraction
from tempfile import TemporaryDirectory
import json,sys,numpy as np,subprocess,math
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need,region
from macro_late_landmarks import BASE,OLD,TOP,SITES
from offline_anvil import MACRO_HABITAT_POOLS,MOLTRES_COOL_POOLS,macro_pool_columns
from macro_cinder_cave import FOOT as SCORIA
from redwash_flint_grotto import FOOT as REDWASH
FULL='04fc79178b43d8bd1c9594a9ff4e90af369bcfef5d1e5eb71b1f771ba345f56b'
D4=((1,0),(-1,0),(0,1),(0,-1))
def ray(cells,start,end):
    # exact rational open segment/cube overlap, including boundary touch
    # conservatively treated as obstructed.
    d=[b-a for a,b in zip(start,end)];hit=[]
    for x in range(math.floor(min(start[0],end[0])),math.floor(max(start[0],end[0]))+1):
     for y in range(math.floor(min(start[1],end[1])),math.floor(max(start[1],end[1]))+1):
      for z in range(math.floor(min(start[2],end[2])),math.floor(max(start[2],end[2]))+1):
       if (x,y,z) not in cells:continue
       lo,hi=Fraction(0),Fraction(1);ok=True
       for a,v,p in zip(start,d,(x,y,z)):
        if not v:
         if not p<=a<=p+1:ok=False;break
        else:
         aa,bb=(Fraction(p)-a)/v,(Fraction(p+1)-a)/v;lo=max(lo,min(aa,bb));hi=min(hi,max(aa,bb))
       if ok and lo<=hi and hi>0 and lo<1:hit.append([x,y,z])
    return hit
def local(arc,cx,cz):
    cells={};cache={}
    for x0 in range((cx-18)//16,(cx+18)//16+1):
     for z0 in range((cz-18)//16,(cz+18)//16+1):
      n=region(x0,z0)
      if n not in cache:cache[n]=records(arc.read(n))
      p=cache[n].get(x0%32+32*(z0%32))
      if p is None:continue
      for (x,y,z),s in raw_states(p).items():
       x+=x0*16;z+=z0*16
       if abs(x-cx)<=18 and abs(z-cz)<=18:cells[x,y,z]=s['Name']
    return cells
def native_dry_graph(cells):
    g={}
    for x,y,z in cells:
      if cells[x,y,z]=='minecraft:water' or (x,y+1,z) in cells or (x,y+2,z) in cells:continue
      g[x,y+1,z]=[]
    for x,y,z in g:
      for dx,dz in D4:
       for o in (-1,0,1):
        p=x+dx,y+o,z+dz
        if p in g and (not(o==1 and (x,y+2,z) in cells)) and (not(o==-1 and (x+dx,y+1,z+dz) in cells)):g[x,y,z].append(p)
    return g
def distances(g,start):
    d={start:0};q=deque([start])
    while q:
      p=q.popleft()
      for n in g[p]:
       if n not in d:d[n]=d[p]+1;q.append(n)
    return d
def verify(base,candidate,old,raster,relief,macro_topology,out):
    need(tuple(h(p.read_bytes()) for p in (base,candidate,old,raster))==(BASE,FULL,OLD,TOP),'wrong exact late source');A={k:v for k,v in np.load(raster).items()};T=A['height'];C=A['cap'];X,Z=map(int,A['offset']);palette=list(A['palette']);palette.append('copper_block') if 'copper_block' not in palette else None;A['palette']=np.array(palette,dtype='U32');scopes=defaultdict(set);count=Counter();localProof={};actualAdded=set();existingExact=0
    with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
      p,q=[json.loads(s.read('geometry-receipt.json')) for s in (a,b)];rec=q['composition']['macroLateLandmarks'];carry=dict(q['composition']);carry.pop('macroLateLandmarks');need(carry==p['composition'],'earlier native composition changed')
      for t in p['composition']['macroWoodland']['trees']:scopes[t['realm'],t['basin']].add(tuple(t['root'][::2]))
      changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual late changed region list')
      for n in changed:
       u,v=records(a.read(n)),records(b.read(n));op=records(o.read(n)) if n in o.namelist() else {};diff={i for i in u if u[i]!=v[i]};need(u.keys()==v.keys() and diff==set(rec['regions'][n]['packets']) and not diff&op.keys(),'actual prior mixed packet changed');rx,rz=map(int,n[9:-4].split('.'))
       for i in diff:
        cx,cz=rx*32+i%32,rz*32+i//32;aa,bb=raw_states(u[i]),raw_states(v[i]);need(aa.keys()<=bb.keys(),'unexpected native solid removed');existingExact+=sum(aa[k]==bb[k] for k in aa)
        tops={}
        for k in aa.keys()|bb.keys():
         if aa.get(k)==bb.get(k):continue
         x,y,z=k;xx,zz=cx*16+x,cz*16+z;s=bb[k];m=s['Name'].removeprefix('minecraft:');need(set(s)=={'Name'} and m in palette,'unexpected native late block state')
         if k in aa:need(y==T[zz-Z,xx-X],'non-top earlier block recolored');count['surfaceRecolored']+=1
         else:need(y>T[zz-Z,xx-X],'new late rock under previous top');count['nativeAddedBlocks']+=1;actualAdded.add((xx,zz))
         if y>=tops.get((xx,zz),(-999,None))[0]:tops[xx,zz]=(y,m)
        for (xx,zz),(y,m) in tops.items():
         if y>=T[zz-Z,xx-X]:T[zz-Z,xx-X]=y;C[zz-Z,xx-X]=palette.index(m)
      need(dict(count)==rec['changes'],'actual late native count mismatch')
      planned=set()
      for name,s in rec['sites'].items():
        cx,cz=s['center'];rocks=set(map(tuple,s['rockColumns']));planned|=rocks;scopes[s['realm'],s['basin']].update(rocks)
        cells=local(b,cx,cz);prior=local(a,cx,cz);g=native_dry_graph(cells);bed=tuple(s['stances']['bed']);observer=tuple(s['stances']['observer']);need(bed in g and observer in g,'actual late stance absent');d=distances(g,bed);need(observer in d,'actual observer disconnected')
        # A body clearance check in 3x3 column region; raised natural
        # landform can differ by one block but actual space above is clear.
        envelope=0;bx,by,bz=bed
        for dx in (-1,0,1):
         for dz in (-1,0,1):
          for dy in (0,1,2):
           need((bx+dx,by+dy,bz+dz) not in cells,'actual candidate body clearance absent '+name);envelope+=1
        # Observer's player eye to conservative entity center. Exact
        # rational cube intersections, no sample-only sightline.
        start=(Fraction(observer[0]*2+1,2),Fraction(observer[1])+Fraction(162,100),Fraction(observer[2]*2+1,2));end=(Fraction(bx*2+1,2),Fraction(by)+Fraction(7,10),Fraction(bz*2+1,2));hits=ray(cells,start,end);need(not hits,'actual late observer ray obstructed '+str((name,hits)))
        # At least two actual orthogonal egress paths to dry local boundary.
        exits=[v for v in d if abs(v[0]-cx)==18 or abs(v[2]-cz)==18];need(len(exits)>=20,'late landmark dry approach not sufficiently connected')
        support=0
        for x,z in rocks:
         top0=max(y for xx,y,zz in prior if xx==x and zz==z);final=max(y for xx,y,zz in cells if xx==x and zz==z);need(final-top0>=4,'late rock not high enough to exclude climbing')
         for dx,dz in D4:
          qx,qz=x+dx,z+dz
          if (qx,qz) in rocks:continue
          n=max(y for xx,y,zz in cells if xx==qx and zz==qz);need(final-n>=4,'actual rock reachable from adjacent ground');support+=1
        localProof[name]={'realm':s['realm'],'level':s['level'],'candidateRoot':s['root'],'actualBed':bed,'actualObserver':observer,'actualBedObserverDrySteps':d[observer],'actualBodyAirProbes':envelope,'actualObserverToBodyRayClear':True,'actualDryBoundaryReachable':len(exits),'nearestBoundaryDrySteps':min(d[v] for v in exits),'actualRockBoundaryNoClimbFaces':support,'runtimeActivated':False}
      need(planned==actualAdded,'actual late rocks differ from exact shape')
    np.savez_compressed(out,**A)
    for spec in MACRO_HABITAT_POOLS+MOLTRES_COOL_POOLS:
      r='articuno' if spec[0] in ('Rimeglass Riffle','Hollowice Tarn') else 'zapdos' if spec[0]=='Willowreed Oxbow' else 'moltres';d=np.load(relief/(r+'.npz'));B=d['basin'];oX,oZ=map(int,d['offset']);scopes[r,int(B[spec[3]-oZ,spec[1]-oX])].update(macro_pool_columns(spec))
    scopes['moltres',7].update(SCORIA);scopes['moltres',4].update(REDWASH|{(-1402,549),(-1402,550)})
    topo=json.loads(macro_topology.read_bytes());need(topo['archive']=='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39','wrong macro proof');results={}
    with TemporaryDirectory(prefix='macro-late-route-') as tmp:
      tmp=Path(tmp);helper=tmp/'distance';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True)
      for (r,k),blocked in sorted(scopes.items()):
       d=np.load(relief/(r+'.npz'));H=d['height'];B=d['basin'];R=d['reachable'];oX,oZ=map(int,d['offset']);mask=np.zeros(H.shape,np.uint8)
       for x,z in blocked:need(R[z-oZ,x-oX] and B[z-oZ,x-oX]==k,'unexpected late native basin');mask[z-oZ,x-oX]=1
       marker=topo['realms'][r]['macroExplorationMarkers'][str(k)]['feet'];m=(marker[2]-oZ)*H.shape[1]+marker[0]-oX;stem=str(tmp/(r+str(k)))
       for n,v,kind in [('top',H,'<i2'),('basin',np.where(R,B,0),np.uint8),('seed',d['seed'],np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=kind).tofile(stem+'.'+n)
       dest=stem+'.result';subprocess.run([str(helper),str(H.shape[0]),str(H.shape[1]),str(m),str(k),stem,dest],check=True);reach,gone,gates=map(int,Path(dest).read_text().split());results[r+str(k)]={'priorReachable':reach,'combinedConservativeRemovedColumns':gone,'exactMarkerToGateDistances':gates,'otherReachabilityLoss':0};print(r,k,reach,gone,gates,flush=True,file=sys.stderr)
    return {'archive':FULL,'actualChanges':dict(count),'oldRawStatesExactInChangedPackets':existingExact,'actualLateSiteProof':localProof,'combinedWetCaveTreeLandmarkRouteProof':results,'actualNativeTopRaster':h(out.read_bytes()),'allPrior42Habitat144Broad18Macro32Preserved':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','old','raster','relief','macro_topology','out'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
