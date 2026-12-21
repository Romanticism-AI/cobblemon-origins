"""Independent 31db additive Blackglass host native route and exact shape proof."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
import json,re
from author_blackglass_physical_hosts import BASE,ADDITIONS,NAMES,h,decode,need
from galespine_lee_spall import records,payload
from compact_realm_access_routes import REGION,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
CANDIDATE='1c77236516106a3e133dcaeb1b2d43532e69c120d937e58e17c4d63cbabb10c4'
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
COPPER='c256b86fd82ea31ab627828e24502f9e6e56bc79dda6595536ea5ff332a76de4'
STANCES={'basalt_shoulder':(-1077,99,664),'calcite_rib':(-1032,94,713),'dry_fan':(-968,91,675)}
class Graph(PooledNativeRouteGraph):
 def __init__(self,archive):
    need(h(archive.read_bytes()) in (BASE,CANDIDATE),'unreviewed physical host graph')
    self.masks=[0];self.feet=[0];self.chunks={};unique={0:0};flora=PASSABLE|{'minecraft:brown_mushroom'}
    with ZipFile(archive) as z:
      for name in z.namelist():
        m=REGION.fullmatch(name)
        if not m:continue
        rx,rz=map(int,m.groups())
        for i,p in records(z.read(name)).items():
          cx,cz=rx*32+i%32,rz*32+i//32;vox=decode(payload(p),cx,cz,shelf=name in (*NAMES,'region/r.-4.-4.mca'));masks=[0]*256
          for (x,y,t),v in vox.items():
            if v not in flora:masks[x+16*t]|=1<<(y+OFF)
          ids=array('I')
          for v in masks:
            a=unique.get(v)
            if a is None:a=len(self.masks);unique[v]=a;self.masks.append(v);self.feet.append((v<<1)&~v&~(v>>1))
            ids.append(a)
          self.chunks[cx,cz]=ids
def verify(base,dst,signed,copper):
    need((h(base.read_bytes()),h(dst.read_bytes()),h(signed.read_bytes()),h(copper.read_bytes()))==(BASE,CANDIDATE,SIGNED,COPPER),'exact current physical inputs')
    with ZipFile(base) as a,ZipFile(dst) as b:
      m=json.loads(a.read('geometry-receipt.json'));n=json.loads(b.read('geometry-receipt.json'));before=dict(n['composition']);before.pop('blackglassPhysicalHosts');need(before==m['composition'],'prior composition changed')
      need(all(a.read(k)==b.read(k) for k in m['regions'] if k not in NAMES),'unrelated native region changed')
      delta={};oldexact=0
      for name in NAMES:
        rx,rz=map(int,REGION.fullmatch(name).groups());ap=records(a.read(name));bp=records(b.read(name));need(ap.keys()==bp.keys(),'chunk inventory changed')
        for i,p in ap.items():
          if p==bp[i]:continue
          cx,cz=rx*32+i%32,rz*32+i//32;old=decode(payload(p),cx,cz,shelf=True);new=decode(payload(bp[i]),cx,cz,shelf=True);need(all(new.get(k)==v for k,v in old.items()),'prior occupied native voxel changed');oldexact+=len(old);delta.update({(cx*16+x,y,cz*16+t):v for (x,y,t),v in new.items() if (x,y,t) not in old})
      need(delta==ADDITIONS,'actual native delta mismatch')
      with ZipFile(copper) as c:
        source=[c.read(f'data/origins_canonical_blackglass/function/ore/{key}.mcfunction').decode() for key in STANCES]
      changed=0;exact=0
      for s in source:
        for x,y,t,v in re.findall(r'execute unless block (-?\d+) (-?\d+) (-?\d+) (minecraft:[a-z_]+)',s):
          x,y,t=map(int,(x,y,t));cx,cz=x//16,t//16;name=f'region/r.{cx//32}.{cz//32}.mca';i=cx%32+32*(cz%32)
          old=decode(payload(records(a.read(name))[i]),cx,cz,shelf=True).get((x%16,y,t%16),'minecraft:air')
          new=decode(payload(records(b.read(name))[i]),cx,cz,shelf=True).get((x%16,y,t%16),'minecraft:air')
          need(new==v,'native Blackglass host guard false')
          if old==v:exact+=1
          else:need((x,y,t) in ADDITIONS and old=='minecraft:air','unplanned guard change');changed+=1
      need((exact,changed)==(18,3),'guard count changed')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];need(len(rows)==21,'signed campaign waypoint inventory')
    g=Graph(dst);targets={tuple(w['feet']) for w in rows};central=g.distances(CENTRAL,targets)
    for realm in ('articuno','zapdos','moltres'):
      r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
      for w in r:
        pt=tuple(w['feet']);need((central[pt],d[pt])==(w['steps_from_archive'],w['steps_from_sanctuary']),'signed campaign route changed '+w['name'])
    # All three actual work stances remain traversable from central.
    local=g.distances(CENTRAL,set(STANCES.values()))
    return dict(base=BASE,archive=CANDIDATE,oldOccupiedExact=oldexact,exactOtherOreStates=exact,intendedAirToOre=changed,globalSignedDistances=42,workRoutes=[(k,local[v]) for k,v in STANCES.items()],activated=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','dst','signed','copper'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True))
