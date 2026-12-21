"""Exact ten signed site geometry compatibility on staged commercial successor, not authority."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json,sys,tempfile,subprocess
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/p) for p in ('platform','continental','qa')]
from verify_leegrass_final_meadow import raw_states
from galespine_lee_spall import records
OLD='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
CURRENT='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
STAGED='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
def digest(v):return sha256(v).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def roster():
 native=ROOT/'wildlife/native/signed_population'
 with tempfile.TemporaryDirectory(prefix='origins-site-geometry-roster-') as work:
  subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-source','21','-target','21','-d',work,str(native/'SignedPopulationSite.java'),str(native/'SignedPopulationLateCommercialGeometryRoster.java')],check=True)
  result=subprocess.run(['java','-cp',work,'origins.population.signed.SignedPopulationLateCommercialGeometryRoster'],capture_output=True,text=True,check=True).stdout
 sites={}
 for line in result.splitlines():
  parts=line.split()
  if parts[0]=='SITE':
   family=parts[1];sites[family]={'bed':tuple(map(int,parts[2:5])),'observer':tuple(map(int,parts[5:8])),'cells':{}}
  elif parts[0]=='CELL':sites[family]['cells'][tuple(map(int,parts[1:4]))]=parts[4]
 need(set(sites)=={'F059','F028','F078','F008','F062','F011','F010','F013','F004','F006'},'unexpected roster')
 # Long independent public retreat routes are source geometry, not a
 # managed spawn footprint. Preserve all 102 Weedle retreat treads too.
 proof=(ROOT/'qa/evidence/Reedlock-Weedle-F062-Thread-Geometry-OFF.json').read_bytes()
 need(digest(proof)=='a21983532fc78697b322f95e1bf69f00f470a4e4465b2ceb58e04ac770717b51','wrong Weedle exact route proof')
 rows=json.loads(proof)['retreatTreads'];need(len(rows)==102,'wrong Weedle retreat count')
 cells=sites['F062']['cells']
 for x,y,z,m in rows:
  for q,v in [((x,y-1,z),'minecraft:'+m),*((((x,y+i,z),'minecraft:air')) for i in range(3))]:
   need(cells.get(q,v)==v,'inconsistent Weedle route source');cells[q]=v
 return sites
def geom(archive):
 @lru_cache(maxsize=24)
 def reg(name):return records(archive.read(name))
 @lru_cache(maxsize=192)
 def packet(cx,cz):
  r=f'region/r.{cx//32}.{cz//32}.mca';p=reg(r).get(cx%32+32*(cz%32));need(p is not None,'unloaded exact native chunk '+str((cx,cz)))
  return p
 @lru_cache(maxsize=64)
 def states(cx,cz):return raw_states(packet(cx,cz))
 def cell(p):
  x,y,z=p;return states(x//16,z//16).get((x%16,y,z%16),{'Name':'minecraft:air'})
 return cell,packet,states
def verify(old,current,staged):
 need(digest(old.read_bytes())==OLD and digest(current.read_bytes())==CURRENT,'wrong exact archives')
 need(digest(staged.read_bytes())==STAGED,'wrong exact OFF staged package')
 with ZipFile(current) as geometry,ZipFile(staged) as package:
  names=[n for n in geometry.namelist() if n.startswith('region/') and n.endswith('.mca')]
  prefix='ORIGINS-Staged-Late-Commercial-OFF/'
  need(len(names)==55 and set(prefix+n for n in names)==set(n for n in package.namelist() if n.startswith(prefix+'region/') and n.endswith('.mca')),'stage native region roster')
  need(all(geometry.read(n)==package.read(prefix+n) for n in names),'stage native region differs')
 sites=roster();rows=[]
 with ZipFile(old) as a,ZipFile(current) as b:
  before,ap,ast=geom(a);after,bp,bst=geom(b)
  for f,site in sites.items():
   cells=site['cells'];witness=[];mismatch=[]
   for p,expected in sorted(cells.items()):
    x,y=before(p),after(p)
    if x!=y or (expected!='*exact_previous*' and x['Name']!=expected) or (expected=='*exact_previous*' and x['Name']=='minecraft:air'):
     mismatch.append({'cell':p,'expected':expected,'old':x,'current':y})
    witness.append([list(p),x])
   x,y,z=site['bed'];chunks={(u//16,v//16) for u,v in [(p[0],p[2]) for p in cells]}
   chunks|={(u,v) for u in range((x-8)//16,(x+8)//16+1) for v in range((z-8)//16,(z+8)//16+1)}
   altered=[]
   for cx,cz in sorted(chunks):
    if ap(cx,cz)==bp(cx,cz):continue
    ox,nx=ast(cx,cz),bst(cx,cz)
    changed=[]
    for p in sorted(ox.keys()|nx.keys()):
     av,bv=ox.get(p),nx.get(p)
     if av==bv:continue
     gp=(16*cx+p[0],p[1],16*cz+p[2])
     need(gp not in cells,'protected covered cell altered')
     changed.append({'cell':gp,'before':av,'after':bv})
    altered.append({'chunk':[cx,cz],'rawChangedCells':changed})
   r=f'region/r.{x//512}.{z//512}.mca'
   rows.append(dict(family=f,bed=site['bed'],observer=site['observer'],nativeRegion=r,oldRegionSha256=digest(a.read(r)),regionSha256=digest(b.read(r)),uniqueCells=len(cells),cellWitness=digest(json.dumps(witness,separators=(',',':'),sort_keys=True).encode()),protectedChunks=len(chunks),changedLocalPackets=altered,mismatches=mismatch,compatible=not mismatch))
 return dict(archive=CURRENT,staged=STAGED,stagedExactRegionFiles=55,previous=OLD,sites=rows,excluded=['F027 separate sibling'],nativeApproved=False,migration=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('old','current','staged'):p.add_argument(n,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),indent=2))
