"""Exact native old terrain top delta for atlas, not a synthetic contour."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need
from ashen_crown_deep_ecology import BASE
FULL='8fff88301c74eedfb6d8386ec92e5dd63e080c39b172af67d9fd5d861245d316'
def survey(base,candidate):
 need((h(base.read_bytes()),h(candidate.read_bytes()))==(BASE,FULL),'wrong exact Ashen source');out=[]
 with ZipFile(base) as a,ZipFile(candidate) as b:
  rec=json.loads(b.read('geometry-receipt.json'))['composition']['ashenCrownDeepEcology']
  for n,r in rec['regions'].items():
   pa,pb=records(a.read(n)),records(b.read(n));rx,rz=map(int,n[9:-4].split('.'))
   for i in r['packets']:
    cx,cz=rx*32+i%32,rz*32+i//32;u,v=raw_states(pa[i]),raw_states(pb[i]);changed={p[::2] for p in u.keys()|v.keys() if u.get(p)!=v.get(p)};tops=[]
    for d in (u,v):
     t={}
     for (x,y,z),s in d.items():
      if (x,z) in changed and y>t.get((x,z),(-999,None))[0]:t[x,z]=(y,s)
     tops.append(t)
    for (x,z) in sorted(changed):
     p,q=tops[0][x,z],tops[1][x,z]
     if p!=q:out.append({'x':cx*16+x,'z':cz*16+z,'sourceY':p[0],'sourceState':p[1],'candidateY':q[0],'candidateState':q[1]})
 return {'archive':FULL,'actualTopChangedColumns':len(out),'rows':sorted(out,key=lambda p:(p['x'],p['z'])),'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','candidate'):p.add_argument(k,type=Path)
 print(json.dumps(survey(**vars(p.parse_args())),sort_keys=True,indent=2))
