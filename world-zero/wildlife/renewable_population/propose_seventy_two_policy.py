"""Separate 72-site equal-realm candidate policy derived from actual final raw proof.
No native host or prior Stage33 authority transfer. Explicitly exposes missing
root species; repeated beds are distinct population capacity, not new species."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from collections import Counter
import json
from fifty_scope import read_policy,POLICY as PRIOR
from reward_outbox import source_book,encoded
GEOMETRY='6dfe3fce93b0a29e39cdff04049b9223f3463d0dbb255a720923a0099f0609ba'
PROOF='8e405443c1202b720da80d5fcd4f9879dbc7a0174be5db583f20dacd33c56c7a'
def h(v):return sha256(v).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def build(proof,prior,catalog):
    raw=proof.read_bytes();need(h(raw)==PROOF,'exact independent 72 actual native witness required');p=json.loads(raw)
    need(p['archive']==GEOMETRY and p['physicalBeds']==72 and p['priorFiftyWitnessesExact']==50 and p['completeNativeInsertionEnvelopes']==72 and p['uniqueProtectedCells']==19141 and p['all72HomeRoutesProved'] is True and p['runtimeApproved'] is False and p['stage33AuthorityRepinned'] is False,'wrong actual physical scope')
    old,_=read_policy(prior);_,book,rows=source_book(catalog);new=[];seen=set();families=set()
    for r in p['rows']:
        slot=r['site']+'/bed-01';family=r['family'];lv=r['level'];realm=r['realm'];profile=book.get(family)
        need(slot not in seen and profile is not None and profile.native_id==r['species'] and realm in profile.realms and 1<=lv<=9 and r['compatible'] is True and r['insertionEnvelopeComplete'] is True and r['previewOnlyUntilProved'] is True,'wrong native habitat identity')
        seen.add(slot);families.add(family)
        if slot in old:
            s=old[slot];need((s.family,s.species,s.realm,s.level,s.witness)==(family,r['species'],realm,lv,r['cellWitness']),'old witness changed')
            lo,hi,window=s.cooldown_min,s.cooldown_max,s.window;basis='existing proposed exact slot rates retained'
        else:
            same=[s for s in old.values() if s.family==family and s.level==lv]
            if not same:same=[s for s in old.values() if s.level==lv]
            need(bool(same),'no prior conservative tier rate')
            lo=max(x.cooldown_min for x in same);hi=max(x.cooldown_max for x in same);window=same[0].window if all(x.window==same[0].window for x in same) else 'any';basis='conservative same-family tier or same-level candidate proposal; not measured'
        new.append({'slot':slot,'site':r['site'],'family':family,'species':r['species'],'realm':realm,'level':lv,'region':r['regionSha'],'witness':r['cellWitness'],'bed':r['bed'],'observer':r['observer'],'cooldownMinTicks':lo,'cooldownMaxTicks':hi,'dayWindow':window,'rateBasis':basis,
            'designState':profile.design_approval,'requiredRegionalMilestoneLevel':r['requiredRegionalMilestoneLevel'],'requiredIndividualCharacterLevel':r['requiredIndividualCharacterLevel'],'previewOnlyUntilProved':True,'nativeHostApproved':False})
    c=Counter(r['realm'] for r in new);need(c=={'Articuno':24,'Zapdos':24,'Moltres':24} and len(new)==72 and len(families)==43 and old.keys()<=seen,'wrong exact 72/43 parity')
    missing=[{'family':f,'species':book[f].native_id,'realms':list(book[f].realms)} for f in sorted(book.keys()-families)]
    need(len(missing)==47,'uncovered root roster differs')
    return {'schema':'origins/seventy-two-physical-population-candidate/1','archive':GEOMETRY,'nativeProof':PROOF,'priorFiftyPolicy':PRIOR,'ratesApproved':False,'runtimeActivated':False,'nativeHostApproved':False,'stage33AuthorityRepinned':False,'rootFamiliesCovered':43,'rootFamiliesStillNeedEcologicalRotation':missing,'realmBedCounts':dict(c),'slots':new}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('proof',type=Path);p.add_argument('prior',type=Path);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();raw=(encoded(build(a.proof,a.prior,a.catalog.read_bytes()))+'\n').encode('ascii');a.out.open('xb').write(raw);print(h(raw))
