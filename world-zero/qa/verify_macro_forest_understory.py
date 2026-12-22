"""Independent exact native understory states; passable flora/cap collision equivalence."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from collections import Counter
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need
from macro_forest_understory import BASE,OLD,TOP,FLORA
FULL='dcbc70a97b932f199d314ff53f271d9d7ee8af426766f369f10c4595eea72b6e'
def verify(base,candidate,old,raster,out):
 need(tuple(h(p.read_bytes()) for p in (base,candidate,old,raster))==(BASE,FULL,OLD,TOP),'wrong exact understory sources');A={k:v for k,v in np.load(raster).items()};T=A['height'];C=A['cap'];X,Z=map(int,A['offset']);palette=list(A['palette']);count=Counter();exact=0;actualFlora={}
 with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
  p,q=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=q['composition']['macroForestUnderstory'];carry=dict(q['composition']);carry.pop('macroForestUnderstory');need(carry==p['composition'],'earlier native composition altered');changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'actual understory region mismatch')
  for n in changed:
   pa,pb=records(a.read(n)),records(b.read(n));po=records(o.read(n)) if n in o.namelist() else {};diff={i for i in pa if pa[i]!=pb[i]};need(pa.keys()==pb.keys() and diff==set(rec['regions'][n]['packets']) and not diff&po.keys(),'understory touched prior mixed packet');rx,rz=map(int,n[9:-4].split('.'))
   for i in diff:
    cx,cz=rx*32+i%32,rz*32+i//32;u,v=raw_states(pa[i]),raw_states(pb[i]);need(u.keys()<=v.keys(),'native solid removed');exact+=sum(u[k]==v[k] for k in u);tops={}
    for k,s in v.items():
     if u.get(k)==s:continue
     x,y,z=k;xx,zz=cx*16+x,cz*16+z;m=s['Name'];need(set(s)=={'Name'},'unexpected native understory property state')
     if k not in u:
      need(m in FLORA and v.get((x,y-1,z))=={'Name':'minecraft:moss_block'} and (x,y+1,z) not in u,'actual passable new flora missing clear moss support');actualFlora[xx,y,zz]=m;count['passableNativeFloraAdded']+=1
     else:
      need(m in ('minecraft:moss_block','minecraft:tuff','minecraft:andesite','minecraft:terracotta') and u[k]['Name'] not in FLORA|{'minecraft:water'} and not u[k]['Name'].endswith(('_log','_leaves')),'actual solid support substitution not full cube');count['surfaceRecolored']+=1
     if y>=tops.get((xx,zz),(-999,None))[0]:tops[xx,zz]=(y,m.removeprefix('minecraft:'))
    need({k for k,s in u.items() if s['Name'] not in FLORA}=={k for k,s in v.items() if s['Name'] not in FLORA},'native dry collision occupancy changed')
    for (xx,zz),(y,m) in tops.items():
     if y>=T[zz-Z,xx-X]:T[zz-Z,xx-X]=y;C[zz-Z,xx-X]=palette.index(m)
  expected={tuple(v['xyz']):v['material'] for v in rec['actualFloraHosts']};need(expected==actualFlora and dict(count)==rec['changes'],'actual flora/source census mismatch')
 np.savez_compressed(out,**A)
 return {'archive':FULL,'actualNativeChanges':dict(count),'otherRawStatesExact':exact,'actualPassableFloraHosts':len(actualFlora),'nativeDryCollisionOccupancyExact':True,'allPriorRoutesPreservedByOccupancyEquivalence':True,'actualNativeTopRaster':h(out.read_bytes()),'runtimeActivated':False,'paidMaterialAuthority':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate','old','raster','out'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
