"""Signed read-only Lower Meltwater visual availability from actual physical + paid state.
No paid credit, new lease, world activation, coordinate repin, or specimen insertion.
"""
from corrected_fishing_physical_fence import CorrectedFishingPhysicalFence,PHYSICAL,STAGE,GEOMETRY,PACKSET,SITE,key_ok
from corrected_owner_fence import canonical,need,sh
from hmac import digest
DOMAIN='origins/corrected-woodland-fishing-spot-cue/1'
def frame(fishing,runtime,boot,now,cue_key):
    from corrected_owner_fence import uid
    need(type(fishing)is CorrectedFishingPhysicalFence and sh(runtime) and uid(boot) and type(now)is int and 0<=now<2**63-20 and key_ok(cue_key),'independent exact fishing cue scope')
    f=fishing
    keys=(f.key,f.actor_key,f.prepared_key,f.terminal_key,*f.paid.keys,f.physical._key,f.j.deploy_key,*f.j.keys.values(),f.common._coordinator,*f.common.keys.values())
    need(cue_key not in keys and __import__('hashlib').sha256(cue_key).hexdigest() not in (f.approval[2],f.physical.approval[2]),'cue key must not authorize fishing state')
    with f.j.txn():
        f._gate(now);latest=f._latest();due=f.paid.next_due()
        pending=f.paid.db.execute("SELECT count(*) FROM orders WHERE phase NOT IN ('COMMITTED','EXPIRED')").fetchone()[0]
        phase='FRESH' if latest is None else latest['phase']
        if phase=='RETIRED':due=max(due,latest['readyAt'])
        available=phase in ('FRESH','RETIRED') and pending==0 and now>=due
        if available:f.paid.site_released()
        body=dict(schema=DOMAIN,stage=STAGE,geometry=GEOMETRY,packset=PACKSET,source=PHYSICAL,site=SITE,world=f.common.world,deployment=f.common.deployment,runtime=runtime,boot=boot,observed=now,expires=min(now+20,f.a['expires']-1),generation=0 if latest is None else latest['generation'],phase=phase,nextDue=due,available=available)
        raw=canonical(body);return raw,digest(cue_key,(DOMAIN+'\0').encode()+raw,'sha256')
