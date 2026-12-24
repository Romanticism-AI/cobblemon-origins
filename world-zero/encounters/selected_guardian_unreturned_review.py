"""Detached optional successful-terminal-only native abandonment review.
No native mount, removal, retirement, reward or milestone from this issuer.
The exact native retained terminal, safe original actors and actual saved
absence must independently witness a future terminal-only flush.
"""
import hmac
from native_stage33_scheduler import canonical,digest,signed,need,hexid,ticks
from selected_guardian_failure_review import GuardianFailureReview
APPROVAL='ORIGINS-CORRECTED-GUARDIAN-UNRETURNED-REVIEW-APPROVAL-V1'
DOMAIN='ORIGINS-CORRECTED-GUARDIAN-UNRETURNED-RETIREMENT-REVIEW-V1'

class GuardianUnreturnedReview:
    def __init__(self,failure_review,approval,tag,approval_key,review_key,now,*,explicit=False):
        need(explicit is True and type(failure_review) is GuardianFailureReview,'separate exact failure lane plus terminal-only review')
        lane=failure_review.lane;j=lane.j;w=lane.worker;a=lane.authority
        keys=[approval_key,review_key,failure_review.key,w.key,j.deploy_key,*j.keys.values(),w.physical._key,a.flush_key,a.stage_key,a.export_key]
        prior_pins=(failure_review.pin[2],lane.pin[2],w.approval[2])
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys) and all(digest(k) not in prior_pins for k in keys),'independent terminal-only native review signing keys')
        p=signed(approval,tag,approval_key,APPROVAL)
        need(p==dict(scope=j.scope,runtimeSha=w.runtime,retirementLaneSha=digest(lane.pin[0]),failureReviewSha=digest(failure_review.pin[0]),reviewKey=digest(review_key),issued=p['issued'],expires=p['expires'],review='explicit-native-guardian-unreturned-review-no-removal-or-release') and ticks(p['issued'])<=now<ticks(p['expires'])<=min(lane.a['expires'],failure_review.a['expires']),'wrong independent native unreturned review approval')
        self.failure,self.lane,self.j,self.key,self.a=failure_review,lane,j,review_key,p;self.pin=(approval,tag,digest(approval_key))
        j.db.execute('CREATE TABLE IF NOT EXISTS corrected_guardian_unreturned_review_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL)')
        with j.txn():
            j.db.execute('INSERT OR IGNORE INTO corrected_guardian_unreturned_review_policy VALUES(1,?,?,?)',self.pin);self._gate(now)
    def _gate(self,now):
        self.failure._gate(now);need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_guardian_unreturned_review_policy WHERE id=1').fetchone()==self.pin,'inactive terminal-only review')
    def issue(self,run,boot,now,expires):
        need(hexid(boot) not in (self.j.scope['world'],self.j.scope['deployment']) and ticks(now)<ticks(expires)<=now+120,'exact short native unreturned review')
        with self.j.txn():
            self._gate(now);need(expires<=self.a['expires'],'terminal-only review exceeds separate approval')
            p,row=self.j._row(run,now);terminal,deadline=self.j._unreturned_context(p,row,now)
            need(deadline<=now and row[5] is not None and row[7] is not None,'durable unreturned receipt windows remain open')
            prepared=self.j._part(p,row[5],row[6],'prepared',now);bound=self.j._part(p,row[7],row[8],'bound',now)
            need(self.j._same(prepared,bound) and self.j._burns(run,bound) and boot not in ({p['run'],p['nonce']}|{x for a in p['seats'] for x in a}|{x for a in bound['specimens'] for x in a}),'exact retained terminal specimen/boot identities')
            v=dict(scope=self.j.scope,boot=boot,run=p['run'],nonce=p['nonce'],permitSha=digest(row[0]),reason='return-window-expired',terminalSha=row[13],terminalTick=terminal['observed'],deadline=deadline,seats=p['seats'],specimens=bound['specimens'],issued=now,expires=expires)
            raw=canonical([DOMAIN,v]);return raw,hmac.digest(self.key,raw,'sha256').hex()
