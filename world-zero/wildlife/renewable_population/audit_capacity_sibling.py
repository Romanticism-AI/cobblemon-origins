"""Separate analytical improvement, no new admission policy or runtime repin."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json
from fifty_scope import read_policy
from audit_fifty_hunt_capacity import audit
GEOMETRY='050782df22c3d157785c9c7565f1fea55e44c08cdedfcc57039760c89f26cb0a'
def report(candidate,policy,catalog):
    if sha256(candidate.read_bytes()).hexdigest()!=GEOMETRY:raise ValueError('exact separate capacity review required')
    old=read_policy(policy)[0];base=audit(policy,catalog)
    with ZipFile(candidate) as z:
        c=json.loads(z.read('geometry-receipt.json'))['composition']['twoRealmMidHuntCapacity']
    if c['newBeds']!=8 or c['installed'] is not False:raise ValueError('wrong independent capacity review')
    new=[]
    for label,group in c['groups'].items():
        for b in group['beds']:
            realm=group['realm'];lv=b['level'];same=[s for s in old.values() if s.realm==realm and s.level==lv];
            if not same:same=[s for s in old.values() if s.level==lv]
            if not same:raise ValueError('no prior conservative tier rate')
            # Choose the slowest same-tier proposed cadence, not a rate invented
            # or approved to increase throughput. All eight remain geometry-only.
            cap=max(s.cooldown_max for s in same);new.append({'slot':b['slot'],'species':b['species'],'realm':realm,'level':lv,'geometryGroup':label,'modeledCooldownMaxTicks':cap,'proposedAvailabilityWindow':'any','geometryOnly':True})
    if len(new)!=8 or len({x['slot'] for x in new})!=8:raise ValueError('wrong new slot census')
    affected=[]
    for r in base['levels']:
        added=[s for s in new if s['realm']==r['realm'] and r['characterLevel']-1<=s['level']<=r['characterLevel'] and (s['level']<=3 or s['level']<=6 and r['tierMilestoneBeforeLevel']>=3 or s['level']>=7 and r['tierMilestoneBeforeLevel']>=6)]
        if not added:continue
        before=r['models'][1]['lowWinsPerHourShared'];after=before+sum(3600/(s['modeledCooldownMaxTicks']/20+45) for s in added)
        wins=r['requiredSuccessfulWinsForLevel'];affected.append({'realm':r['realm'],'level':r['characterLevel'],'oldEligibleSharedBeds':r['eligibleSharedBeds'],'newGeometryPotentialBeds':r['eligibleSharedBeds']+len(added),'beforeSharedWinsPerHourModeled':before,'afterSharedWinsPerHourModeled':round(after,2),'eightPlayersMinutesBeforeModeled':r['models'][1]['perPlayerMinutesAtLowerCapacity']['8'],'eightPlayersMinutesAfterModeled':round(60*wins*8/after,2)})
    return {'schema':'origins/capacity-sibling-analytical-review/1','geometry':GEOMETRY,'oldIndependentSlots':50,'newBeds':new,'geometryPotentialSlots':58,'affected':affected,'modeledOnly':True,'stage33ScopeRepinned':False,'runtimeActivated':False,'nativeObserved':False,'assumptions':'all-day proposed windows, 45 seconds battle and durable retirement (not measured), conservative same-tier max cooldown, no travel, queue or failed battles'}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('candidate',type=Path);p.add_argument('policy',type=Path);p.add_argument('catalog',type=Path);a=p.parse_args();print(json.dumps(report(a.candidate,a.policy,a.catalog.read_bytes()),indent=2))
