"""Explicit separate OFF corrected Guardian durable saved-retirement lane.

Only independently signed native flush + complete stable saved snapshot via the
existing OnlineRetirement authority can release a retained site and original
seats. Neither a native stop callback nor an ambiguous restart can release it.
No old worker policy/key repin, no reward or milestone mutation.
"""
from native_stage33_scheduler import signed,digest,ticks,need
from selected_guardian_worker import SelectedGuardianWorker
from selected_guardian_online_retirement import OnlineRetirement,Snapshot
from selected_guardian_journal import RETIRE,ABANDON
APPROVAL='ORIGINS-CORRECTED-GUARDIAN-SAVED-RETIREMENT-LANE-V1'

class GuardianSavedRetirementLane:
    def __init__(self,worker,authority,raw,tag,key,now,*,explicit=False):
        need(explicit is True and type(worker) is SelectedGuardianWorker and type(authority) is OnlineRetirement and authority.j is worker.j,'exact shared Guardian worker and independent saved absence')
        keys=[key,worker.key,worker.j.deploy_key,*worker.j.keys.values(),worker.physical._key,authority.flush_key,authority.stage_key,authority.export_key]
        need(all(type(k)is bytes and len(k)==32 and any(k) for k in keys) and len(set(keys))==len(keys) and all(digest(k)!=worker.approval[2] for k in keys),'independent saved guardian retirement lane')
        a=signed(raw,tag,key,APPROVAL)
        need(a==dict(scope=worker.j.scope,runtimeSha=worker.runtime,workerApprovalSha=digest(worker.approval[0]),flushKey=digest(authority.flush_key),stageKey=digest(authority.stage_key),exportKey=digest(authority.export_key),issued=a['issued'],expires=a['expires'],review='explicit-native-guardian-saved-retirement-no-reward') and ticks(a['issued'])<=now<ticks(a['expires']) and a['expires']<=worker.a['expires'],'wrong exact saved guardian retirement review')
        self.worker,self.authority,self.j,self.a=worker,authority,worker.j,a
        self.pin=(raw,tag,digest(key))
        self.j.db.execute('CREATE TABLE IF NOT EXISTS corrected_guardian_saved_retirement_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL)')
        with self.j.txn():
            self.j.db.execute('INSERT OR IGNORE INTO corrected_guardian_saved_retirement_policy VALUES(1,?,?,?)',self.pin)
            self._gate(now)
    def _gate(self,now):
        self.worker._gate(now)
        need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_guardian_saved_retirement_policy WHERE id=1').fetchone()==self.pin,'inactive exact saved guardian retirement lane')
    def release(self,snapshot,now):
        need(type(snapshot)is Snapshot,'only exact independently exported native saved snapshot')
        with self.j.txn():self._gate(now)
        # Actual complete saved NBT scan and signed retirement; never issue
        # from callback alone. Journal independently revalidates original
        # run and active seats, and refuses a concurrent successful terminal.
        raw,tag=self.authority.issue(snapshot,now)
        with self.j.txn():self._gate(now)
        # Separate transaction is intentional: the journal itself checks the
        # exact current run state and all retirement conditions under lock.
        import json
        domain=json.loads(raw)[0]
        need(domain in (RETIRE,ABANDON),'wrong exact guardian saved closure')
        return (self.j.retire if domain==RETIRE else self.j.abandon_unreturned)(raw,tag,now)
