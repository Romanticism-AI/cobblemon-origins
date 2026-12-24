"""Separate independently approved native Guardian failure review issuer.
Does not itself know native interruption or authorize removal: the native
retained exact Failure, real seat safety and stock absence are mandatory.
The output is a short review wire, not a retirement or reward receipt.
"""
import hmac
from native_stage33_scheduler import canonical,digest,signed,need,hexid,ticks
from selected_guardian_retirement_lane import GuardianSavedRetirementLane
APPROVAL='ORIGINS-CORRECTED-GUARDIAN-FAILURE-REVIEW-APPROVAL-V1'
DOMAIN='ORIGINS-CORRECTED-GUARDIAN-FAILURE-RETIREMENT-REVIEW-V1'
REASONS=frozenset(('disconnect','loss','fled','cancelled','uncertain-cleanup'))

class GuardianFailureReview:
    def __init__(self,lane,approval,tag,approval_key,review_key,now,*,explicit=False):
        need(explicit is True and type(lane) is GuardianSavedRetirementLane,'exact separately reviewed saved retirement lane')
        j=lane.j;w=lane.worker;a=lane.authority
        keys=[approval_key,review_key,w.key,j.deploy_key,*j.keys.values(),w.physical._key,a.flush_key,a.stage_key,a.export_key]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys) and all(digest(k) not in (lane.pin[2],w.approval[2]) for k in keys),'independent native failure review signing keys')
        p=signed(approval,tag,approval_key,APPROVAL)
        need(p==dict(scope=j.scope,runtimeSha=w.runtime,retirementLaneSha=digest(lane.pin[0]),reviewKey=digest(review_key),issued=p['issued'],expires=p['expires'],review='explicit-native-guardian-failure-review-no-removal-or-release') and ticks(p['issued'])<=now<ticks(p['expires'])<=lane.a['expires'],'wrong native failure review approval')
        self.lane,self.j,self.key,self.a=lane,j,review_key,p;self.pin=(approval,tag,digest(approval_key))
        j.db.execute('CREATE TABLE IF NOT EXISTS corrected_guardian_failure_review_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL)')
        with j.txn():
            j.db.execute('INSERT OR IGNORE INTO corrected_guardian_failure_review_policy VALUES(1,?,?,?)',self.pin);self._gate(now)
    def _gate(self,now):
        self.lane._gate(now);need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_guardian_failure_review_policy WHERE id=1').fetchone()==self.pin,'inactive native failure review')
    def issue(self,run,reason,boot,now,expires):
        need(reason in REASONS and hexid(boot) not in (self.j.scope['world'],self.j.scope['deployment']) and ticks(now)<ticks(expires)<=now+120,'exact short native failure review')
        with self.j.txn():
            self._gate(now);need(expires<=self.a['expires'],'review exceeds separate approval')
            p,row=self.j._row(run,now)
            need(row[4] in ('bound','started') and row[7] is not None and row[5] is not None and set(self.j.db.execute('SELECT actor,session,lead FROM selected_active_seat WHERE run=?',(run,)))=={tuple(a) for a in p['seats']},'only exact retained bound/started original failure candidate')
            bound=self.j._part(p,row[7],row[8],'bound',now);prepared=self.j._part(p,row[5],row[6],'prepared',now)
            need(self.j._same(prepared,bound) and self.j._burns(run,bound) and boot not in ({p['run'],p['nonce']}|{x for a in p['seats'] for x in a}|{x for a in bound['specimens'] for x in a}),'exact retained original specimen/boot identities')
            v=dict(scope=self.j.scope,boot=boot,run=p['run'],nonce=p['nonce'],permitSha=digest(row[0]),reason=reason,seats=p['seats'],specimens=bound['specimens'],issued=now,expires=expires)
            raw=canonical([DOMAIN,v]);return raw,hmac.digest(self.key,raw,'sha256').hex()
