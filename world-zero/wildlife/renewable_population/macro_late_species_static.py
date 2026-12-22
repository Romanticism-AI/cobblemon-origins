"""Actual late-landmark native body/shore witness; flying-only roots remain held."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,math
from macro_water_species_candidates import h,need,read,air,wet,body_cells,canray,MOD,PREV
GEO='dcc5d17d8b53bb4549a5f59899e5e07e9d8833e19f477cb1f9fcf095494d5de0'
NATIVE='0f5238dfe7961c0dd47f7d49b886689c794ffd1ad4fb434f6bde309cf712a74b'
TOPO='5c23ca73a0ae7294076f35add1f6740876553e7a5121d0a39188c590d96ab383'
def build(archive,native,topology,prior,mod):
 from verify_signed_population_late_commercial_map import geom
 read(archive,GEO);r=json.loads(read(native,NATIVE));q=json.loads(read(topology,TOPO));old=json.loads(read(prior,PREV));read(mod,MOD)
 need(r['archive']==q['archive']=='04fc79178b43d8bd1c9594a9ff4e90af369bcfef5d1e5eb71b1f771ba345f56b' and q['allPrior42Habitat144Broad18Macro32Preserved'] is True,'wrong late-site proof')
 rows=[];old={x['family']:x for x in old['rows']}
 with ZipFile(archive) as g,ZipFile(mod) as z:
  cell,_,_=geom(g)
  for name,s in sorted(q['actualLateSiteProof'].items()):
   root=s['candidateRoot'];p=old[root];matches=[c for c in p['canonicalPlacements'] if c['realm'].lower()==s['realm'] and int(c['level'])==s['level']];need(len(matches)==1,'wrong canonical realm/level')
   raw=z.read(p['speciesNativePath']);j=json.loads(raw);need(h(raw)==p['speciesNativeSha256'] and j['behaviour']['moving']==p['nativeDeclaredMoving'],'actual declared body source changed')
   x,y,z0=s['actualBed'];o=s['actualObserver'];w=p['declaredBody']['conservativeWidth'];ht=p['declaredBody']['conservativeHeight'];center=(x+.5,y,z0+.5)
   moving=j['behaviour']['moving'];ground=moving.get('walk',{}).get('canWalk',True) is not False
   swept=body_cells(*center,w,ht);room=[(x+dx,y+dy,z0+dz) for dx in (-1,0,1) for dz in (-1,0,1) for dy in (0,1,2)]
   base=[(x+dx,y-1,z0+dz) for dx in (-1,0,1) for dz in (-1,0,1)]
   supports={(xx,y-1,zz) for xx,yy,zz in swept if yy==y}
   need(all(air(cell(t)) for t in set(swept+room)) and all(not air(cell(t)) and not wet(cell(t)) and cell(t)['Name']!='minecraft:lava' for t in supports),'late body/room or actual body floor changed '+root)
   eye=(o[0]+.5,o[1]+1.62,o[2]+.5);target=(center[0],y+ht*.6,center[2])
   ray=canray(cell,eye,target)
   need(ray,'sampled ray blocked '+root)
   rows.append({'family':root,'species':p['species'],'canonical':matches[0],'canonicalApproval':p['canonicalApproval'],'landmark':name,'nativeBed':s['actualBed'],'nativeObserver':o,'dryPathSteps':s['actualBedObserverDrySteps'],'exactBodyAndSupportRaw':[[t,cell(t)] for t in sorted(set(swept+room+base))],'nativeSpeciesSha256':p['speciesNativeSha256'],'actualBodySupportCount':len(supports),'neighborFloorSameYCount':sum(not air(cell(t)) and not wet(cell(t)) for t in base),'actualBboxRecheckRequired':True,'staticGroundCandidate':ground,'nativeFlyOnlyHeld':not ground,'nativeFlightContainmentProven':False,'sampledRayClear':ray,'nativePopulationApproved':False,'runtimeActivated':False})
 return {'schema':'origins/macro-late-species-static/1','geometry':GEO,'physicalLandmarkBeds':len(rows),'newStaticGroundBeds':sum(x['staticGroundCandidate'] for x in rows),'flyOnlyHolds':sum(x['nativeFlyOnlyHeld'] for x in rows),'nativeActiveNewBeds':0,'rows':rows,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('archive','native','topology','prior','mod'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
