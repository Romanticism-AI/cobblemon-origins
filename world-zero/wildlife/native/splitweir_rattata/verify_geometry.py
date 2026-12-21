"""Independent actual combined Split Weir F006 bed, western hit lane and east retreat."""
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
COMBINED='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
LEAF='eacc6d94645c2933a56fef3f3b5e7d17bf8eb099a72238f7676aeb9a8084ff2c'
REGION='region/r.-2.1.mca';PIN='dc897bef0973da669a406ec7e4f9c13581b2d98881e7a4d09fde6345d62053f7'
BED=(-837,91,687);OBSERVER=(-843,93,685);HITS=((-839,91,687),(-838,91,687));REFUGE=((-836,91,687),(-835,91,687))
def digest(v):return sha256(v).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def verify(archive,leaf,mod,catalog):
 need(digest(archive.read_bytes())==COMBINED and digest(leaf.read_bytes())==LEAF,'wrong scope')
 need(digest(mod.read_bytes())=='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978','wrong stock mod')
 need(digest(catalog.read_bytes())=='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2','wrong roster')
 row=next(r for r in json.loads(catalog.read_bytes())['registry'] if r['id']=='F006')
 need(row['species']=='Rattata' and 'Moltres' in row['realms'] and row['approval']=='user_approved','wrong root approval')
 with ZipFile(archive) as a,ZipFile(leaf) as b:
  raw=a.read(REGION);need(raw==b.read(REGION) and digest(raw)==PIN,'wrong region identity')
  w={}
  for i,v in records(raw).items():
   cx,cz=-64+i%32,32+i//32
   if not (-54<=cx<=-52 and 42<=cz<=43):continue
   for (x,y,z),m in parse_chunk(payload(v),cx,cz,persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'}).items():w[cx*16+x,y,cz*16+z]=m
 def tread(t):
  x,y,z=t;m=w.get((x,y-1,z));need(m and all((x,y+i,z) not in w for i in range(3)),'blocked '+str(t));return [*t,m]
 pad=tuple((x,91,z) for x in range(-838,-835) for z in range(686,689))
 treads=[tread(t) for t in dict.fromkeys((OBSERVER,*pad,*HITS,*REFUGE))]
 need(all(tread(p)[3]=='minecraft:clay' for p in pad),'wrong native bed')
 need([tread(t)[3] for t in (*HITS,BED,*REFUGE)]==['minecraft:terracotta','minecraft:clay','minecraft:clay','minecraft:clay','minecraft:terracotta'],'wrong hit/escape floor')
 rays=tuple(dict.fromkeys(v for t in (OBSERVER,*HITS) for v in sense(t,BED)[1]))
 need(not any(r in w for r in rays),'blocked native approach ray')
 for p,q in zip((BED,*REFUGE),REFUGE):need(dist(p,q)==1,'non-cardinal retreat')
 with ZipFile(mod) as z:
  stock=json.loads(z.read('data/cobblemon/species/generation1/rattata.json'))
  need(stock['name']=='Rattata' and stock['implemented'] and stock['hitbox']['width']==.6 and stock['hitbox']['height']==.5 and stock['baseScale']==.8,'wrong stock species')
  cry='assets/cobblemon/sounds/pokemon/rattata/rattata_cry.ogg';cry_sha=digest(z.read(cry))
 return dict(archive=COMBINED,sourceLeaf=LEAF,region=PIN,root='F006',stockModSha256=digest(mod.read_bytes()),species='Rattata',nativeLevel=1,bed=BED,observer=OBSERVER,westHitStances=HITS,eastRetreat=REFUGE,exactTreads=treads,rayCells=rays,stockHitbox=stock['hitbox'],stockScale=stock['baseScale'],stockCry=cry,stockCrySha256=cry_sha,live=False,installed=False,visualApproval=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('archive','leaf','mod','catalog'):p.add_argument(n,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),indent=2))
