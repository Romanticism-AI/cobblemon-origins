"""Native current physical gathering inventory and exact global route proof."""
from argparse import ArgumentParser
from array import array
from pathlib import Path
from zipfile import ZipFile
import json,re
from author_stormfern_physical_hosts import BASE,ADDITIONS,NAMES,h,decode,need
from galespine_lee_spall import records,payload
from compact_realm_access_routes import REGION,OFF,PASSABLE
from pooled_native_route_graph import PooledNativeRouteGraph
from compare_landscape_routes import CENTRAL
CANDIDATE='9d39fbb442129ec0829861d006e0329a11ac340e0e317cf54637848ee925569a'
SIGNED='bcb1ada8dee416c7c034ff7547e21036270772438be9a007cbe7bf3035f45d93'
STORM='618fa4f0ad6f0752477deb6c3ce3f633c2123f6a1e69467d781c9779a312d454'
STANCES={'bank':(944,71,570),'clay':(928,71,580),'shelf':(923,70,568)}
class Graph(PooledNativeRouteGraph):
 def __init__(self,archive):
    need(h(archive.read_bytes()) in (BASE,CANDIDATE),'unreviewed Stormfern graph archive')
    self.masks=[0];self.feet=[0];self.chunks={};unique={0:0};flora=PASSABLE|{'minecraft:brown_mushroom'}
    with ZipFile(archive) as z:
      for name in z.namelist():
        m=REGION.fullmatch(name)
        if not m:continue
        rx,rz=map(int,m.groups())
        for i,p in records(z.read(name)).items():
          cx,cz=rx*32+i%32,rz*32+i//32;vox=decode(payload(p),cx,cz,shelf=name in ('region/r.-4.-4.mca','region/r.-2.1.mca','region/r.-3.1.mca'));masks=[0]*256
          for (x,y,t),v in vox.items():
            if v not in flora:masks[x+16*t]|=1<<(y+OFF)
          ids=array('I')
          for v in masks:
            a=unique.get(v)
            if a is None:a=len(self.masks);unique[v]=a;self.masks.append(v);self.feet.append((v<<1)&~v&~(v>>1))
            ids.append(a)
          self.chunks[cx,cz]=ids
def inventory(path,packdir):
    result={};cache={};regions={}
    with ZipFile(path) as z:
      def actual(x,y,t):
        cx,cz=x//16,t//16;k=(cx,cz);reg=f'region/r.{cx//32}.{cz//32}.mca'
        if reg not in regions:regions[reg]=records(z.read(reg))
        if k not in cache:cache[k]=decode(payload(regions[reg][cx%32+32*(cz%32)]),cx,cz,shelf=reg in ('region/r.-4.-4.mca','region/r.-2.1.mca','region/r.-3.1.mca'))
        return cache[k].get((x%16,y,t%16),'minecraft:air')
      packs=[('ORIGINS-Canonical-Frostpine-OFF.zip',lambda n:'/function/shape/' in n),('ORIGINS-Canonical-Blackglass-Copper-OFF.zip',lambda n:'/function/ore/' in n),('ORIGINS-Canonical-Stormfern-OFF.zip',lambda n:'/shape/' in n),('ORIGINS-Lockbank-Clay-Shared-OFF.zip',lambda n:n.endswith('/tick.mcfunction')),('ORIGINS-Regional-Cook-Expansion-OFF.zip',lambda n:n.endswith('/shape.mcfunction')),('ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip',lambda n:n.endswith('/shape.mcfunction')),('ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip',lambda n:n.endswith('/shape.mcfunction'))]
      for name,select in packs:
        with ZipFile(packdir/name) as f:
          for n in f.namelist():
            if not n.endswith('.mcfunction') or not select(n):continue
            s=f.read(n).decode();guards=re.findall(r'(?:if|unless) block (-?\d+) (-?\d+) (-?\d+) (minecraft:[a-z_]+)',s)
            if not guards:continue
            failures=[]
            for x,y,t,m in guards:
              x,y,t=map(int,(x,y,t));a=actual(x,y,t)
              if m!=a:failures.append((x,y,t,m,a))
            result[n]={'states':len(guards),'mismatches':failures}
    return result
def verify(base,dst,signed,packdir):
    need((h(base.read_bytes()),h(dst.read_bytes()),h(signed.read_bytes()))==(BASE,CANDIDATE,SIGNED) and h((packdir/'ORIGINS-Canonical-Stormfern-OFF.zip').read_bytes())==STORM,'exact candidate inputs required')
    before=inventory(base,packdir);after=inventory(dst,packdir)
    need(all(not v['mismatches'] for v in after.values()),'physical extractable host guard mismatch')
    mismatch=[x for row in before.values() for x in row['mismatches']]
    need(len(mismatch)==6 and {(x,y,z):v for x,y,z,v,a in mismatch}==ADDITIONS and all(a=='minecraft:air' for x,y,z,v,a in mismatch),'unexpected old source guard drift')
    with ZipFile(base) as a,ZipFile(dst) as b:
      m=json.loads(a.read('geometry-receipt.json'));n=json.loads(b.read('geometry-receipt.json'));prior=dict(n['composition']);prior.pop('stormfernPhysicalHosts');need(prior==m['composition'],'prior lineage changed')
      need(all(a.read(k)==b.read(k) for k in m['regions'] if k not in NAMES),'unrelated region changed')
    rows=json.loads(signed.read_bytes())['candidateWaypoints'];g=Graph(dst);central=g.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
      r=[w for w in rows if w['realm']==realm];home=next(tuple(w['feet']) for w in r if w['category']=='sanctuary');d=g.distances(home,{tuple(w['feet']) for w in r})
      for w in r:
        pt=tuple(w['feet']);need((central[pt],d[pt])==(w['steps_from_archive'],w['steps_from_sanctuary']),'global signed route changed '+w['name'])
    local=g.distances(CENTRAL,set(STANCES.values()))
    return dict(base=BASE,archive=CANDIDATE,globalSignedDistances=42,physicalSourceFunctions=len(after),physicalStates=sum(v['states'] for v in after.values()),beforeMissing=mismatch,after=after,workRoutes=[(k,local[v]) for k,v in STANCES.items()],activated=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','dst','signed','packdir'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True))
