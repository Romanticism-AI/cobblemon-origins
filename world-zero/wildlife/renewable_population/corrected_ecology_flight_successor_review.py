"""Separate review-only replacement allocation after real flight primitives.
Preserves 17 seats per kingdom and 6/6/5 progression seat budget. No live
population, rates, authority, stage or protected old bed roster modification.
"""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json
W=Path(__file__).resolve().parents[2];E=W/'qa/evidence'
PINS={
 'Dec23-Ecology-Balanced-72-and-Conditional-Habitats-OFF.json':'7354185a4cc5a0763997e0c83178dd694e91f0de0d9e27bc26b2c3ddebe4a886',
 'Dec23-Native-Controlled-Flight-Three-Roots-GameTest-OFF.json':'520f6384f8cd7cee21f20a7a81d6a0408a3fbf2650b99c44507269facad22c8e',
 'Dec22-Corrected-Woodland-Flight-Corridors-OFF.json':'5dd1a5520ba17fb51498bfdbd978ddc6f0b987c04f27343dae261a0f5ee0c5ad',
 'Dec23-Beldum-Hover-Geometry-OFF.json':'cd104eb92d7522512715c1e1942830d8f8d5bbd5d194e37c462d23b6dff962f1',
 'Dec23-Reedlock-Sedge-Backswale-OFF.json':'dfa13e7acaa3ab446b6820ea810e5c75964f50170c565ac848099699629856a4'}
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
REALMS=('Articuno','Zapdos','Moltres')
def need(v,m):
 if not v:raise ValueError(m)
def h(b):return sha256(b).hexdigest()
def exact(p,pin):
 b=p.read_bytes();need(h(b)==pin,'wrong exact '+p.name);return json.loads(b)
def build(catalog):
 cat={r['id']:r for r in exact(catalog,CAT)['registry']}
 p=[exact(E/n,pin) for n,pin in PINS.items()];old,native,flight,hover,sedge=p
 need(not old['nativeActivation'] and not native['productionRuntimeMounted'] and not native['nativeAuthenticationObserved'] and len(native['tests'])==4,'wrong proof scope')
 need(native['actualControlledFlightCircuit']['moves']==107 and native['actualHighlandFlightCircuit']['moves']==92 and native['actualNonwalkingHoverCircuit']['moves']==73 and not native['actualNonwalkingHoverCircuit']['landed'],'actual native flight tests missing')
 need(not hover['nativePopulationApproved'] and hover['rows'][0]['geometryCandidate'] and hover['rows'][0]['stockWalk'] is False and not hover['rows'][1]['geometryCandidate'],'hover ecological proof scope')
 wet=sedge['site']['actualWetHabitat'];need(wet['mutuallyExclusiveSeat'] and not wet['nativeSpawnApproved'] and len(wet['speciesStaticRows'])==2 and all(r['actualDryAndTransparentWaterEyeRaysClear'] for r in wet['speciesStaticRows']),'exact one wet seat')
 f={r['family']:r for r in flight['rows']};b={r['slot']:r for r in old['rows']}
 before=old['futureConditionalBalancedReview']['selectedSeats'];selected=list(before);changes=[]
 def replace(oldseat,new):
  ix=[i for i,r in enumerate(selected) if r['physicalSeat']==oldseat];need(len(ix)==1,'wrong review seat '+oldseat)
  r=selected[ix[0]];need((r['realm'],r['band'])==(new['realm'],new['band']),'must preserve regional budget')
  selected[ix[0]]=new;changes.append({'retiredReviewSeat':r,'replacementReviewSeat':new})
 def row(family,level,band,site,physical,kind,source,home=None):
  c=cat[family];need('Zapdos' in c['realms'],'not canonical Zapdos root')
  return {'realm':'Zapdos','family':family,'role':c['class'],'level':level,'band':band,'site':site,'physicalSeat':physical,'canonicalDistrict':('Rushwater Flats' if family=='F059' else 'Reedlock Fen' if family in ('F005','F088') else 'Thunderhead Divide'),'kind':kind,'source':source,'baselineHomeSteps':home,'milestoneFloor':0 if band=='early' else 6,'requiresIndependentNativeAdmission':True,'nativeActivation':False,'oneSeatOneEntity':True}
 for family,level,oldseat,N in [('F059',2,'reedwind-meadows-pidgey/bed-01',107),('F052',9,'galespine-croagunk-2/bed-01',92)]:
  r=f[family];need(r['level']==level and r['geometryCandidate'] and not r['nativeContainmentApproved'],'wrong exact flying geometry')
  prior=b[r['slot']];need(prior['originalPolicyFamily']==family,'changed original physical identity')
  replace(oldseat,row(family,level,'early' if level==2 else 'late',r['site'],r['slot'],'ACTUAL_NATIVE_TRANSLATED_FLIGHT_PRIMITIVE_REVIEW_OFF','Dec23-Native-Controlled-Flight-Three-Roots-GameTest-OFF.json',prior['priorWoodlandRouteHomeSteps']))
 replace('galespine-shinx-2/bed-01',row('F034',10,'late','Thunderfault Stones','thunderfault-stones/f034-hover','ACTUAL_NATIVE_TRANSLATED_NONWALKING_HOVER_REVIEW_OFF','Dec23-Beldum-Hover-Geometry-OFF.json'))
 wetrow=row('F005',3,'early','Reedlock Sedge Backswale','reedlock-sedge-backswale/shared-wet-seat','ACTUAL_NATIVE_GEOMETRY_ONLY_MUTUALLY_EXCLUSIVE_WATER_REVIEW_OFF','Dec23-Reedlock-Sedge-Backswale-OFF.json')
 wetrow['alternativeSameSeat']=row('F088',3,'early','Reedlock Sedge Backswale',wetrow['physicalSeat'],wetrow['kind'],wetrow['source']);wetrow['actualNativeWaterBehaviorApproved']=False
 replace('reedwind-meadows-igglybuff/bed-01',wetrow)
 def summarize(rs):
  return {k:{'seats':sum(r['realm']==k for r in rs),'band':dict(Counter(r['band'] for r in rs if r['realm']==k)),'levels':sorted({r['level'] for r in rs if r['realm']==k}),'roles':dict(Counter(r['role'] for r in rs if r['realm']==k)),'earlyRoles':dict(Counter(r['role'] for r in rs if r['realm']==k and r['band']=='early'))} for k in REALMS}
 after=summarize(selected);need(len(selected)==51 and len({r['physicalSeat'] for r in selected})==51 and all(after[k]['seats']==17 and after[k]['band']=={'early':6,'mid':6,'late':5} for k in REALMS),'equal capacity changed')
 need(after['Zapdos']['levels']==list(range(1,11)) and set(after['Zapdos']['earlyRoles'])=={'Priest','Guardian','Rogue','Hunter'},'Zapdos progression still incomplete')
 return {'schema':'origins/ecology-controlled-flight-successor-review/1','sourcePins':PINS,'canonicalRegistrySha256':CAT,'prior':summarize(before),'revised':after,'changes':changes,'selectedSeats':selected,'articunoMoltresReviewUnchanged':True,'onePhysicalSeatAtATime':True,'oldPhysicalBedCount':72,'reviewSeatCount':51,'sameTotalReviewCapacity':True,'nativePopulationActivated':False,'nativeActiveBeds':0,'nativeAdmissionAuthorityApproved':False,'signedPopulationPolicyChanged':False,'ratesApproved':False,'all90NativePlayable':False,'remaining':['Dreepy Level 10 separate sheltered ruins hover volume and actual controlled native movement still absent.','Articuno Level 9 no suitable approved physical root.','Water mode is geometry-only; independent native movement and capture/ordinary enrollment still held.','Actual global physical slot/generation owner custody and durable retirement source must approve flight admission; no stock battle on experimental marked native originals.','Role/allocation proposal only, no MMO population counts inferred from native fixture.']}
if __name__=='__main__':
 a=ArgumentParser(description=__doc__);a.add_argument('catalog',type=Path);a.add_argument('out',type=Path);v=a.parse_args();j=build(v.catalog);v.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(json.dumps(j['revised'],indent=2))
