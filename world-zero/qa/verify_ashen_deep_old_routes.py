"""Exact old native graph before/after capstone cave additions; no candidate repin."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from array import array
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
import verify_graded_corridor_entrances as v3
from verify_early_nursery_world_combined import nursery_opts,PREVIOUS_BROAD,EARLY
from verify_broad_corridor_landforms import CENTRAL,RIME_SHORE,RIME_OBS,SHROOMISH,MARSH_OBS,OFF,PASSABLE
from macro_native_landmass_build import records,payload,h,need
from offline_anvil import parse_chunk
from ashen_crown_deep_ecology import OLD,BASE
FULL='8fff88301c74eedfb6d8386ec92e5dd63e080c39b172af67d9fd5d861245d316'
OLDNEW='36bf1562b2f63f800727c6976f231e20be04c594b0ec1eec89f56c11dd5a6acf'
def verify(old,oldnew,candidate,signed,coverage,macro_topology,neutral_topology):
 need(tuple(h(p.read_bytes()) for p in (old,oldnew,candidate))==(OLD,OLDNEW,FULL),'wrong exact original old route source');m=json.loads(macro_topology.read_bytes());nt=json.loads(neutral_topology.read_bytes());need(m['archive']=='44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39' and nt['archive']=='7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f','wrong previous exact route proof')
 v3.FULL=OLD;v3.opts=nursery_opts;g=v3.V3Graph(old);print('exact native old graph loaded',flush=True,file=sys.stderr)
 wp=json.loads(signed.read_bytes())['candidateWaypoints'];sites=json.loads(coverage.read_bytes())['rows'];targets={};known={};origins={}
 with ZipFile(old) as z:
  meta=json.loads(z.read('geometry-receipt.json'));mid=meta['composition']['midCorridorLandformInfill']['realms'];early=meta['composition']['earlyCorridorLandformInfill']['realms']
 allOldGates=set()
 for r in ('articuno','zapdos','moltres'):
  ww=[v for v in wp if v['realm']==r];rr=[v for v in sites if v['realm'].lower()==r];home=next(tuple(v['feet']) for v in ww if v['category']=='sanctuary');origins[r]=home;gates={tuple(p) for v in m['realms'][r]['gateCertificates'].values() for p in v['oldGateVertices']};allOldGates|=gates;dest={n:tuple(p) for n,p in (mid[r]['broadDestinations']|early[r]['broadDestinations']).items()};targets[r]={tuple(v['feet']) for v in ww}|{tuple(v[k]) for v in rr for k in ('bed','observer')}|set(dest.values())|gates
  known[r]={tuple(v['feet']):v['steps_from_sanctuary'] for v in ww}
  for v in rr:known[r][tuple(v['bed'])]=v['homeToBed'];known[r][tuple(v['observer'])]=v['homeToObserver']
  for n,p in dest.items():known[r][p]=(PREVIOUS_BROAD[r]|EARLY[r])[n]
  if r=='articuno':known[r][RIME_SHORE]=3178;known[r][RIME_OBS]=3183;targets[r]|={RIME_SHORE,RIME_OBS}
  if r=='zapdos':known[r][SHROOMISH]=637;known[r][MARSH_OBS]=656;targets[r]|={SHROOMISH,MARSH_OBS}
  print(r,'targets',len(targets[r]),flush=True,file=sys.stderr)
 targets['archive']={tuple(v['feet']) for v in wp}|{(-1289,105,-441),(-1287,105,-440)};known['archive']={tuple(v['feet']):v['steps_from_archive'] for v in wp}|{(-1289,105,-441):1673,(-1287,105,-440):1670};origins['archive']=CENTRAL
 baseline={}
 for r in origins:
  baseline[r]=g.distances(origins[r],targets[r]);need(all(baseline[r][p]==d for p,d in known[r].items()),'baseline signed native route differs');print('prior',r,len(baseline[r]),flush=True,file=sys.stderr)
 with ZipFile(oldnew) as z:
  receipt=json.loads(z.read('geometry-receipt.json'))['composition']['ashenCrownDeepEcology'];changed=set()
  for n,row in receipt['regions'].items():
   rx,rz=map(int,n[9:-4].split('.'));pack=records(z.read(n))
   for i in row['packets']:
    cx,cz=rx*32+i%32,rz*32+i//32;vox=parse_chunk(payload(pack[i]),cx,cz,**nursery_opts(cx,cz));masks=[0]*256;water=[0]*256
    for (x,y,z0),v in vox.items():
     col=x+16*z0
     if v not in PASSABLE|{'minecraft:brown_mushroom'}:masks[col]|=1<<(y+OFF)
     if v=='minecraft:water':water[col]|=1<<(y+1+OFF)
    ids=array('I')
    for mask,forbid in zip(masks,water,strict=True):
     id0=len(g.masks);g.masks.append(mask);g.feet.append((mask<<1)&~mask&~(mask>>1)&~forbid);ids.append(id0)
    g.chunks[cx,cz]=ids;changed.add((cx,cz))
  # Any original macro/neutral old monotone gate path must avoid all
  # actually modified footprint columns; target routes checked separately.
  f={tuple(p) for s in receipt['sites'].values() for p in s['footColumns']}
  certPaths=[v['oldMonotonePath'] for r in m['realms'].values() for v in r['gateCertificates'].values()]
  need(all((p[0],p[2]) not in f for path in certPaths for p in path),'old macro gate monotone path intersects cave')
  caves={tuple(s['bedFeet']) for s in receipt['sites'].values()}|{tuple(s['observerFeet']) for s in receipt['sites'].values()}|{tuple(s['exitFeet']) for s in receipt['sites'].values()}
 after={}
 for r in origins:
  after[r]=g.distances(origins[r],targets[r]|(caves if r=='moltres' else set()));need(all(after[r][p]==d for p,d in baseline[r].items()),'original old route changed '+str(r));print('after',r,len(after[r]),flush=True,file=sys.stderr)
 return {'archive':FULL,'oldGeometryProofArchive':OLDNEW,'actualOldChangedPackets':len(changed),'nativeOldSigned42Habitat144Broad18Exact':True,'allMacroOriginalGateHomeDistancesExact':len(allOldGates),'actualOldRoutesRechecked':sum(map(len,baseline.values())),'actualAshenCaveHomeDrySteps':{str(p):after['moltres'][p] for p in sorted(caves)},'priorMacroGateManhattanCertificatesPreserved':True,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('old','oldnew','candidate','signed','coverage','macro_topology','neutral_topology'):p.add_argument(k,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
