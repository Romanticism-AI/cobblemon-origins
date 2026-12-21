"""Final physical provider packset (OFF). Must be explicitly pinned after independent final native geometry proofs."""
from argparse import ArgumentParser
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import json,re,sys
WORLD=Path(__file__).resolve().parents[1]
for sub in ('platform','continental','qa','fishing'):
 sys.path.insert(0,str(WORLD/sub))
from author_meltwater_physical_sources import decode
from galespine_lee_spall import records,payload
from iceglass_commercial_miner import need
# Deliberately unconfigured until root supplies exact independently qualified final
# geometry, native wet codec, global routes and absolute/relative guard proofs.
FINAL=None
REVIEW="f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197"
INPUTS={
 "blackglass":"cf5d6ac5be39edf7d8ccd38f40d54cbb515e1e3667a32cf4862d70879dd9f2d0",
 "stormfern":"378b257de71bd4363e1c34ed7c34c23a3b89c591359759b03b31ec9321c8d7f0",
 "marker":"86b6d145ecfa14182d7d4195dc1dd448b918fa0d0e2dd6d12f9b5b7b909e2b67",
 "input":"c6cba140e9bb7e4cbb237df9727f05f2d16eb287dd1ae06b04be3f142267c1a6",
 "qualification":"90dc9e5bc8470a6878ead43d05e8a08739629d8edb2190bf2ddc1d647d1d4605",
 "commercial":"889cf7b41ff257d345987e5b48a8d8da131efeb90becf7ded21e005b0964a968",
}
def h(raw):return sha256(raw).hexdigest()
def flat(raw):
 with ZipFile(BytesIO(raw)) as z:
  need(len(z.namelist())==len(set(z.namelist())),'duplicate members')
  return {n:z.read(n) for n in z.namelist()}
def bundle(f):
 out=BytesIO()
 with ZipFile(out,'w') as z:
  for k,v in sorted(f.items()):z.writestr(ZipInfo(k,(2026,1,1,0,0,0)),v,ZIP_DEFLATED,compresslevel=9)
 return out.getvalue()
class Actual:
 def __init__(self,geometry):
  self.z=ZipFile(BytesIO(geometry));self.meta=json.loads(self.z.read('geometry-receipt.json'));self.regions={};self.chunks={}
  for n,row in self.meta['regions'].items():need(h(self.z.read(n))==row['sha256'],'final region checksum mismatch')
 def get(self,x,y,z):
  cx,cz=x//16,z//16;k=(cx,cz);name=f'region/r.{cx//32}.{cz//32}.mca'
  if name not in self.regions:self.regions[name]=records(self.z.read(name))
  if k not in self.chunks:self.chunks[k]=decode(payload(self.regions[name][cx%32+32*(cz%32)]),cx,cz,wet=name=='region/r.-3.-1.mca')
  return self.chunks[k].get((x%16,y,z%16),'minecraft:air')
 def guard(self,x,y,z,material):
  v=self.get(x,y,z);need(v==material,'final native physical guard differs '+str((x,y,z,material,v)))
def scope_pack(raw,key,meta_name,fields):
 f=flat(raw);before={n:v for n,v in f.items() if n.endswith('.mcfunction') or n.endswith('.json') and n.startswith('data/')}
 need(meta_name not in before and meta_name in f,'scope metadata must be outside executable payload');m=json.loads(f[meta_name]);need(m.get('active',False) is False,'input provider must be OFF');m.update(fields);m['scopePredecessorPack']=h(raw);m['active']=False
 f[meta_name]=json.dumps(m,sort_keys=True).encode()
 need(all(f[n]==v for n,v in before.items()),'native executable payload changed while scoping')
 return bundle(f)
def build(geometry,review,providers,routes,native,guards):
 need(FINAL is not None,'final immutable geometry/proof pins not yet approved')
 need(tuple(map(h,(geometry,routes,native,guards)))==FINAL,'exact final geometry+proof pins required')
 need(h(review)==REVIEW and all(h(providers[k])==v for k,v in INPUTS.items()),'exact provider ancestry changed')
 geometry_pin=h(geometry);g=Actual(geometry);r=flat(review);packs={Path(n).name:v for n,v in r.items() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')};need(len(packs)==29,'wrong current 29 roster')
 # Independently prove existing static source shapes including old gathering and physically linked Cook.
 checks=[]
 def audit(name,raw,select):
  for n,v in flat(raw).items():
   if not n.endswith('.mcfunction') or not select(n):continue
   for x,y,z,m in re.findall(r'(?:if|unless) block (-?\d+) (-?\d+) (-?\d+) (minecraft:[a-z_]+)',v.decode()):
    pt=tuple(map(int,(x,y,z)));g.guard(*pt,m);checks.append((name,n,*pt,m))
 for name,key,select in (
  ('ORIGINS-Canonical-Frostpine-OFF.zip',None,lambda n:'/function/shape/' in n),
  ('ORIGINS-Canonical-Blackglass-Copper-OFF.zip','blackglass',lambda n:'/function/ore/' in n),
  ('ORIGINS-Canonical-Stormfern-OFF.zip','stormfern',lambda n:'/shape/' in n),
  ('ORIGINS-Lockbank-Clay-Shared-OFF.zip',None,lambda n:n.endswith('/tick.mcfunction')),
  ('ORIGINS-Regional-Cook-Expansion-OFF.zip',None,lambda n:n.endswith('/shape.mcfunction')),
  ('ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip',None,lambda n:n.endswith('/shape.mcfunction')),
  ('ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip',None,lambda n:n.endswith('/shape.mcfunction'))):
  audit(name,providers[key] if key else packs[name],select)
 need(len(checks)==147,'source gathering shape inventory changed')
 audit('qualification',providers['qualification'],lambda n:n.endswith('/shape.mcfunction'))
 audit('commercial',providers['commercial'],lambda n:n.endswith('/shape.mcfunction'))
 need(len(checks)==195,'qualification/workface state inventory changed')
 audit('native Workshop courts',packs['ORIGINS-Canonical-Workshops-OFF.zip'],lambda n:'/function/court/' in n)
 need(len(checks)==276,'native Workshop three court state inventory changed')
 # Water physical shape exact dedicated five-cell source codec, bank/shore proof independently pinned.
 for x,z in ((-1288,-442),(-1287,-442),(-1288,-441),(-1287,-441),(-1286,-441)):g.guard(x,104,z,'minecraft:water')
 g.z.close()
 packs['ORIGINS-Canonical-Blackglass-Copper-OFF.zip']=scope_pack(providers['blackglass'],'blackglass','origins-physical-blackglass-provider.json',{'geometry':geometry_pin,'nativeGatherAuthority':False})
 packs['ORIGINS-Canonical-Stormfern-OFF.zip']=scope_pack(providers['stormfern'],'stormfern','origins-physical-stormfern-provider.json',{'geometry':geometry_pin,'nativeAuthority':False})
 packs['ORIGINS-Native-Gather-Markers-OFF.zip']=scope_pack(providers['marker'],'marker','origins-native-gather-marker.json',{'geometry':geometry_pin,'hostMounted':False,'mutationAuthority':False})
 packs['ORIGINS-Native-Workshop-Input-OFF.zip']=scope_pack(providers['input'],'input','origins-native-workshop-input.json',{'geometry':geometry_pin,'nativeHostMounted':False,'mutationAuthority':False})
 region=g.meta['regions']['region/r.-4.-4.mca']['sha256']
 qualification=scope_pack(providers['qualification'],'qualification','origins-forge-shelf-source.json',{'archive':geometry_pin,'region':region,'selected':False})
 packs['ORIGINS-Iceglass-Physical-Qualification-OFF.zip']=qualification
 packs['ORIGINS-Iceglass-Commercial-Input-OFF.zip']=scope_pack(providers['commercial'],'commercial','origins-iceglass-commercial-input.json',{'archive':geometry_pin,'region':region,'physicalShelfQualification':h(qualification),'nativeHostMounted':False,'mutationAuthority':False})
 need(len(packs)==33,'unexpected final optional roster');original={Path(n).name:v for n,v in r.items() if n.startswith('REVIEW_ONLY/') and n.endswith('.zip')};replaced={'ORIGINS-Canonical-Blackglass-Copper-OFF.zip','ORIGINS-Canonical-Stormfern-OFF.zip'};need({k for k,v in original.items() if packs[k]!=v}==replaced,'unexpected retained core change')
 proof=dict(schema='origins/final-physical-providers-off/1',geometry=geometry_pin,routes=h(routes),nativeWetCodec=h(native),guards=h(guards),exactPhysicalStates=checks,waterSources=5,packHashes={k:h(v) for k,v in sorted(packs.items())},legacyPhysicalProvidersReplaced=['ORIGINS-Canonical-Blackglass-Copper-OFF.zip','ORIGINS-Canonical-Stormfern-OFF.zip'],otherOriginal27ByteExact=True,runtimeActivated=False,hostRegistered=False,nativeCurrentScopeRepinned=False)
 files={f'REVIEW_ONLY/{k}':v for k,v in packs.items()};files['Review-Proof.json']=json.dumps(proof,sort_keys=True).encode()
 return bundle(files),proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for name in ('geometry','review','blackglass','stormfern','marker','input','qualification','commercial','routes','native','guards','out','proof'):p.add_argument(name,type=Path)
 a=p.parse_args();raw,proof=build(a.geometry.read_bytes(),a.review.read_bytes(),{k:getattr(a,k).read_bytes() for k in INPUTS},a.routes.read_bytes(),a.native.read_bytes(),a.guards.read_bytes())
 with a.out.open('xb') as f:f.write(raw)
 with a.proof.open('x') as f:json.dump(proof,f,sort_keys=True)
 print(h(raw))
