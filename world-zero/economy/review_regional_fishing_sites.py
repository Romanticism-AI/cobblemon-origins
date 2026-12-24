"""Exact OFF regional fishing physical review against corrected native candidate.
No legacy pin migration, population allocation, native spawning, award or
visual approval. Static body fit and dry cast banks are independently checked.
"""
from pathlib import Path
from zipfile import ZipFile
from fractions import Fraction as F
from hashlib import sha256
from argparse import ArgumentParser
import json,sys,math
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','economy','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno')]
from main_route_rock_relief import local,solids
from verify_macro_late_landmarks import ray,native_dry_graph,distances
from macro_native_landmass_build import records,region
from offline_anvil import MOLTRES_COOL_POOLS,MACRO_HABITAT_POOLS,REEDLOCK_SEDGE_POOL,macro_pool_columns,macro_pool_cells
from corrected_fishing_source import CATALOG
ARCHIVE='e5494ae5ba44dad4bafcf77a896cf494a04aa126cee4f57f11e6bd153e1b707c';COBBLEMON='77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978'
WATER={'Name':'minecraft:water','Properties':{'level':'0'}};AIR={'Name':'minecraft:air'}
def h(v):return sha256(v).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def eye(p):return (F(2*p[0]+1,2),F(p[1]*100+162,100),F(2*p[2]+1,2))
def sourced(arc,raw,states):
 out={}
 for x,y,z in states:
  n=region(x//16,z//16);r=out.setdefault(n,{'regionSha':None,'packets':{}})
  if r['regionSha'] is None:r['regionSha']=h(arc.read(n))
  k=(x//16)%32+32*((z//16)%32)
  if str(k) not in r['packets']:r['packets'][str(k)]=h(records(arc.read(n))[k])
 return out
def digest(path):
 with path.open('rb') as f:
  s=sha256()
  for b in iter(lambda:f.read(1024**2),b''):s.update(b)
  return s.hexdigest()
def review(archive,catalog,cobblemon):
 need(digest(archive)==ARCHIVE and digest(catalog)==CATALOG and digest(cobblemon)==COBBLEMON,'exact separate corrected candidate/catalog/native mod inputs')
 c={r['id']:r for r in json.loads(catalog.read_bytes())['registry']}
 macro=json.loads((W/'qa/evidence/Dec22-Macro-Five-Water-Species-Static-OFF.json').read_bytes());reed=json.loads((W/'qa/evidence/Dec23-Reedlock-Sedge-Backswale-OFF.json').read_bytes())['site']['actualWetHabitat']
 specs={s[0]:s for s in (*MOLTRES_COOL_POOLS,*MACRO_HABITAT_POOLS,REEDLOCK_SEDGE_POOL)}
 requests=[]
 for name,family in (('Willowreed Oxbow','F003'),('Scoria Cistern Runoff','F003'),('Redwash Mineral Spring','F005')):
  a=next(r for r in macro['rows'] if r['pool']==name and r['family']==family);b=a['bodyEnvelope'];requests.append((name,family,a['canonical'],b['feetCenter'],b['width'],b['height'],tuple(b['observerFeet']),a['nativeSpeciesSha256'],b['conservativeEnvelopeCells']))
 for r in reed['speciesStaticRows']:
  if r['family']!='F005':continue
  body=r['declaredBody'];x,y,z=r['actualWaterBodyFeetModel'];requests.append(('Reedlock Sedge Backswale',r['family'],r['canonicalPlacement'],(x+.5,y+.05,z+.5),body['conservativeWidth'],body['conservativeHeight'],tuple(reed['actualDryObserverFeet']),r['releasedSpeciesSha256'],reed['actualSourceWaterEnvelope']))
 results=[]
 with ZipFile(archive) as arc,ZipFile(cobblemon) as mod:
  native_species={h(mod.read(p)):p for p in mod.namelist() if p.startswith('data/cobblemon/species/') and p.endswith('.json')}
  for name,family,canon,body,width,height,observer,sha,prior in requests:
   r=c[family];need(r['approval']=='user_approved' and 'Water' in r['types'] and canon['realm'] in r['realms'] and sha in native_species,'exact current approved Water root / species native bytes')
   spec=specs[name];_,X,Y,Z,_=spec;raw=local(arc,X,Z);actual=lambda p:raw.get(tuple(p),AIR);pool=macro_pool_cells(spec);columns=macro_pool_columns(spec)
   need(all(actual(p)==WATER for p in pool),'actual exact scoped source water changed')
   for p,v in prior:need(actual(p)==v,'historical native body/water envelope changed')
   bx,by,bz=map(lambda v:F(str(v)),body);w=F(str(width));ht=F(str(height));footprint={(x,y,z) for x in range(math.floor(bx-w/2),math.ceil(bx+w/2)) for y in range(math.floor(by),math.ceil(by+ht)) for z in range(math.floor(bz-w/2),math.ceil(bz+w/2))}
   # Water Pokémon's model can naturally reach air above the pool; all
   # occupied blocks must be water or air, with no solid collision.
   need(footprint and all(actual(p) in (WATER,AIR) for p in footprint) and any(actual(p)==WATER for p in footprint),'native water model intersects a real solid or dry site')
   cx,cz=math.floor(bx),math.floor(bz);surface=(cx,Y,cz);safety={(cx+dx,y,cz+dz) for dx in (-1,0,1) for dz in (-1,0,1) for y in (Y-1,Y)}
   need(all(actual(p)==WATER for p in safety) and actual((cx,Y+1,cz))==AIR,'actual 3×3×2 water and free overhead')
   graph=native_dry_graph(solids(raw));need(observer in graph,'actual historical approach stance no longer dry');steps=distances(graph,observer)
   physical={p:m for p,m in solids(raw).items() if m!='minecraft:water'}
   target=(F(2*cx+1,2),F(Y*100+95,100),F(2*cz+1,2));banks=[]
   for p,d in steps.items():
    x,y,z=p
    if (x,z) in columns or not Y+1<=y<=Y+4 or not any((x+i,z+j) in columns for i,j in ((1,0),(-1,0),(0,1),(0,-1))):continue
    dist=math.dist(eye(p),target)
    if not 2.0<=dist<=8 or ray(physical,eye(p),target):continue
    if actual((x,y,z))!=AIR or actual((x,y+1,z))!=AIR or actual((x,y-1,z)) in (AIR,WATER):continue
    banks.append((d,round(dist,4),p))
   banks.sort();need(len(banks)>=2,'two concrete dry reachable banks with clear cast line missing')
   first=banks[0];second=next((b for b in banks[1:] if math.dist(b[2],first[2])>=1),None);need(second is not None,'duplicate dry cast bank')
   guards=safety|footprint|{surface,(cx,Y+1,cz)}
   for d,dist,(x,y,z) in (first,second):guards|={(x,y-1,z),(x,y,z),(x,y+1,z)}
   results.append(dict(name=name,realm=canon['realm'],district=canon['district'],family=family,species=r['species'],level=int(canon['level']),canonicalRootApproval=r['approval'],canonicalTemperament=canon.get('temperament'),speciesNativePath=native_species[sha],speciesNativeSha=sha,actualWaterColumns=len(columns),actualWaterSourceCells=len(pool),actualCastTarget=[cx+.5,Y+.95,cz+.5],staticBodyFeet=body,actualObserver=observer,actualDryBankCandidates=len(banks),selectedBanks=[dict(feet=b[2],observerDrySteps=b[0],clearEyeDistance=b[1],exactRationalOcclusion=False) for b in (first,second)],nativeGuardStates=[[p,actual(p)] for p in sorted(guards)],regionPackets=sourced(arc,raw,guards),proposedOnly=dict(sharedOneActiveSpecimen=True,terminalCooldownTicks=600,successfulNativeLandingXP=8,ordinaryFish=False),nativeFishingApproved=False,nativeSpawnApproved=False))
 return dict(schema='origins/independent-regional-fishing-sites-physical-review/1',archive=ARCHIVE,catalog=CATALOG,cobblemon=COBBLEMON,sites=results,stage33AuthorityRepinned=False,paidAuthority=False,runtimeActivated=False,visualApproval=False)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--catalog',type=Path,required=True);p.add_argument('--cobblemon',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();value=review(a.archive,a.catalog,a.cobblemon);a.out.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n');print([(r['name'],r['species'],r['level'],r['actualDryBankCandidates'],r['selectedBanks']) for r in value['sites']])
