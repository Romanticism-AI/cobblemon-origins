"""Actual native cave air/route topology; no native aerial behavior or spawning."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
from fractions import Fraction
from tempfile import TemporaryDirectory
import json,sys,numpy as np,subprocess
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need,region
from macro_cold_storm_caves import BASE,OLD,TOP
from verify_macro_late_landmarks import native_dry_graph,distances,ray
from offline_anvil import MACRO_HABITAT_POOLS,MOLTRES_COOL_POOLS,macro_pool_columns
from macro_cinder_cave import FOOT as SCORIA
from redwash_flint_grotto import FOOT as REDWASH
FULL='0a24048be52707d2acf3729dc48e8da0f09281dd3b4dcc14f5f0b52f2ab6683e'
def local(arc,cx,cz):
 cells={};cache={}
 for x0 in range((cx-24)//16,(cx+24)//16+1):
  for z0 in range((cz-24)//16,(cz+24)//16+1):
   n=region(x0,z0)
   if n not in cache:cache[n]=records(arc.read(n))
   p=cache[n].get(x0%32+32*(z0%32))
   if p is None:continue
   for (x,y,z),s in raw_states(p).items():
    x+=x0*16;z+=z0*16
    if abs(x-cx)<=24 and abs(z-cz)<=24:cells[x,y,z]=s['Name']
 return cells
def verify(base,candidate,old,raster,relief,macro_topology,out):
 need(tuple(h(p.read_bytes()) for p in (base,candidate,old,raster))==(BASE,FULL,OLD,TOP),'wrong cave exact inputs');A={k:v for k,v in np.load(raster).items()};T=A['height'];C=A['cap'];X,Z=map(int,A['offset']);palette=list(A['palette']);count=Counter();scopes=defaultdict(set);localProof={};oldExact=0
 with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
  p,q=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=q['composition']['macroColdStormCaves'];carry=dict(q['composition']);carry.pop('macroColdStormCaves');need(carry==p['composition'],'earlier composition altered')
  for t in p['composition']['macroWoodland']['trees']:scopes[t['realm'],t['basin']].add(tuple(t['root'][::2]))
  for s in p['composition']['macroLateLandmarks']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['rockColumns']))
  changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual cave region mismatch')
  for n in changed:
   u,v=records(a.read(n)),records(b.read(n));op=records(o.read(n)) if n in o.namelist() else {};diff={i for i in u if u[i]!=v[i]};need(u.keys()==v.keys() and diff==set(rec['regions'][n]['packets']) and not diff&op.keys(),'actual cave touches prior mixed packet');rx,rz=map(int,n[9:-4].split('.'))
   for i in diff:
    cx,cz=rx*32+i%32,rz*32+i//32;aa,bb=raw_states(u[i]),raw_states(v[i]);need(bb.keys()<=aa.keys(),'cave added unexpected native solid');oldExact+=sum(aa[k]==bb[k] for k in bb);count['dryRemoved']+=len(aa.keys()-bb.keys());count['dryMaterialChanged']+=sum(aa[k]!=bb[k] for k in bb);cols={k[::2] for k in aa if aa.get(k)!=bb.get(k)};tops={}
    for (x,y,z),s in bb.items():
     if (x,z) in cols and y>tops.get((x,z),(-999,None))[0]:tops[x,z]=(y,s['Name'].removeprefix('minecraft:'))
    need(tops.keys()==cols,'actual cave removed rooted column')
    for (x,z),(y,m) in tops.items():xx,zz=cx*16+x,cz*16+z;T[zz-Z,xx-X]=y;C[zz-Z,xx-X]=palette.index(m)
  need(dict(count)==rec['changes'],'actual cave native count mismatch')
  for name,s in rec['sites'].items():
   cx,cz=s['center'];Y=s['floor'];f=set(map(tuple,s['actualFootColumns']));scopes[s['realm'],s['basin']].update(f);before=local(a,cx,cz);after=local(b,cx,cz);g,hg=native_dry_graph(before),native_dry_graph(after);portal={p for p in g if abs(p[0]-cx)==24 or abs(p[2]-cz)==24};need(portal=={p for p in hg if abs(p[0]-cx)==24 or abs(p[2]-cz)==24},'actual cave local portal changed');shorter=longer=lost=0
   for p in portal:
    u,v=distances(g,p),distances(hg,p)
    for q in portal:
     aa,bb=u.get(q),v.get(q)
     if aa==bb:continue
     if aa is None or bb is not None and bb<aa:shorter+=1
     elif bb is None:lost+=1
     else:longer+=1
   need(shorter==lost==0,'actual cave new shortcut or lost local portal')
   bed=tuple(s['bedFeet']);observer=tuple(s['observerFeet']);exit=tuple(s['exitFeet']);need(bed in hg and observer in hg and exit in hg,'actual cave stance missing');d=distances(hg,exit);need(all((x,Y+1,z) in d for x,z in f),'actual cave floor disconnected');probes=0
   for x,z in f:
    for dx in (-1,0,1):
     for dz in (-1,0,1):
      if dx or dz:need(any((x+dx,y,z+dz) in after for y in range(Y-3,Y+2)),'actual cave floor edge unsupported');probes+=1
   bx,by,bz=bed;air=0
   for dx in (-1,0,1):
    for dz in (-1,0,1):
     for dy in range(s['airHeight']):
      need((bx+dx,by+dy,bz+dz) not in after,'actual declared static cave air envelope blocked '+name);air+=1
   start=(Fraction(observer[0]*2+1,2),Fraction(observer[1])+Fraction(162,100),Fraction(observer[2]*2+1,2));end=(Fraction(bx*2+1,2),Fraction(by)+Fraction(17,10),Fraction(bz*2+1,2));hit=ray(after,start,end)
   localProof[name]={'realm':s['realm'],'candidateRoot':s['root'],'level':s['level'],'actualDryCaveColumns':len(f),'actualBedFeet':bed,'actualObserverFeet':observer,'actualExitFeet':exit,'actualBedExitDrySteps':d[bed],'actualObserverExitDrySteps':d[observer],'actualPortalPairs':len(portal)**2,'shorterPriorPairs':shorter,'lostPriorPairs':lost,'longerPriorPairs':longer,'actualDryD8SupportProbes':probes,'actualStaticAirEnvelopeProbes':air,'actualObserverToStaticHoverRayClear':not hit,'actualRayObstructions':hit,'aerialBehaviorApproved':False,'runtimeActivated':False}
 np.savez_compressed(out,**A)
 for spec in MACRO_HABITAT_POOLS+MOLTRES_COOL_POOLS:
  r='articuno' if spec[0] in ('Rimeglass Riffle','Hollowice Tarn') else 'zapdos' if spec[0]=='Willowreed Oxbow' else 'moltres';d=np.load(relief/(r+'.npz'));B=d['basin'];oX,oZ=map(int,d['offset']);scopes[r,int(B[spec[3]-oZ,spec[1]-oX])].update(macro_pool_columns(spec))
 scopes['moltres',7].update(SCORIA);scopes['moltres',4].update(REDWASH|{(-1402,549),(-1402,550)})
 topo=json.loads(macro_topology.read_bytes());need(topo['archive']=='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39','wrong macro native proof');results={}
 with TemporaryDirectory(prefix='cold-storm-caves-route-') as tmp:
  tmp=Path(tmp);helper=tmp/'distance';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True)
  for (r,k),blocked in sorted(scopes.items()):
   d=np.load(relief/(r+'.npz'));H=d['height'];B=d['basin'];R=d['reachable'];oX,oZ=map(int,d['offset']);mask=np.zeros(H.shape,np.uint8)
   for x,z in blocked:need(R[z-oZ,x-oX] and B[z-oZ,x-oX]==k,'actual conservative caves outside exact basin');mask[z-oZ,x-oX]=1
   marker=topo['realms'][r]['macroExplorationMarkers'][str(k)]['feet'];m=(marker[2]-oZ)*H.shape[1]+marker[0]-oX;stem=str(tmp/(r+str(k)))
   for n,v,kind in [('top',H,'<i2'),('basin',np.where(R,B,0),np.uint8),('seed',d['seed'],np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=kind).tofile(stem+'.'+n)
   dest=stem+'.result';subprocess.run([str(helper),str(H.shape[0]),str(H.shape[1]),str(m),str(k),stem,dest],check=True);reach,gone,gates=map(int,Path(dest).read_text().split());results[r+str(k)]={'priorReachable':reach,'combinedConservativeRemovedColumns':gone,'exactMarkerToGateDistances':gates,'otherReachabilityLoss':0};print(r,k,reach,gone,gates,flush=True,file=sys.stderr)
   for suffix in ('top','basin','seed','wet','result'):Path(stem+'.'+suffix).unlink()
 return {'archive':FULL,'actualNativeChanges':dict(count),'oldRawStatesExactInChangedPackets':oldExact,'caves':localProof,'combinedWetCaveTreeLandmarkRouteProof':results,'actualNativeTopRaster':h(out.read_bytes()),'allPrior42Habitat144Broad18Macro32Preserved':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','old','raster','relief','macro_topology','out'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
