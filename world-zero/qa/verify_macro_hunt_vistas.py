"""Independent actual native vista tree/log/topology readback, no runtime activation."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import json,sys,numpy as np,subprocess
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need
from macro_hunt_vistas import BASE,OLD,TOP,FLORA
from offline_anvil import MACRO_VISTA_HORIZONTAL,MACRO_HABITAT_POOLS,MOLTRES_COOL_POOLS,macro_pool_columns
from macro_cinder_cave import FOOT as SCORIA
from redwash_flint_grotto import FOOT as REDWASH
from macro_native_landmass_build import region
from verify_macro_late_landmarks import native_dry_graph,distances
FULL='dc362161f4349ecb40dc9cfe74297b3cd998180cdab5464d0f523b04cf4d2a49'
def local(arc,cx,cz):
 cells={};cache={}
 for x0 in range((cx-45)//16,(cx+45)//16+1):
  for z0 in range((cz-45)//16,(cz+45)//16+1):
   n=region(x0,z0)
   if n not in cache:cache[n]=records(arc.read(n))
   p=cache[n].get(x0%32+32*(z0%32))
   if p is None:continue
   for (x,y,z),s in raw_states(p).items():
    x+=x0*16;z+=z0*16
    if abs(x-cx)<=45 and abs(z-cz)<=45:cells[x,y,z]=s['Name']
 return cells
def verify(base,candidate,old,raster,relief,macro_topology,out):
 need(tuple(h(p.read_bytes()) for p in (base,candidate,old,raster))==(BASE,FULL,OLD,TOP),'wrong exact vista native input');A={k:v for k,v in np.load(raster).items()};T=A['height'];C=A['cap'];X,Z=map(int,A['offset']);palette=list(A['palette']);palette.extend(m for m in ('birch_log','birch_leaves') if m not in palette);A['palette']=np.array(palette,dtype='U32');count=Counter();scopes=defaultdict(set);localProof={};logs={};otherRaw=0
 with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
  p,q=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=q['composition']['macroHuntVistas'];carry=dict(q['composition']);carry.pop('macroHuntVistas');need(carry==p['composition'],'earlier native composition altered')
  for key in ('macroWoodland','macroForestBelts'):
   for t in p['composition'][key]['trees']:scopes[t['realm'],t['basin']].add(tuple(t['root'][::2]))
  for s in p['composition']['macroLateLandmarks']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['rockColumns']))
  for s in p['composition']['macroColdStormCaves']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['actualFootColumns']))
  for s in p['composition']['zapdosStormShelterLandmarks']['sites'].values():scopes['zapdos',s['basin']].update(map(tuple,s['actualRootColumns']))
  for s in p['composition']['macroGroundEcologyGardens']['sites'].values():scopes[s['realm'],s['basin']].update(map(tuple,s['rootColumns']))
  for r,k,x,z in rec['conservativeNewRootColumns']:scopes[r,k].add((x,z))
  changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual vista changed region list')
  for n in changed:
   u,v=records(a.read(n)),records(b.read(n));op=records(o.read(n)) if n in o.namelist() else {};diff={i for i in u if u[i]!=v[i]};need(u.keys()==v.keys() and diff<=set(rec['regions'][n]['packets']) and not diff&op.keys(),'actual vista earlier mixed packet changed');rx,rz=map(int,n[9:-4].split('.'))
   for i in diff:
    cx,cz=rx*32+i%32,rz*32+i//32;aa,bb=raw_states(u[i]),raw_states(v[i]);count['removedOldCanopy']+=len(aa.keys()-bb.keys());count['newNativeBlocks']+=len(bb.keys()-aa.keys());count['materialChanges']+=sum(aa[k]!=bb[k] for k in aa.keys()&bb.keys());otherRaw+=sum(aa[k]==bb[k] for k in aa.keys()&bb.keys());cols={k[::2] for k in aa.keys()|bb.keys() if aa.get(k)!=bb.get(k)};tops={}
    for k in aa.keys()-bb.keys():need(aa[k]['Name'].endswith(('_log','_leaves')),'actual vista removed non-tree prior solid')
    for (x,y,z),s in bb.items():
     if (x,z) in cols and y>tops.get((x,z),(-999,None))[0]:tops[x,z]=(y,s['Name'].removeprefix('minecraft:'))
     if aa.get((x,y,z))==s:continue
     m=s['Name'];actual=(cx*16+x,y,cz*16+z)
     if m.endswith('_leaves'):need(s=={'Name':m,'Properties':{'distance':'7','persistent':'true','waterlogged':'false'}},'actual vista leaf state differs')
     elif s.get('Properties',{}).get('axis') in ('x','z'):
      key=m+'[axis='+s['Properties']['axis']+']';need(MACRO_VISTA_HORIZONTAL.get(actual)==key,'actual horizontal log unreviewed');logs[actual]=key
     else:need(set(s)=={'Name'},'unexpected vista native property')
    for (x,z),(y,m) in tops.items():xx,zz=cx*16+x,cz*16+z;T[zz-Z,xx-X]=y;C[zz-Z,xx-X]=palette.index(m)
  need(dict(count)==rec['changes'] and logs==MACRO_VISTA_HORIZONTAL,'actual vista counts or horizontal states mismatch')
  for name,s in rec['vistas'].items():
   cx,cz=s['centerXZ'];before=local(a,cx,cz);after=local(b,cx,cz);g=native_dry_graph({p:m for p,m in before.items() if m not in FLORA});hg=native_dry_graph({p:m for p,m in after.items() if m not in FLORA});portal={p for p in g if abs(p[0]-cx)==45 or abs(p[2]-cz)==45};need(portal=={p for p in hg if abs(p[0]-cx)==45 or abs(p[2]-cz)==45},'actual vista local portal changed');shorter=longer=lost=0
   for p0 in portal:
    u0,v0=distances(g,p0),distances(hg,p0)
    for q0 in portal:
     u,v=u0.get(q0),v0.get(q0)
     if u==v:continue
     if u is None or v is not None and v<u:shorter+=1
     elif v is None:lost+=1
     else:longer+=1
   need(shorter==lost==0,'actual vista introduces prior local shortcut/loss')
   # Every new or reshaped tree block must be face-connected through
   # actual existing tree/stone to the native terrain, not floating.
   d=np.load(relief/(s['realm']+'.npz'));H=d['height'];oX,oZ=map(int,d['offset']);above={p for p in after if p[1]>H[p[2]-oZ,p[0]-oX]};need(above,'actual vista above-soil volume empty');rooted={p for p in above if (p[0],p[1]-1,p[2]) in after and p[1]-1==H[p[2]-oZ,p[0]-oX]};queue=list(rooted)
   for x,y,z in queue:
    for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
     p=x+dx,y+dy,z+dz
     if p in above and p not in rooted:rooted.add(p);queue.append(p)
   changedAbove={p for p in above if before.get(p)!=after[p]};need(changedAbove<=rooted,'actual new vista branch/canopy floats')
   localProof[name]={'actualReshapedTrees':len(s['customTrees']),'actualNewHorizontalLogBlocks':len(s['newActualFallenLogs']),'actualNewAboveSoilRootedBlocks':len(changedAbove),'actualLocalPortalPairs':len(portal)**2,'shorterPriorPairs':shorter,'lostPriorPairs':lost,'longerPriorPairs':longer}
 np.savez_compressed(out,**A)
 for spec in MACRO_HABITAT_POOLS+MOLTRES_COOL_POOLS:
  r='articuno' if spec[0] in ('Rimeglass Riffle','Hollowice Tarn') else 'zapdos' if spec[0]=='Willowreed Oxbow' else 'moltres';d=np.load(relief/(r+'.npz'));B=d['basin'];oX,oZ=map(int,d['offset']);scopes[r,int(B[spec[3]-oZ,spec[1]-oX])].update(macro_pool_columns(spec))
 scopes['moltres',7].update(SCORIA);scopes['moltres',4].update(REDWASH|{(-1402,549),(-1402,550)})
 topo=json.loads(macro_topology.read_bytes());need(topo['archive']=='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39','wrong prior macro native proof');results={}
 with TemporaryDirectory(prefix='macro-vista-route-') as tmp:
  tmp=Path(tmp);helper=tmp/'distance';subprocess.run(['g++','-std=c++17','-O3','-Wall','-Wextra','-Werror',str(W/'continental/MacroHabitatDistance.cpp'),'-o',str(helper)],check=True)
  for (r,k),blocked in sorted(scopes.items()):
   d=np.load(relief/(r+'.npz'));H=d['height'];B=d['basin'];R=d['reachable'];oX,oZ=map(int,d['offset']);mask=np.zeros(H.shape,np.uint8)
   for x,z in blocked:need(R[z-oZ,x-oX] and B[z-oZ,x-oX]==k,'vista conservative root outside actual basin');mask[z-oZ,x-oX]=1
   marker=topo['realms'][r]['macroExplorationMarkers'][str(k)]['feet'];m=(marker[2]-oZ)*H.shape[1]+marker[0]-oX;stem=str(tmp/(r+str(k)))
   for n,v,kind in [('top',H,'<i2'),('basin',np.where(R,B,0),np.uint8),('seed',d['seed'],np.uint8),('wet',mask,np.uint8)]:np.ascontiguousarray(v,dtype=kind).tofile(stem+'.'+n)
   dest=stem+'.result';subprocess.run([str(helper),str(H.shape[0]),str(H.shape[1]),str(m),str(k),stem,dest],check=True);reach,gone,gates=map(int,Path(dest).read_text().split());results[r+str(k)]={'priorReachable':reach,'combinedConservativeRemovedColumns':gone,'exactMarkerToGateDistances':gates,'otherReachabilityLoss':0};print(r,k,reach,gone,gates,flush=True,file=sys.stderr)
   for suffix in ('top','basin','seed','wet','result'):Path(stem+'.'+suffix).unlink()
 return {'archive':FULL,'actualNativeChanges':dict(count),'otherRawStatesExact':otherRaw,'actualVistaProof':localProof,'actualScopedHorizontalLogs':len(logs),'combinedMacroRouteProof':results,'actualNativeTopRaster':h(out.read_bytes()),'prior42Habitat144Broad18Macro32Preserved':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','old','raster','relief','macro_topology','out'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
