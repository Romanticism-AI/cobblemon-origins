"""Explicit future alternative field-combat feasibility review for a Zapdos
Guardian with lawful F041 Duskull. No change to original 40/72, no automatic
field registry activation, no stock battle/capture/reward inference.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import hashlib,json,math
from corrected_beldum_hover_geometry import ARCHIVE,MOD,E,raw,need,h
from corrected_duskull_weatherhouse_geometry import build as duskull_geometry
W=Path(__file__).resolve().parents[2]
BASE='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
DUSKULL_PROOF='914de1d331a4f4ae58e69263c2265e5ad23c59c3d46bd66dd9e5a699134a5c44'
FIELD_V1='8f4afc50b32aa92a023cdea767f68288d2fd517941d2ccb58f1aeaf43dd6139e'
CURVE='335597d75c02531130f2c3f94e0bef672f1b7fa9c1eca8a405c581a570ab58de'
STOCK_PROOF='f5bb4ec929d33883da7910c08d5ea4d6ee81f0a37b073458b856d697c395626b'
def build(archive,mod):
 raw(archive,ARCHIVE);raw(mod,MOD)
 base=json.loads(raw(E/'Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json',BASE))
 old=json.loads(raw(W/'wildlife/corrected-field-combat-slot-review.json',FIELD_V1));need(old['site']['realm']=='Articuno' and old['site']['slot']=='frostpine-hollow/bed-01','old alternate scope changed')
 proof=json.loads(raw(E/'Dec23-Duskull-East-Weatherhouse-Hover-Geometry-OFF.json',DUSKULL_PROOF));need(json.loads(json.dumps(duskull_geometry(archive,mod)))==proof,'independent Duskull east Anvil proof not reproducible')
 row=proof['row'];need(row['stockFly'] and not row['stockWalk'] and row['realm']=='Zapdos' and row['family']=='F041' and row['level']==7 and proof['nativeCaptureApproved'] is False,'actual Duskull lawful future candidate only')
 old72=json.loads((W/'wildlife/renewable_population/seventy_two_slots_candidate.json').read_bytes());need(any(r['family']=='F041' and r['realms']==['Zapdos'] for r in old72['rootFamiliesStillNeedEcologicalRotation']) and old72['realmBedCounts']=={'Articuno':24,'Moltres':24,'Zapdos':24},'actual Duskull absent original 72; future rotation required')
 roots=json.loads((W/'equipment/corrected_signature_coverage.json').read_bytes())['roots'];need({r['role'] for r in roots['F041']}=={'Guardian'},'wrong F041 class motif')
 candidate=[r for r in base['rows'] if r['disposition']=='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE' and r['realm']=='Zapdos' and r['level']==7]
 need(len(candidate)==7,'changed static original candidate cohort')
 target=min(candidate,key=lambda r:math.dist(r['bed'],row['historicalDryBed']))
 need(target['slot']=='galespine-croagunk-2/bed-01' and target['family']=='F039' and target['regionalMilestoneFloor']==6 and target['characterLevelFloor']==7 and target['declaredGroundLocomotion'] and not target['declaredFlying'],'target must be actual same-level existing ground seat')
 with ZipFile(archive) as z,ZipFile(mod) as m:
  need(h(z.read(target['nativeRegion']))==target['regionSha'],'target original region raw bytes changed; exact future scope hold')
  source=m.read('data/cobblemon/species/generation4/croagunk.json');need(h(source)==target['nativeSpeciesSha256'],'wrong released target species')
 raw(W/'wildlife/bond/root_policy/corrected_combat_base_curve_v2.tsv',CURVE)
 stock=json.loads(raw(E/'Dec23-Zapdos-Field-Successor-Stock-GameTest-OFF.json',STOCK_PROOF))
 measured=stock['actualStockSample'];need(stock['actualGameTestServerExecuted'] and stock['curveSha256']==CURVE and stock['nativeFieldAbilityObserved'] is False and stock['nativeAuthenticationObserved'] is False and stock['stockBalanceRatified'] is False and measured['species']==target['species'] and measured['level']==7 and measured['candidateGazeMilliDamage']==1487 and measured['duskullFly'] is True and measured['duskullWalk'] is False and measured['fieldMaxHp']==9 and measured['pokemonMaxHp']==24 and measured['pokemonBefore']==measured['pokemonAfter'],'actual isolated stock GameTest proof mismatch')
 return {'schema':'origins/corrected-zapdos-field-combat-successor-review/1','modeProposal':'field-combat-zapdos-review-v2','basePhysicalPolicySha':BASE,'priorIndependentFieldPolicySha':FIELD_V1,'priorFieldScopeUnchanged':True,'originalDeploymentGeometry':base['geometry'],'reviewedDescendantGeometry':ARCHIVE,'fieldTargetExactOriginalRegionBytesUnchanged':True,'originalStaticPhysicalSeats':40,'originalWorldPopulationBeds':72,'originalRealmBedCounts':old72['realmBedCounts'],'approval':False,'nativeActivation':False,'rewardsApproved':False,'stockBattleModeAllowed':False,'captureModeAllowed':False,'fieldModeRegistryInstalled':False,'signedPopulationPolicyChanged':False,'sourceDuskull':{'family':'F041','species':'cobblemon:duskull','realm':'Zapdos','requiredBondRole':'Guardian','affinity':'ghost','level':7,'actualHoverGeometryReceiptSha':DUSKULL_PROOF,'actualRawWitnessSha':row['allExactRawSha256'],'observer':row['observerFeet'],'nativeHoverStart':row['start'],'continuousSweptAirCells':len(row['continuousSweptAirCells']),'continuousLowerClearanceCells':len(row['continuousLowerClearanceCells']),'continuousRayTriangleCells':len(row['continuousRayTriangleCells']),'completeRoofColumns':row['completeRoofColumns'],'actualDryWithdrawalEdges':row['withdrawalEdges'],'separateLawfulCaptureRequired':True,'nativeCaptureApproved':False,'currentlyAvailableInOriginal72':False},'targetExactOldStaticRow':target,'straightLineBedDistanceBlocks':round(math.dist(target['bed'],row['historicalDryBed']),3),'walkDistanceProven':False,'fieldCandidate':{'curveSha':CURVE,'level7MilliB':1750,'level7GazePercent':85,'gearNeutralNominalGazeMilliHp':1487,'nativeStockHealthSampleVerified':True,'nativeStockGameTestReceiptSha256':STOCK_PROOF,'actualNativeStockSample':measured,'nominalGearNeutralHitCount':math.ceil(measured['fieldMaxHp']/measured['actualStockOperandHp']),'actualAuthenticatedAbilityTestVerified':False,'stockBalanceRatified':False,'nativeActionAndTerminalOnly':True},'requiredBeforeActivation':['Separately reviewed Duskull aerial containment native movement and capture host, exact native body/light/saved absence, no Dreepy west handoff or old ground-role alias.','Explicit realm-matched ecological rotation/capacity successor; F041 was absent 72 and may not silently create a 73rd bed.','Authenticated actual owned standard F041 with selected Guardian Ghost Bond and earned L7+ / regional milestone6 on Zapdos, no synthetic auth or free specimen.','Independent new field mode/policy signature and native implementation; same global physical generation and identity seat for existing F039 target; no parallel ordinary/capture on that bed.','Exact descendant deployment/route/physical receipt review before scope repin; old frozen Articuno field pilot remains unchanged.','Actual authenticated field gameplay/terminal/saved absence proof (stock-only Croagunk and Duskull native body GameTest passed); no drop/XP/capture weakening without separate authority.']}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('mod',type=Path);p.add_argument('out',type=Path);a=p.parse_args();r=build(a.archive,a.mod);a.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print('Zapdos future field successor:',r['targetExactOldStaticRow']['slot'],r['straightLineBedDistanceBlocks'],'blocks straight-line; OFF')
