"""Explicit newly proposed numerical V2 balance for reviewed F004/F013 concepts.
Not prior user-approved coefficients, not measured authenticated ability DPS.
"""
from hashlib import sha256
from pathlib import Path
import json,math
from fractions import Fraction
HERE=Path(__file__).resolve().parent
W=HERE.parents[2]
CURVE='335597d75c02531130f2c3f94e0bef672f1b7fa9c1eca8a405c581a570ab58de'
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
SLEEP='9476f52afe395a7d9f47c6e75700d1efe2bcfef31cdf27c0a21ac38ca0d16e63'
ZAPDOS='f5bb4ec929d33883da7910c08d5ea4d6ee81f0a37b073458b856d697c395626b'
def h(raw):return sha256(raw).hexdigest()
def exact(path,sha):
 b=path.read_bytes();assert h(b)==sha,path;return b
def rate(pct,cd):return str(Fraction(pct*20,cd))
def review(catalog):
 design=json.loads(exact(catalog,CATALOG));notes=design['approvedNotes']
 f4=next(x for x in notes if x.startswith('F004:'));f13=next(x for x in notes if x.startswith('F013:'))
 assert 'Keen Eye' in f4 and 'Quick Attack' in f4 and 'pendientes' in f13
 raw=exact(HERE/'corrected_combat_base_curve_v2.tsv',CURVE);curve={int(a):int(b)for a,b,_ in [x.split('\t')for x in raw.decode().splitlines()[1:]]}
 sleep=json.loads(exact(W/'qa/evidence/Dec23-Stock-Sleep-Predecessor-GameTest-OFF.json',SLEEP));assert sleep['actualGameTestServerExecuted'] and sleep['stockSleepTaskProof']['naturalSleepObserved'] is False and sleep['stockSleepTaskProof']['stockTaskExecuted']
 zp=json.loads(exact(W/'qa/evidence/Dec23-Zapdos-Field-Successor-Stock-GameTest-OFF.json',ZAPDOS));assert zp['actualGameTestServerExecuted'] and not zp['nativeFieldAbilityObserved']
 source=(HERE/'corrected_combat_base_curve_v2-review.json').read_bytes();prior=json.loads(source);assert prior['candidateCurvePin']==CURVE and not prior['balanceRatified']
 samples=[r['measured'] for r in prior['rows']]+[dict(species=zp['actualStockSample']['species'],realm='Zapdos',level=7,fieldMaxHp=zp['actualStockSample']['fieldMaxHp'],pokemonMaxHp=zp['actualStockSample']['pokemonMaxHp'])]
 hits=[]
 for a in samples:
  b=curve[a['level']];hp=Fraction(str(a['fieldMaxHp']))*1000;q=b;q_mark=b*115//100;dream=b*85//100
  hits.append(dict(species=a['species'],realm=a['realm'],level=a['level'],actualStockFieldMaxHp=a['fieldMaxHp'],actualStockPokemonMaxHp=a['pokemonMaxHp'],quickMilliHp=q,markedQuickMilliHp=q_mark,dreamMilliHp=dream,nominalQuickHits=math.ceil(hp/q),nominalMarkedQuickHits=math.ceil(hp/q_mark),nominalDreamHits=math.ceil(hp/dream),nominalDreamSelfHealMilliHpOnFullHpLoss=dream//4))
 return {'schema':'origins/corrected-hunter-pidgey-hoothoot-v2-balance-candidate/1','canonicalDesignSha':CATALOG,'curveSha':CURVE,'stockCurveReviewSha':h(source),'actualNativeSleepPredecessorReceiptSha':SLEEP,'actualZapdosStockReceiptSha':ZAPDOS,'numericApproval':'new agent proposal under creative freedom; not prior canonical approval, no production activation','productionActivated':False,'authenticatedAbilityVerified':False,'F004':{'canonicalConcept':f4,'quickAttack':{'basePercentB':100,'markedPercentB':115,'castTicks':4,'cooldownTicks':160,'maxHorizontalMoveBlocks':3.5,'targetGazeRangeBlocks':5,'postMoveStrikeRangeBlocks':2.5,'stopBeforeTargetHorizontalBlocks':.75,'minHorizontalContactBlocks':1.25,'invulnerability':False,'oneOriginalTargetOnly':True,'clientAcknowledgementClaimed':False},'keenEye':{'markLifetimeTicks':100,'ownerInternalCooldownTicks':160,'source':'actual positive native original Hunter Aim normal return (normal/eligible elite) or independent exact direct Hunter hit','personal':True,'consume':'positive Quick Attack on exact original target','noFreeMark':True}},'F013':{'canonicalConcept':f13,'dreamEater':{'basePercentB':85,'castTicks':6,'cooldownTicks':180,'gazeRangeBlocks':8,'lifestealPercentOfActualFieldHealthLoss':25,'absorptionLossContributes':False,'selfOnly':True,'missingHpCapped':True,'sleep':'actual current stock SLEEP PersistentStatusContainer and POKEMON_SLEEPING true brain memory, same instance at AIM and FINISH, unexpired','noSleepCreation':True,'noBarePose':True,'noBattleCaptureProof':True},'exposeWeaknessHeld':True},'nominalPercentOfBPerSecondIgnoringWindupResourceGearAndMisses':{'hunterAim110Pct160t':rate(110,160),'spearowPeck100Pct80t':rate(100,80),'pidgeyQuick':rate(100,160),'pidgeyMarkedQuick':rate(115,160),'hoothootDreamDamage':rate(85,180),'hoothootDreamMaximumIdealSelfHealing':rate(Fraction(85,4),180)},'referenceActualSource':'NativeStage33ClassStrike.AIM 110% B/160t cooldown; NativeSpearowRead.PECK 100% B/80t cooldown. Quick trades reach and pure throughput for mobility, rare exact mark bonus; Dream lower raw throughput for real sleep gate and limited self sustain.','measuredStockHpModeledCandidateOutcomes':hits,'notFinalBalance':True}
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();r=review(a.catalog);a.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print('hunter V2 proposed independent candidate',len(r['measuredStockHpModeledCandidateOutcomes']),'actual stock HP inputs')
