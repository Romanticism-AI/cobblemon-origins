"""Review-only minimum balanced late campaign seat augmentation.
No retier, no signed population changes, no spawn/reward/XP authority.
Input is the exact native V8 atlas and canonical reviewed species registry.
"""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from collections import Counter
import json
ATLAS='0338eac2d14a1dacdd525523431fc2cd704f103cf4d03c4125e91904c242ec72'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
GEOMETRY='6b8149d0382586fbd392cab60fe0f0d648957a2cccdfb365f2f14da8bb8e528a'
REALMS=('articuno','zapdos','moltres')
CHOICES={'articuno':'needlewind-sneasel-2/bed-01','zapdos':'galespine-high-pasture-croagunk/bed-01','moltres':'ashen-crown-shoulders-rhyhorn/bed-01'}
def need(x,msg):
 if not x:raise ValueError(msg)
def exact(path,pin):
 raw=path.read_bytes();need(sha256(raw).hexdigest()==pin,'not exact reviewed input '+str(path));return raw
def eligible(site,level):
 # Post-guardian gate floor where the next level can actually be earned.
 return site['milestone']<=(3 if level<6 else 6) and abs(site['level']-level)<=1
def counts(rows):return {lv:sum(eligible(r,lv) for r in rows)for lv in range(3,11)}
TARGET={lv:(4 if lv<10 else 3)for lv in range(3,11)}
def meets(rows):return all(counts(rows)[lv]>=n for lv,n in TARGET.items())
def run(atlas,catalog):
 txt=exact(atlas,ATLAS).decode();d=json.loads(txt.split('const DATA=',1)[1].split(';\nconst Q=',1)[0]);c=json.loads(exact(catalog,CAT));species={r['species'].casefold():r for r in c['registry']}
 need(d['sources']['new']==GEOMETRY and d['physicalHunts']==72 and d['populationReview']['staticCandidates']==40 and d['populationReview']['held']==32 and d['populationReview']['nativeActive']==0,'not exact unchanged physical population review')
 original=[r for r in d['access'] if r.get('candidateStatus')in ('static','held')and r.get('slot')]
 base=d['balancedEcologyReview']['levels'];need(len(original)==72 and len({r['slot']for r in original})==72 and len(base)==51 and len({r['slot']for r in base})==51,'physical/alternative identity drift')
 result={}
 for realm in REALMS:
  old=[r for r in base if r['realm']==realm];pool=[r for r in original if r['realm']==realm and r['slot']not in {q['slot']for q in old}]
  need(len(old)==17 and {r['level'] for r in old}==set(range(1,11)) and not meets(old),'wrong baseline review')
  possibles=[r for r in pool if meets(old+[r])]
  need(possibles and len(possibles)==len({r['slot']for r in possibles}),'single additional late seat not sufficient')
  pick=next(r for r in possibles if r['slot']==CHOICES[realm]);family=species[pick['species'].casefold()]
  need(realm.title()in family['realms'] and pick['level']>=7 and pick['milestone']==6,'wrong separately authored late realm root')
  pick=dict(slot=pick['slot'],species=pick['species'],family=family['id'],role=family['class'],realm=realm,level=pick['level'],milestone=6,feet=pick['feet'],bed=pick['bed'],exactRetainedHomeDrySteps=pick['steps'],candidatePhysicalStatus=pick['candidateStatus'],nativeAdmissionApproved=False,requiredIndependentInsertionReview=pick['candidateStatus']=='held',originalSlotLabelIsNotSpecies=True,sourceDetail=pick['detail'])
  revised=old+[pick];need(meets(revised)and len(revised)==18,'late density target failed')
  result[realm]={'baselineReviewSeats':17,'newReviewSeats':18,'baselineEligibleCohorts':counts(old),'revisedEligibleCohorts':counts(revised),'minimalAdditionalSeats':1,'eligibleAlternativeOriginalSlots':[r['slot']for r in possibles],'proposal':pick}
 return {'schema':'origins/late-hunt-density-minimum-successor-review/1','atlasGeometry':GEOMETRY,'sourceAtlasSha256':ATLAS,'catalogSha256':CAT,'existingPhysicalBeds':72,'reviewSeatsBefore':51,'reviewSeatsAfter':54,'perRealmBefore':[6,6,5],'perRealmAfter':[6,6,6],'postMilestoneWindowTargets':TARGET,'levelWindowRule':'level ±1, completed guardian floor=3 for levels3–5,6 for levels6–10; no actual rate modeled','review':result,'nativePopulationActivated':False,'nativeActiveBeds':0,'signedPopulationPolicyChanged':False,'nativeAdmissionAuthorityApproved':False,'actualRateOrXpApproval':False,'notes':['Minimum candidate density, not approved population or final multi-player capacity.','Existing static/held seats retain their original species and level, including legacy Bagon slot label.','Moltres supplemental Bagon remains held until independent native insertion review, movement, ordinary lifecycle and operator acceptance.','No simulated or actual play pacing estimate; real claim contention, route length between beds and eligible battle times remain untested.']}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('atlas',type=Path);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();r=run(a.atlas,a.catalog);a.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v['revisedEligibleCohorts'] for k,v in r['review'].items()}))
