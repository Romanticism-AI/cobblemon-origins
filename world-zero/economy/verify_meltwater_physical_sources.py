"""Exact dry route proof on separate wet source candidate; never walk on water."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
import json
from author_meltwater_physical_sources import BASE,NAME,BOWL,STANCES,NEIGHBORS,decode,h,need
from galespine_lee_spall import records,payload
from compact_realm_access_routes import REGION,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
CANDIDATE='8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994'
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
class WetGraph(PooledNativeRouteGraph):
 def __init__(self,archive):
    need(h(archive.read_bytes()) in (BASE,CANDIDATE),'unreviewed geometry')
    self.masks=[0];self.feet=[0];self.chunks={};unique={(0,0):0};flora=PASSABLE|{'minecraft:brown_mushroom'}
    with ZipFile(archive) as z:
      for name in z.namelist():
        m=REGION.fullmatch(name)
        if not m:continue
        rx,rz=map(int,m.groups())
        for i,p in records(z.read(name)).items():
          cx,cz=rx*32+i%32,rz*32+i//32;vox=decode(payload(p),cx,cz,wet=name==NAME);masks=[0]*256;forbidden=[0]*256
          for (x,y,t),v in vox.items():
            col=x+16*t
            if v not in flora:masks[col]|=1<<(y+OFF)
            if v=='minecraft:water':forbidden[col]|=1<<(y+1+OFF) # water is not dry footing
          ids=array('I')
          for m,f in zip(masks,forbidden,strict=True):
            a=unique.get((m,f))
            if a is None:a=len(self.masks);unique[m,f]=a;self.masks.append(m);self.feet.append((m<<1)&~m&~(m>>1)&~f)
            ids.append(a)
          self.chunks[cx,cz]=ids
def verify(base,dst,signed):
 need((h(base.read_bytes()),h(dst.read_bytes()),h(signed.read_bytes()))==(BASE,CANDIDATE,SIGNED),'exact source wet proposal')
 with ZipFile(base) as a,ZipFile(dst) as b:
  old=json.loads(a.read('geometry-receipt.json'));new=json.loads(b.read('geometry-receipt.json'));inherited=dict(new['composition']);inherited.pop('meltwaterPhysicalSources');need(inherited==old['composition'],'prior stage lineage changed')
  need(all(a.read(n)==b.read(n) for n in old['regions'] if n!=NAME),'unexpected other region changed')
  ap,bp=records(a.read(NAME)),records(b.read(NAME));need(ap.keys()==bp.keys(),'changed chunk table')
  delta={}
  for i,p in ap.items():
    if p==bp[i]:continue
    cx,cz=-3*32+i%32,-1*32+i//32;before=decode(payload(p),cx,cz);after=decode(payload(bp[i]),cx,cz,True);need(before.keys()==after.keys(),'unexpected occupied shape change')
    delta.update({(cx*16+x,y,cz*16+z):(m,after[x,y,z]) for (x,y,z),m in before.items() if after[x,y,z]!=m})
  need(delta=={p:('minecraft:tuff','minecraft:water') for p in BOWL},'unexpected wet delta')
 rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=WetGraph(dst);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
 for realm in ('articuno','zapdos','moltres'):
   r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
   for w in r:
    p=tuple(w['feet']);need((central[p],d[p])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed route changed '+w['name'])
 bank=g.distances(CENTRAL,set(STANCES))
 for x,y,z in BOWL:
    c=g.chunks[x//16,z//16];need(not(g.feet[c[x%16+16*(z%16)]]&(1<<(y+1+OFF))),'water incorrectly treated as dry footing')
 return dict(base=BASE,candidate=CANDIDATE,globalSignedDistances=42,sourceWater=5,waterDryFeetForbidden=5,bankRoutes=[(p,v) for p,v in bank.items()],activated=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','dst','signed'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True))
