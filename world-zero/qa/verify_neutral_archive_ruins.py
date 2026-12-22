"""Actual native neutral ruins raw preservation, local entrances and exact existing routes."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,sys,numpy as np,subprocess
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need,region
from neutral_archive_ruins import BASE,PRENEUTRAL,TOP,CENTER
from verify_macro_late_landmarks import native_dry_graph,distances
FULL='dcc5d17d8b53bb4549a5f59899e5e07e9d8833e19f477cb1f9fcf095494d5de0'
def local(arc):
 cx,cz=CENTER;cells={};cache={}
 for x0 in range((cx-23)//16,(cx+23)//16+1):
  for z0 in range((cz-23)//16,(cz+23)//16+1):
   n=region(x0,z0)
   if n not in cache:cache[n]=records(arc.read(n))
   p=cache[n].get(x0%32+32*(z0%32))
   if p is None:continue
   for (x,y,z),s in raw_states(p).items():
    x+=x0*16;z+=z0*16
    if abs(x-cx)<=23 and abs(z-cz)<=23:cells[x,y,z]=s['Name']
 return cells
def verify(base,candidate,old,raster,relief,neutral_topology,out):
 need(tuple(h(p.read_bytes()) for p in (base,candidate,old,raster))==(BASE,FULL,PRENEUTRAL,TOP),'wrong actual neutral source');A={k:v for k,v in np.load(raster).items()};T=A['height'];C=A['cap'];X,Z=map(int,A['offset']);palette=list(A['palette']);palette.extend(m for m in ('stone_bricks','tuff_bricks') if m not in palette);A['palette']=np.array(palette,dtype='U32');count=Counter();other=0
 with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
  p,q=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=q['composition']['neutralArchiveArchitecture'];carry=dict(q['composition']);carry.pop('neutralArchiveArchitecture');need(carry==p['composition'],'prior native composition changed');changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual changed region list')
  for n in changed:
   u,v=records(a.read(n)),records(b.read(n));op=records(o.read(n)) if n in o.namelist() else {};diff={i for i in u if u[i]!=v[i]};need(u.keys()==v.keys() and diff==set(rec['regions'][n]['packets']) and not diff&op.keys(),'native prior mixed packet changed');rx,rz=map(int,n[9:-4].split('.'))
   for i in diff:
    cx,cz=rx*32+i%32,rz*32+i//32;aa,bb=raw_states(u[i]),raw_states(v[i]);need(aa.keys()<=bb.keys(),'unexpected native voxel removed');other+=sum(aa[k]==bb[k] for k in aa);tops={}
    for k in aa.keys()|bb.keys():
     if aa.get(k)==bb.get(k):continue
     x,y,z=k;xx,zz=cx*16+x,cz*16+z;s=bb[k];m=s['Name'].removeprefix('minecraft:');need(set(s)=={'Name'} and m in palette,'native Archive property mismatch')
     if k in aa:need(y==T[zz-Z,xx-X],'prior non-surface block altered');count['surfaceRecolored']+=1
     else:need(y>T[zz-Z,xx-X],'Archive added block under old top');count['nativeAddedBlocks']+=1
     if y>=tops.get((xx,zz),(-999,None))[0]:tops[xx,zz]=(y,m)
    for (xx,zz),(y,m) in tops.items():T[zz-Z,xx-X]=y;C[zz-Z,xx-X]=palette.index(m)
  need(dict(count)==rec['changes'],'actual native ruin census');before=local(a);after=local(b)
 g,hg=native_dry_graph(before),native_dry_graph(after);cx,cz=CENTER
 portal={p for p in g if abs(p[0]-cx)==23 or abs(p[2]-cz)==23};need(portal=={p for p in hg if abs(p[0]-cx)==23 or abs(p[2]-cz)==23},'Archive exterior portal changed')
 shorter=longer=lost=0
 for p in portal:
  a,b=distances(g,p),distances(hg,p)
  for q in portal:
   u,v=a.get(q),b.get(q)
   if u==v:continue
   if u is None or v is not None and v<u:shorter+=1
   elif v is None:lost+=1
   else:longer+=1
 need(shorter==lost==0,'Archive new shortcut or lost exterior portal')
 # Main axis exact actual dry approach and two root-open side exits.
 def stand(x,z):
  p=[p for p in hg if p[0]==x and p[2]==z];need(p,'Archive actual floor stance missing');return min(p,key=lambda v:v[1])
 entrance=stand(cx,cz+15);court=stand(cx,cz+4);north=stand(cx,cz-14);d=distances(hg,entrance);need(court in d and north in d,'Archive entrance or courtyard disconnected')
 # Exact connected structure: every placed voxel has a face path to
 # actual previously rooted native ground, including surviving arch beam.
 placed=set(after)-set(before);rooted={p for p in placed if (p[0],p[1]-1,p[2]) in before};queue=list(rooted)
 for x,y,z in queue:
  for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
   p=x+dx,y+dy,z+dz
   if p in placed and p not in rooted:rooted.add(p);queue.append(p)
 need(rooted==placed,'floating Archive debris or roof')
 # Conservative removal of all architecture roots from original neutral
 # component preserves prior marker→every gate cell, regardless of home costs.
 d0=np.load(relief);H=d0['height'];B=d0['basin'];R=d0['reachable'];oX,oZ=map(int,d0['offset']);mask=np.zeros(H.shape,np.uint8)
 for x,z in rec['rootColumns']:need(R[z-oZ,x-oX] and B[z-oZ,x-oX]==3,'Archive root outside neutral component');mask[z-oZ,x-oX]=1
 topo=json.loads(neutral_topology.read_bytes());need(topo['archive']=='7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f','wrong exact neutral topology');marker=topo['actualNeutralExplorationMarkers']['3']['feet'];m=(marker[2]-oZ)*H.shape[1]+marker[0]-oX
 with TemporaryDirectory(prefix='neutral-archive-ruins-') as t:
  t=Path(t);helper=t/'distance';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True);stem=str(t/'neutral')
  for n,v,k in [('top',H,'<i2'),('basin',np.where(R,B,0),np.uint8),('seed',d0['seed'],np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=k).tofile(stem+'.'+n)
  dest=stem+'.result';subprocess.run([str(helper),str(H.shape[0]),str(H.shape[1]),str(m),'3',stem,dest],check=True);reach,gone,gates=map(int,Path(dest).read_text().split())
 np.savez_compressed(out,**A)
 return {'archive':FULL,'actualNativeChanges':dict(count),'actualOtherRawStatesExact':other,'actualRootedNewBlocks':len(rooted),'actualLocalPortalPairs':len(portal)**2,'shorterPriorPairs':shorter,'lostPriorPairs':lost,'longerPriorPairs':longer,'actualMainEntrance':entrance,'actualCourtyard':court,'actualNorthExit':north,'actualEntranceToCourtDrySteps':d[court],'actualEntranceToNorthExitDrySteps':d[north],'priorNeutralMarkerToGateDistancesExact':gates,'conservativeBlockedRoots':gone,'prior42Habitat144Broad18Macro32Neutral3Preserved':True,'actualNeutralTopRaster':h(out.read_bytes()),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','old','raster','relief','neutral_topology','out'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
