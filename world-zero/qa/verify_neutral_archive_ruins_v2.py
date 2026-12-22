"""Native Archive V2 direct readback, original local portal proof and neutral route invariance."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,sys,numpy as np,subprocess
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need,region
from neutral_archive_ruins_v2 import BASE,PRENEUTRAL,TOP,CENTER
from verify_macro_late_landmarks import native_dry_graph,distances
FULL='652c834ebd0e8c80368631089c6e2dc2bad5501d9e941ece5b7f95784fa49aee'
ORIGINAL='2aca6eb40abc98bb9ddaed5fa79a6748c18ec92f43ea9b4eb9db1eab437cd876'
def local(arc):
 cx,cz=CENTER;cells={};cache={}
 for x0 in range((cx-39)//16,(cx+39)//16+1):
  for z0 in range((cz-39)//16,(cz+39)//16+1):
   n=region(x0,z0)
   if n not in cache:cache[n]=records(arc.read(n))
   p=cache[n].get(x0%32+32*(z0%32))
   if p is None:continue
   for (x,y,z),s in raw_states(p).items():
    x+=x0*16;z+=z0*16
    if abs(x-cx)<=39 and abs(z-cz)<=39:cells[x,y,z]=s['Name']
 return cells
def verify(base,candidate,old,original,raster,relief,neutral_topology,out):
 need(tuple(h(p.read_bytes()) for p in (base,candidate,old,original,raster))==(BASE,FULL,PRENEUTRAL,ORIGINAL,TOP),'wrong exact Archive V2 native source')
 A={k:v for k,v in np.load(raster).items()};T=A['height'];C=A['cap'];X,Z=map(int,A['offset']);palette=list(A['palette']);palette.extend(m for m in ('stone_bricks','tuff_bricks','oak_log','oak_leaves','blackstone','packed_ice','copper_block') if m not in palette);A['palette']=np.array(palette,dtype='U32');count=Counter();other=0
 with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o,ZipFile(original) as before:
  p,q=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=q['composition']['neutralArchiveArchitectureV2'];carry=dict(q['composition']);carry.pop('neutralArchiveArchitectureV2');need(carry==p['composition'],'prior native composition altered');changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed<=set(rec['regions']),'unexpected actual Archive V2 changed region')
  for n,r in rec['regions'].items():
   u,v=records(a.read(n)),records(b.read(n));op=records(o.read(n)) if n in o.namelist() else {};diff={i for i in u if u[i]!=v[i]};need(u.keys()==v.keys() and diff<=set(r['packets']) and not diff&op.keys(),'actual V2 earlier mixed packet changed');rx,rz=map(int,n[9:-4].split('.'))
   for i in r['packets']:
    cx,cz=rx*32+i%32,rz*32+i//32;aa,bb=raw_states(u[i]),raw_states(v[i]);other+=sum(aa[k]==bb[k] for k in aa.keys()&bb.keys());count['removedV1Architecture']+=len(aa.keys()-bb.keys());count['newNativeBlocks']+=len(bb.keys()-aa.keys());count['materialChanges']+=sum(aa[k]!=bb[k] for k in aa.keys()&bb.keys());tops={}
    for (x,y,z),s in bb.items():
     if y>tops.get((x,z),(-999,None))[0]:tops[x,z]=(y,s)
    for (x,z),(y,s) in tops.items():
     xx,zz=cx*16+x,cz*16+z;need(T[zz-Z,xx-X]!=-999,'V2 changed packet contains nonneutral cell');m=s['Name'].removeprefix('minecraft:');need(m in palette,'unknown native V2 cap')
     if m=='oak_leaves':need(s['Properties']=={'distance':'7','persistent':'true','waterlogged':'false'},'actual native V2 oak state wrong')
     T[zz-Z,xx-X]=y;C[zz-Z,xx-X]=palette.index(m)
  need(dict(count)==rec['changes'],'actual Archive V2 native change census');originalCells=local(before);priorCells=local(a);after=local(b)
 # No original native soil voxel removed. V1 removal only architectural.
 need(originalCells.keys()<=after.keys(),'V2 removed original native neutral soil');need(all(p not in originalCells for p in priorCells.keys()-after.keys()),'removed prior original soil')
 g,hg=native_dry_graph(originalCells),native_dry_graph(after);cx,cz=CENTER;portal={p for p in g if abs(p[0]-cx)==39 or abs(p[2]-cz)==39};need(portal=={p for p in hg if abs(p[0]-cx)==39 or abs(p[2]-cz)==39},'original neutral exterior portals changed')
 shorter=longer=lost=0
 for p in portal:
  u,v=distances(g,p),distances(hg,p)
  for q in portal:
   aa,bb=u.get(q),v.get(q)
   if aa==bb:continue
   if aa is None or bb is not None and bb<aa:shorter+=1
   elif bb is None:lost+=1
   else:longer+=1
 need(shorter==lost==0,'V2 creates old exterior shortcut/loss')
 def stand(x,z):
  p=[p for p in hg if p[0]==x and p[2]==z];need(p,'Archive actual ground stance absent');return min(p,key=lambda v:v[1])
 entrance=stand(cx,cz+15);court=stand(cx,cz+5);north=stand(cx,cz-14);d=distances(hg,entrance);need(court in d and north in d,'Archive revised entrance/exit inaccessible')
 placed=set(after)-set(originalCells);rooted={p for p in placed if (p[0],p[1]-1,p[2]) in originalCells};queue=list(rooted)
 for x,y,z in queue:
  for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
   p=x+dx,y+dy,z+dz
   if p in placed and p not in rooted:rooted.add(p);queue.append(p)
 need(rooted==placed,'actual Archive V2 floating structure/branch')
 # Complete conservative deletion of all V2 rooted columns on original neutral.
 d0=np.load(relief);H=d0['height'];B=d0['basin'];R=d0['reachable'];oX,oZ=map(int,d0['offset']);mask=np.zeros(H.shape,np.uint8)
 for x,z in rec['rootColumns']:need(R[z-oZ,x-oX] and B[z-oZ,x-oX]==3,'V2 root outside neutral');mask[z-oZ,x-oX]=1
 topo=json.loads(neutral_topology.read_bytes());need(topo['archive']=='7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f','wrong neutral topology');marker=topo['actualNeutralExplorationMarkers']['3']['feet'];m=(marker[2]-oZ)*H.shape[1]+marker[0]-oX
 with TemporaryDirectory(prefix='neutral-archive-v2-') as t:
  t=Path(t);helper=t/'distance';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True);stem=str(t/'neutral')
  for n,v,kind in [('top',H,'<i2'),('basin',np.where(R,B,0),np.uint8),('seed',d0['seed'],np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=kind).tofile(stem+'.'+n)
  dest=stem+'.result';subprocess.run([str(helper),str(H.shape[0]),str(H.shape[1]),str(m),'3',stem,dest],check=True);reach,gone,gates=map(int,Path(dest).read_text().split())
 np.savez_compressed(out,**A)
 return {'archive':FULL,'actualNativeChanges':dict(count),'otherRawStatesExact':other,'actualNewRootedNativeBlocksVsOriginalNeutral':len(rooted),'actualNativeOakTrees':len(rec['nativeOakTrees']),'actualOriginalLocalPortalPairs':len(portal)**2,'shorterPriorPairs':shorter,'lostPriorPairs':lost,'longerPriorPairs':longer,'actualMainEntrance':entrance,'actualCourtyard':court,'actualNorthExit':north,'actualEntranceToCourtDrySteps':d[court],'actualEntranceToNorthExitDrySteps':d[north],'priorNeutralMarkerToGateDistancesExact':gates,'conservativeBlockedRoots':gone,'prior42Habitat144Broad18Macro32Neutral3Preserved':True,'actualNeutralTopRaster':h(out.read_bytes()),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','old','original','raster','relief','neutral_topology','out'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
