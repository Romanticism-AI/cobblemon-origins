"""Exact 31db commercial habitat additions, independently traced dry exits and stock species. OFF."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from fractions import Fraction as F
from argparse import ArgumentParser
import sys,json
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/p) for p in ('platform','continental','moltres','qa','wildlife')]
from offline_anvil import parse_chunk
from galespine_lee_spall import records,payload
from verify_leegrass_final_meadow import raw_states
from outwash_starter_habitats import sense,voxels_between
from dove_gully_native_join import stance_graph,walk,reconstruct
# Source hashes are from the actual physical authored candidates.
ARCHIVE='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
STAGED='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
MOD='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
SITES=(
 ('F064','Bagon',3,'Moltres',3,9,'02ae1411fbd560395d763241790973cac28e28560cdf3b2e9bd986392c18b979','region/r.-1.4.mca','c7c19317583c6d77171584e471c1ca915406d463343e954da241c34ecd6344a3',(-263,172,2137),(-269,170,2140),(-265,172,2137),(-265,172,2136),(-270,169,2143),(-266,169,2147),(4,10),'andesite','angry_villager'),
 ('F030','Vanillite',5,'Articuno',1,8,'9b3f74f904ce5b8b214d896c21bc734259c7708675cc3c64fc84d76878723abc','region/r.-3.-5.mca','c71395733b7eb09b26cfec77f5db79b6eefa5a7ad75f16bc2eb4f0871b13d482',(-1480,151,-2299),(-1475,152,-2303),(-1478,152,-2299),(-1477,152,-2299),(-1469,154,-2305),(-1470,153,-2301),(8,7),'packed_ice','snowflake'),
 ('F046','Machop',1,'Zapdos',2,5,'264547f886991524bc74709b55372c2c9decde4daca1deaf92c3b19b5c10ff9d','region/r.3.1.mca','ebd952809dd7d21babaee4966125c87aafdbadd6866abdc23480630ceaa6c28e',(2005,81,966),(2005,81,958),(2005,81,962),(2005,81,961),(2004,80,941),(2008,78,942),(18,19),'andesite','happy_villager'))
def dig(raw):return sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def verify(archive,staged,mod,catalog,sources):
 for p,pin in ((archive,ARCHIVE),(staged,STAGED),(mod,MOD),(catalog,CAT)):need(dig(p.read_bytes())==pin,'exact source mismatch '+p.name)
 registry=json.loads(catalog.read_bytes())['registry'];out=[]
 with ZipFile(archive) as geometry,ZipFile(staged) as package,ZipFile(mod) as stock:
  for row,source in zip(SITES,sources,strict=True):
   family,name,gen,realm,realmId,level,parent,region,regionPin,bed,observer,cue,exit,one,two,lengths,floor,particle=row
   need(dig(source.read_bytes())==parent,'wrong exact authored source')
   raw=geometry.read(region);need(dig(raw)==regionPin and package.read('ORIGINS-Staged-Late-Commercial-OFF/'+region)==raw,'wrong staged native region')
   with ZipFile(source) as src:need(src.read(region)==raw,'whole authored native region differs')
   x,y,z=bed;rx,rz=x//512,z//512;blocks={};rawCells={}
   for i,p in records(raw).items():
    cx,cz=rx*32+i%32,rz*32+i//32
    if abs(cx-x//16)>3 or abs(cz-z//16)>3:continue
    for (lx,ly,lz),state in raw_states(p).items():rawCells[cx*16+lx,ly,cz*16+lz]=state
    for (lx,ly,lz),m in parse_chunk(payload(p),cx,cz,persistent_spruce=True,wetland_plants=True,cook_plants=True,extra_dry={'moss_block'}).items():
     blocks[cx*16+lx,ly,cz*16+lz]=m
   def air(p):return rawCells.get(p,{'Name':'minecraft:air'})=={'Name':'minecraft:air'}
   def tread(t):
    a,b,c=t;m=blocks.get((a,b-1,c));need(m and rawCells.get((a,b-1,c),{}).get('Name')==m and all(air((a,b+i,c)) for i in range(3)),'no three-air tread '+str(t));return [*t,m]
   bedpad=[(a,y,c) for a in range(x-1,x+2) for c in range(z-1,z+2)]
   need(all(tread(t)[3]=='minecraft:'+floor for t in bedpad),'wrong species pad')
   normalized={p:('tuff' if k in ('minecraft:moss_block','minecraft:podzol') else k.removeprefix('minecraft:')) for p,k in blocks.items() if k not in ('minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom')}
   stances=stance_graph(normalized);prev,_=walk(normalized,stances,observer);first=reconstruct(prev,one)
   prev,_=walk(normalized,stances,observer,set(first[1:]));second=reconstruct(prev,two)
   need((len(first)-1,len(second)-1)==lengths and not(set(first[1:])&set(second[1:])),'wrong independent exits')
   need(abs(cue[0]-exit[0])+abs(cue[2]-exit[2])==1 and abs(cue[1]-exit[1])<=1,'no nearby dry cardinal escape')
   for origin in (cue,exit):
    prev,dist=walk(normalized,stances,origin);need(observer in dist,'cue escape disconnected from observer')
   rays=list(dict.fromkeys(p for t in (observer,cue,exit) for p in sense(t,bed)[1]))
   if family in ('F030','F046'):
    # Precisely model lowered sneaking eye as well as both actual hover sight samples.
    for t in (observer,cue,exit):
     for eyeHeight in (F(127,100),F(162,100)):
      for targetHeight in ((F(13,10),) if family=='F030' else (F(2,5),)):
       eye=(t[0]+F(1,2),t[1]+eyeHeight,t[2]+F(1,2))
       target=(x+F(1,2),y+targetHeight,z+F(1,2))
       rays.extend(p for p in voxels_between(eye,target) if p not in rays)
   need(all(air(p) for p in rays),'blocked positive eye/hover ray '+family+str([p for p in rays if not air(p)]))
   specie=json.loads(stock.read(f'data/cobblemon/species/generation{gen}/{name.lower()}.json'));review=next(r for r in registry if r['id']==family)
   need(specie['name']==name and specie['implemented'] and review['species']==name and realm in review['realms'] and review['approval']=='agent_reviewed','wrong exact species status')
   cry=f'assets/cobblemon/sounds/pokemon/{name.lower()}/{name.lower()}_cry.ogg'
   hover=family=='F030';need(not hover or specie['behaviour']['moving']['fly']['canFly'] and not specie['behaviour']['moving']['walk']['canWalk'],'wrong native hover policy')
   protected=[tread(t) for t in dict.fromkeys([observer,cue,exit,*bedpad,*first,*second])]
   out.append(dict(family=family,species=name,realm=realm,realmId=realmId,level=level,region=region,regionSha=regionPin,exactAuthoredSource=parent,wholeNativeRegionExact=True,approval='agent_reviewed_not_authority',bed=bed,observer=observer,cue=cue,exit=exit,dualRetreats=[first,second],treads=protected,rays=rays,nativeHitbox=specie['hitbox'],nativeScale=specie['baseScale'],hover=hover,stockCrySha=dig(stock.read(cry)),particle=particle))
 return dict(archive=ARCHIVE,staged=STAGED,sites=out,live=False,installed=False,visualApproval=False)
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('archive','staged','mod','catalog'):p.add_argument(n,type=Path)
 p.add_argument('sources',nargs=3,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),indent=2))
