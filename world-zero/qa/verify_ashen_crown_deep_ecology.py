"""Independent actual native cave raw/stance/volume proof on original Ashen terrain."""
from pathlib import Path
from argparse import ArgumentParser
from fractions import Fraction
from collections import Counter
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need
from ashen_crown_deep_ecology import BASE,OLD,GUARDS
from verify_macro_cold_storm_caves import local
from verify_macro_late_landmarks import native_dry_graph,distances,ray
FULL='8fff88301c74eedfb6d8386ec92e5dd63e080c39b172af67d9fd5d861245d316'
OLDNEW='36bf1562b2f63f800727c6976f231e20be04c594b0ec1eec89f56c11dd5a6acf'
def verify(base,candidate,old,oldnew,guards):
 need(tuple(h(p.read_bytes()) for p in (base,candidate,old,oldnew,guards))==(BASE,FULL,OLD,OLDNEW,GUARDS),'wrong exact native Ashen inputs');protect=set(map(tuple,json.loads(guards.read_bytes())['columns']));count=Counter();priorRaw=0;localProof={}
 with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o,ZipFile(oldnew) as v:
  p,q=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=q['composition']['ashenCrownDeepEcology'];carry=dict(q['composition']);carry.pop('ashenCrownDeepEcology');need(carry==p['composition'],'earlier composition altered');changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual Ashen changed region list')
  for n in changed:
   ap,bp,op,vp=[records(z.read(n)) for z in (a,b,o,v)];diff={i for i in ap if ap[i]!=bp[i]};need(ap.keys()==bp.keys() and op.keys()==vp.keys() and diff==set(rec['regions'][n]['packets'])=={i for i in op if op[i]!=vp[i]},'actual original/full changed packet mismatch');rx,rz=map(int,n[9:-4].split('.'))
   for i in diff:
    cx,cz=rx*32+i%32,rz*32+i//32;u,w,x,y=[raw_states(p0[i]) for p0 in (ap,bp,op,vp)];need(w.keys()<=u.keys() and y.keys()<=x.keys(),'unexpected new native solid');d={k for k in u if u[k]!=w.get(k)};need(d=={k for k in x if x[k]!=y.get(k)},'actual original/full changed voxels mismatch')
    for k in d:
     xx,zz=cx*16+k[0],cz*16+k[2];need((xx,zz) not in protect,'actual Ashen cave modifies protected old column');need(u[k]==x[k] and w.get(k)==y.get(k),'actual old/current changed state divergence')
    count['dryRemoved']+=len(u.keys()-w.keys());count['dryMaterialChanged']+=sum(u[k]!=w[k] for k in w);priorRaw+=sum(u[k]==w[k] for k in w)
  need(dict(count)==rec['changes'],'actual native Ashen cave census')
  for name,s in rec['sites'].items():
   cx,cz=s['center'];Y=s['floor'];f=set(map(tuple,s['footColumns']));before=local(a,cx,cz);after=local(b,cx,cz);g=native_dry_graph(before);hg=native_dry_graph(after);portal={p for p in g if abs(p[0]-cx)==24 or abs(p[2]-cz)==24};need(portal=={p for p in hg if abs(p[0]-cx)==24 or abs(p[2]-cz)==24},'actual Ashen local portal changed');shorter=longer=lost=0
   for p in portal:
    u0,v0=distances(g,p),distances(hg,p)
    for q0 in portal:
     u,v=u0.get(q0),v0.get(q0)
     if u==v:continue
     if u is None or v is not None and v<u:shorter+=1
     elif v is None:lost+=1
     else:longer+=1
   need(shorter==lost==0,'actual Ashen cave adds old shortcut/loss')
   bed=tuple(s['bedFeet']);observer=tuple(s['observerFeet']);exit=tuple(s['exitFeet']);need(bed in hg and observer in hg and exit in hg,'actual native Ashen bed/observer/exit absent');d=distances(hg,exit);need(all((x,Y+1,z) in d for x,z in f),'actual Ashen cave dry columns disconnected')
   bx,by,bz=bed;air=0;rad=2 if s['root']=='F089' else 1;height=5 if s['root']=='F089' else 3
   for dx in range(-rad,rad+1):
    for dz in range(-rad,rad+1):
     for dy in range(height):
      need((bx+dx,by+dy,bz+dz) not in after,'actual Ashen large body air envelope obstructed '+name);air+=1
   support=0
   for x,z in f:
    for dx in (-1,0,1):
     for dz in (-1,0,1):
      if dx or dz:need(any((x+dx,y,z+dz) in after for y in range(Y-3,Y+2)),'actual Ashen unsupported cave edge');support+=1
   start=(Fraction(observer[0]*2+1,2),Fraction(observer[1])+Fraction(162,100),Fraction(observer[2]*2+1,2));end=(Fraction(bx*2+1,2),Fraction(by)+Fraction(2 if s['root']=='F089' else 7,1 if s['root']=='F089' else 10),Fraction(bz*2+1,2));hits=ray(after,start,end)
   localProof[name]={'candidateRoot':s['root'],'level':10,'actualBed':bed,'actualObserver':observer,'actualExit':exit,'actualCaveColumns':len(f),'actualBedExitDrySteps':d[bed],'actualObserverExitDrySteps':d[observer],'actualStaticBodyAirProbes':air,'actualCaveD8SafetyProbes':support,'actualObserverRayClear':not hits,'actualRayObstructions':hits,'actualPortalPairs':len(portal)**2,'shorterPriorPairs':shorter,'lostPriorPairs':lost,'longerPriorPairs':longer,'runtimeActivated':False}
 return {'archive':FULL,'oldProofArchive':OLDNEW,'actualNativeChanges':dict(count),'otherRawStatesExact':priorRaw,'actualProtectedColumnsTouched':0,'caves':localProof,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','old','oldnew','guards'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
