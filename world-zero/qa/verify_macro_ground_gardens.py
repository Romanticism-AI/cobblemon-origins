"""Actual native shelter topology and static air witnesses, no flight approval."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from fractions import Fraction
import json,sys,numpy as np,subprocess
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need
from macro_ground_ecology_gardens import BASE,OLD,TOP
from macro_native_landmass_build import region
from verify_macro_late_landmarks import native_dry_graph,distances,ray
from offline_anvil import MACRO_HABITAT_POOLS,MOLTRES_COOL_POOLS,macro_pool_columns
from macro_cinder_cave import FOOT as SCORIA
from redwash_flint_grotto import FOOT as REDWASH
FULL='3b428215d34a536361104fa59670115265d1e26c3139850e605e005e490d1afe'
def local(arc,cx,cz):
    cells={};cache={}
    for x0 in range((cx-32)//16,(cx+32)//16+1):
      for z0 in range((cz-32)//16,(cz+32)//16+1):
        n=region(x0,z0)
        if n not in cache:cache[n]=records(arc.read(n))
        p=cache[n].get(x0%32+32*(z0%32))
        if p is None:continue
        for (x,y,z),s in raw_states(p).items():
          x+=x0*16;z+=z0*16
          if abs(x-cx)<=32 and abs(z-cz)<=32:cells[x,y,z]=s['Name']
    return cells
def verify(base,candidate,old,raster,relief,macro_topology,out):
 need(tuple(h(p.read_bytes()) for p in (base,candidate,old,raster))==(BASE,FULL,OLD,TOP),'wrong exact shelter inputs');A={k:v for k,v in np.load(raster).items()};T=A['height'];C=A['cap'];X,Z=map(int,A['offset']);palette=list(A['palette']);palette.extend(m for m in ('fern','short_grass','brown_mushroom','yellow_terracotta') if m not in palette);A['palette']=np.array(palette,dtype='U32');count=Counter();scopes=defaultdict(set);localProof={};oldExact=0
 with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
  p,q=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=q['composition']['macroGroundEcologyGardens'];carry=dict(q['composition']);carry.pop('macroGroundEcologyGardens');need(carry==p['composition'],'earlier composition altered')
  for t in p['composition']['macroWoodland']['trees']:scopes[t['realm'],t['basin']].add(tuple(t['root'][::2]))
  for s in p['composition']['macroLateLandmarks']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['rockColumns']))
  for s in p['composition']['macroColdStormCaves']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['actualFootColumns']))
  for s in p['composition']['zapdosStormShelterLandmarks']['sites'].values():scopes['zapdos',s['basin']].update(map(tuple,s['actualRootColumns']))
  changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual shelter region mismatch')
  for n in changed:
   u,v=records(a.read(n)),records(b.read(n));op=records(o.read(n)) if n in o.namelist() else {};diff={i for i in u if u[i]!=v[i]};need(u.keys()==v.keys() and diff==set(rec['regions'][n]['packets']) and not diff&op.keys(),'actual shelter touches old mixed packet');rx,rz=map(int,n[9:-4].split('.'))
   for i in diff:
    cx,cz=rx*32+i%32,rz*32+i//32;aa,bb=raw_states(u[i]),raw_states(v[i]);need(aa.keys()<=bb.keys(),'actual shelter removed prior voxel');oldExact+=sum(aa[k]==bb[k] for k in aa);count['nativeAddedBlocks']+=len(bb.keys()-aa.keys());count['surfaceRecolored']+=sum(aa[k]!=bb[k] for k in aa);tops={}
    for k in aa.keys()|bb.keys():
     if aa.get(k)==bb.get(k):continue
     x,y,z=k;xx,zz=cx*16+x,cz*16+z;m=bb[k]['Name'].removeprefix('minecraft:');need(m in palette,'new shelter material absent');need(bb[k].get('Properties',{})==({'distance':'7','persistent':'true','waterlogged':'false'} if m in ('oak_leaves','acacia_leaves','spruce_leaves') else {}),'actual shelter native state properties differ');need(y==T[zz-Z,xx-X] if k in aa else y>T[zz-Z,xx-X],'actual shelter non-top edit');tops[xx,zz]=max(tops.get((xx,zz),(-999,None)),(y,m))
    for (xx,zz),(y,m) in tops.items():T[zz-Z,xx-X]=y;C[zz-Z,xx-X]=palette.index(m)
  need(dict(count)==rec['changes'],'actual shelter native census mismatch')
  for name,s in rec['sites'].items():
   cx,cz=s['centerXZ'];roots=set(map(tuple,s['rootColumns']));scopes[s['realm'],s['basin']].update(roots)
   before=local(a,cx,cz);after=local(b,cx,cz);flora={'minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'};passBefore={p:m for p,m in before.items() if m not in flora};passAfter={p:m for p,m in after.items() if m not in flora};g=native_dry_graph(passBefore);hg=native_dry_graph(passAfter)
   portal={p for p in g if abs(p[0]-cx)==32 or abs(p[2]-cz)==32};need(portal=={p for p in hg if abs(p[0]-cx)==32 or abs(p[2]-cz)==32},'ecology original local portals changed')
   shorter=longer=lost=0
   for p0 in portal:
    u0,v0=distances(g,p0),distances(hg,p0)
    for q0 in portal:
     u,v=u0.get(q0),v0.get(q0)
     if u==v:continue
     if u is None or v is not None and v<u:shorter+=1
     elif v is None:lost+=1
     else:longer+=1
   need(shorter==lost==0,'actual ecological pocket creates old shortcut/loss')
   bed=tuple(s['bed']);observer=tuple(s['observer']);need(bed in hg and observer in hg,'actual garden stance missing');d=distances(hg,bed);need(observer in d,'actual observer disconnected');bx,by,bz=bed;air=0
   for dx in (-1,0,1):
    for dz in (-1,0,1):
     for dy in (0,1,2):
      need((bx+dx,by+dy,bz+dz) not in passAfter,'actual ground body obstruction '+name);air+=1
   start=(Fraction(observer[0]*2+1,2),Fraction(observer[1])+Fraction(162,100),Fraction(observer[2]*2+1,2));end=(Fraction(bx*2+1,2),Fraction(by)+Fraction(7,10),Fraction(bz*2+1,2));need(not ray(passAfter,start,end),'actual garden ray blocked')
   placed=set(after)-set(before);rooted={p for p in placed if (p[0],p[1]-1,p[2]) in before};queue=list(rooted)
   for x,y,z in queue:
    for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
     v=x+dx,y+dy,z+dz
     if v in placed and v not in rooted:rooted.add(v);queue.append(v)
   need(rooted==placed,'actual ecological floating plant/material')
   localProof[name]={'actualRootedNewBlocks':len(rooted),'candidateRoot':s['candidateRoot'],'level':s['level'],'actualBed':bed,'actualObserver':observer,'actualBedObserverDrySteps':d[observer],'actualBodyAirProbes':air,'actualObserverRayClear':True,'actualOriginalPortalPairs':len(portal)**2,'shorterPriorPairs':shorter,'lostPriorPairs':lost,'longerPriorPairs':longer,'runtimeActivated':False}
 np.savez_compressed(out,**A)
 for spec in MACRO_HABITAT_POOLS+MOLTRES_COOL_POOLS:
  r='articuno' if spec[0] in ('Rimeglass Riffle','Hollowice Tarn') else 'zapdos' if spec[0]=='Willowreed Oxbow' else 'moltres';d=np.load(relief/(r+'.npz'));B=d['basin'];oX,oZ=map(int,d['offset']);scopes[r,int(B[spec[3]-oZ,spec[1]-oX])].update(macro_pool_columns(spec))
 scopes['moltres',7].update(SCORIA);scopes['moltres',4].update(REDWASH|{(-1402,549),(-1402,550)})
 topo=json.loads(macro_topology.read_bytes());need(topo['archive']=='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39','wrong actual macro proof');results={}
 with TemporaryDirectory(prefix='macro-gardens-route-') as tmp:
  tmp=Path(tmp);helper=tmp/'distance';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True)
  for (r,k),blocked in sorted(scopes.items()):
   d=np.load(relief/(r+'.npz'));H=d['height'];B=d['basin'];R=d['reachable'];oX,oZ=map(int,d['offset']);mask=np.zeros(H.shape,np.uint8)
   for x,z in blocked:need(R[z-oZ,x-oX] and B[z-oZ,x-oX]==k,'shelter conservative root outside exact basin');mask[z-oZ,x-oX]=1
   marker=topo['realms'][r]['macroExplorationMarkers'][str(k)]['feet'];m=(marker[2]-oZ)*H.shape[1]+marker[0]-oX;stem=str(tmp/(r+str(k)))
   for n,v,kind in [('top',H,'<i2'),('basin',np.where(R,B,0),np.uint8),('seed',d['seed'],np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=kind).tofile(stem+'.'+n)
   dest=stem+'.result';subprocess.run([str(helper),str(H.shape[0]),str(H.shape[1]),str(m),str(k),stem,dest],check=True);reach,gone,gates=map(int,Path(dest).read_text().split());results[r+str(k)]={'priorReachable':reach,'combinedConservativeRemovedColumns':gone,'exactMarkerToGateDistances':gates,'otherReachabilityLoss':0};print(r,k,reach,gone,gates,flush=True,file=sys.stderr)
   for suffix in ('top','basin','seed','wet','result'):Path(stem+'.'+suffix).unlink()
 return {'archive':FULL,'actualNativeChanges':dict(count),'otherRawStatesExact':oldExact,'actualGardenProof':localProof,'combinedMacroRouteProof':results,'actualNativeTopRaster':h(out.read_bytes()),'prior42Habitat144Broad18Macro32Preserved':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','old','raster','relief','macro_topology','out'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
