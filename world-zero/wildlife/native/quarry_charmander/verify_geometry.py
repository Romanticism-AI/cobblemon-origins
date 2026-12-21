"""Exact Warm Lee V3 Charmander candidate local thermal border and one-cardinal escape."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from math import dist
import json,sys
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/p) for p in ('platform','continental','wildlife','qa')]
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from outwash_starter_habitats import sense
ARCHIVE='9764d7ed7df2bd201c7c012c21eed23cf6515a9ffcb76f291f035f1922533bcc'
COMMERCIAL='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
STAGED='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
PARENT='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
REGION='region/r.-4.3.mca';PIN='21957604daba490af02eaea63c271bb9684c59eabd483db002ad73eb0c91c99f'
BED=(-2004,77,1609);OBSERVER=(-2009,78,1605)
CONTACT=tuple((-2006,78,z) for z in range(1608,1611))
EXIT=tuple((-2007,78,z) for z in range(1608,1611))
def digest(v):return sha256(v).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def verify(archive,parent,mod,catalog):
 need(digest(archive.read_bytes())==ARCHIVE and digest(parent.read_bytes())==PARENT,'wrong exact scope')
 need(digest(mod.read_bytes())=='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978','wrong stock mod')
 need(digest(catalog.read_bytes())=='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2','wrong catalog')
 row=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F065')
 need(row['species']=='Charmander' and 'Moltres' in row['realms'] and row['approval']=='agent_reviewed','wrong review scope')
 with ZipFile(archive) as a,ZipFile(parent) as b:
  raw=a.read(REGION);need(digest(raw)==PIN and {n for n in a.namelist() if n.endswith('.mca') and a.read(n)!=b.read(n)}=={REGION},'wrong direct native region')
  w={}
  for i,v in records(raw).items():
   cx,cz=-128+i%32,96+i//32
   if not(-126<=cx<=-125 and 99<=cz<=101):continue
   for (x,y,z),m in parse_chunk(payload(v),cx,cz,persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'}).items():w[cx*16+x,y,cz*16+z]=m
 def tread(t):
  x,y,z=t;m=w.get((x,y-1,z));need(m and all((x,y+i,z) not in w for i in range(3)),'blocked '+str(t));return [*t,m]
 pad=tuple((x,77,z) for x in range(-2005,-2002) for z in range(1608,1611))
 treads=[tread(t) for t in dict.fromkeys((OBSERVER,*pad,*CONTACT,*EXIT))]
 need(all(tread(p)[3]=='minecraft:smooth_basalt' for p in pad),'wrong smooth native bed')
 rays=tuple(dict.fromkeys(v for t in (OBSERVER,*CONTACT) for v in sense(t,BED)[1]))
 need(not any(r in w for r in rays),'blocked native eye ray')
 for p,q in zip(CONTACT,EXIT):need(dist(p,q)==1,'not a dry cardinal exit')
 with ZipFile(mod) as z:
  stock=json.loads(z.read('data/cobblemon/species/generation1/charmander.json'))
  need(stock['name']=='Charmander' and stock['implemented'] and stock['hitbox']['width']==.8 and stock['hitbox']['height']==1.3 and stock['baseScale']==.625,'wrong stock species')
  cry='assets/cobblemon/sounds/pokemon/charmander/charmander_cry.ogg';cry_sha=digest(z.read(cry))
 return dict(archive=ARCHIVE,parent=PARENT,region=PIN,root='F065',approval='agent_reviewed_not_authority',species='Charmander',nativeLevel=4,bed=BED,observer=OBSERVER,contact=CONTACT,oneCardinalExit=EXIT,exactTreads=treads,rayCells=rays,stockHitbox=stock['hitbox'],stockScale=stock['baseScale'],stockCry=cry,stockCrySha256=cry_sha,live=False,installed=False,visualApproval=False)
def verify_commercial(archive,parent,mod,catalog,commercial,staged):
 proof=verify(archive,parent,mod,catalog)
 need(digest(commercial.read_bytes())==COMMERCIAL and digest(staged.read_bytes())==STAGED,'wrong exact commercial successor or package')
 with ZipFile(archive) as source,ZipFile(commercial) as final,ZipFile(staged) as package:
  native=source.read(REGION)
  need(native==final.read(REGION)==package.read('ORIGINS-Staged-Late-Commercial-OFF/'+REGION),'F065 exact native region changed')
  changed=[n for n in source.namelist() if n.endswith('.mca') and source.read(n)!=final.read(n)]
 return dict(proof,archive=COMMERCIAL,exactSource=ARCHIVE,staged=STAGED,wholeNativeRegionByteExact=True,otherChangedRegions=changed)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('archive','parent','mod','catalog'):p.add_argument(n,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),indent=2))
