"""Explicit one-record selected scope migration under common DUNGEON_REWARD owner fence.
No automatic old milestone transfer, key provisioning, native host, or deployment repin."""
from selected_guardian_journal import SelectedJournal,scope,PACKSET,PAIR,SOLO
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks,native_id,GEOMETRY,STAGE,PACKSET as OLD_PACKSET,POLICY
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"runtime"))
from stage33_owner_fence import Plan,Settlement,DOMAIN,canonical as fence_canonical
import corrected_owner_fence as corrected_fence
import hmac,json
from contextlib import nullcontext
APPROVAL='ORIGINS-STAGE33-SELECTED-PROFILE-MIGRATION-APPROVAL-V1'
PERMIT='ORIGINS-STAGE33-SELECTED-PROFILE-MIGRATION-V1'
FIRST='ORIGINS-STAGE33-SELECTED-FIRST-SERVICE-REWARD-BRIDGE-V1'
AUTH='ORIGINS-STAGE33-SELECTED-PROFILE-MIGRATION-AUTH-V1'
OLD='ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1'
SAVED='ORIGINS-STAGE33-SELECTED-PROFILE-MIGRATION-SAVED-V1'
class ScopeMigration:
    def __init__(self,journal,shared,approval,tag,approval_key,keys,now,*,explicit=False):
        need(explicit is True and type(journal) is SelectedJournal and set(keys)=={'old','auth','permit','receipt'},'explicit selected migration authority')
        self.journal,self.shared,self.keys=journal,shared,dict(keys);self.lane=shared.keys['DUNGEON_REWARD']
        self.corrected=type(shared) is corrected_fence.CorrectedOwnerFenceJournal
        if 'survey' in journal.keys:need(self.corrected,'actual selected migration requires corrected owner fence')
        if self.corrected:need((shared.stage,shared.geometry,shared.packset)==(journal.scope['stage'],journal.scope['archive'],journal.scope['packset']),'exact corrected migration owner scope')
        self.Plan,self.Settlement,self.DOMAIN,self.fence_canonical=(corrected_fence.Plan,corrected_fence.Settlement,corrected_fence.DOMAIN,corrected_fence.canonical) if self.corrected else (Plan,Settlement,DOMAIN,fence_canonical)
        allkeys=[approval_key,journal.deploy_key,*journal.keys.values(),*keys.values(),*shared.keys.values(),shared._coordinator]
        need(all(type(x) is bytes and len(x)==32 and any(x) for x in allkeys) and len(set(allkeys))==len(allkeys),'independent scope migration keys')
        a=signed(approval,tag,approval_key,APPROVAL);self.prior=a['prior'];self.next=scope(a['next'])
        need(set(self.prior)=={'deployment','world','archive','stage','packset','policy'} and self.prior['archive']==GEOMETRY and self.prior['stage']==STAGE and self.prior['packset']==OLD_PACKSET and self.prior['policy']==POLICY and hexid(self.prior['deployment'])!=hexid(self.next['deployment']) and hexid(self.prior['world'])!=self.prior['deployment'],'explicit historic→selected scope only')
        need(set(a)=={'prior','next','keys','lane','issued','expires','review','installationProofSha'} and a['review']=='explicit-selected-same-file-profile-scope-migration' and self.next==journal.scope and (native_id(self.next['world']),native_id(self.next['deployment']))==(shared.world,shared.deployment) and a['keys']=={k:digest(v) for k,v in keys.items()} and a['lane']==digest(self.lane) and ticks(a['issued'])<=now<ticks(a['expires']),'exact independent migration approval')
        hashid(a['installationProofSha']);self.a=a;self.approval=(approval,tag,digest(approval_key))
        self.journal.db.executescript("""CREATE TABLE IF NOT EXISTS selected_profile_migration_approval(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS selected_profile_migration(nonce TEXT PRIMARY KEY,actor TEXT UNIQUE NOT NULL,permit BLOB NOT NULL,permit_mac TEXT NOT NULL,plan BLOB NOT NULL,old BLOB NOT NULL,old_mac TEXT NOT NULL,auth BLOB NOT NULL,auth_mac TEXT NOT NULL,state TEXT NOT NULL,receipt BLOB,receipt_mac TEXT);
CREATE TABLE IF NOT EXISTS selected_origin_reward_bridge(actor TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,old BLOB NOT NULL,old_mac TEXT NOT NULL,auth BLOB NOT NULL,auth_mac TEXT NOT NULL);""")
        with self.journal.txn():
            self.journal.db.execute('INSERT OR IGNORE INTO selected_profile_migration_approval VALUES(1,?,?,?)',self.approval);need(self.journal.db.execute('SELECT raw,mac,pin FROM selected_profile_migration_approval').fetchone()==self.approval,'changed migration approval')
    def _gate(self,now):
        self.journal._gate(now);need(self.a['issued']<=ticks(now)<self.a['expires'] and self.journal.db.execute('SELECT raw,mac,pin FROM selected_profile_migration_approval').fetchone()==self.approval,'inactive selected migration')
    def _sources(self,old,oldtag,auth,authtag,now,*,first=False):
        oldv=signed(old,oldtag,self.keys['old'],OLD);a=signed(auth,authtag,self.keys['auth'],AUTH)
        need(set(oldv)=={'scope','actor','session','realm','role','characterLevel','xp','profileRevision','phase','observed','nativeProfileSha','playerFileSha'} and oldv['scope']==self.prior and (oldv['phase']=='PAID' and oldv['profileRevision']==5 and oldv['xp']==3 and oldv['characterLevel']==3 if first else oldv['phase'] in ('HUNT_XP','DUNGEON_REWARD')) and type(oldv['profileRevision']) is int and oldv['profileRevision']>0 and type(oldv['xp']) is int and 3<=oldv['xp']<=45 and type(oldv['characterLevel']) is int and oldv['characterLevel']==sum(oldv['xp']>=x for x in (0,1,3,6,10,15,21,28,36,45)) and oldv['realm'] in ('Articuno','Zapdos','Moltres') and type(oldv['role']) is int and 1<=oldv['role']<=6,'wrong exact historic prior native profile')
        for k in ('actor','session'):hexid(oldv[k])
        for k in ('nativeProfileSha','playerFileSha'):hashid(oldv[k])
        ticks(oldv['observed'])
        need(set(a)=={'scope','actor','session','oldProfileSha','observed','nativeAuthProofSha'} and a['scope']==self.next and a['actor']==oldv['actor'] and a['oldProfileSha']==oldv['nativeProfileSha'] and ticks(a['observed'])<=now<=a['observed']+40,'wrong independently authenticated corrected migration actor')
        hexid(a['session']);hashid(a['nativeAuthProofSha']);return oldv,a
    def _quote(self,old,oldtag,auth,authtag,nonce,now):
        o,a=self._sources(old,oldtag,auth,authtag,now);hexid(nonce)
        need(len({nonce,a['actor'],a['session'],self.prior['deployment'],self.next['deployment']})==5,'migration identity alias')
        milestones=self.journal._milestones(a['actor'],o['realm'].lower(),now);count=len(milestones)
        need((o['characterLevel']<4 or count>=1) and (o['characterLevel']<7 or count>=2) and (count<3 or o['characterLevel']==10),'selected milestone not independently proven')
        v=dict(prior=self.prior,next=self.next,actor=a['actor'],session=a['session'],nonce=nonce,oldProfileSha=o['nativeProfileSha'],oldFileSha=o['playerFileSha'],selectedMilestoneSha=digest(canonical(milestones)),milestones=count,issued=now,expires=min(now+80,self.a['expires']))
        raw=canonical([PERMIT,v]);return raw,hmac.digest(self.keys['permit'],raw,'sha256').hex()
    def quote(self,old,oldtag,auth,authtag,nonce,now):
        with self.journal.txn():self._gate(now);return self._quote(old,oldtag,auth,authtag,nonce,now)
    def _first_quote(self,old,oldtag,auth,authtag,nonce,now):
        o,a=self._sources(old,oldtag,auth,authtag,now,first=True);hexid(nonce)
        need(len({nonce,a['actor'],a['session'],self.prior['deployment'],self.next['deployment']})==5,'first service identity alias')
        milestones=self.journal._milestones(a['actor'],o['realm'].lower(),now)
        need(len(milestones)==1,'exact selected initial regional milestone required')
        v=dict(prior=self.prior,next=self.next,actor=a['actor'],session=a['session'],nonce=nonce,oldProfileSha=o['nativeProfileSha'],oldFileSha=o['playerFileSha'],selectedMilestoneSha=digest(canonical(milestones)),milestones=1,issued=now,expires=min(now+80,self.a['expires']))
        raw=canonical([FIRST,v]);return raw,hmac.digest(self.keys['permit'],raw,'sha256').hex()
    def first_service_quote(self,old,oldtag,auth,authtag,nonce,now):
        # Read-only bridge; actual DUNGEON_REWARD operation still reserves and
        # starts under common owner fence, then proves same-file native save.
        with self.journal.txn():
            self._gate(now);raw,tag=self._first_quote(old,oldtag,auth,authtag,nonce,now);v=signed(raw,tag,self.keys['permit'],FIRST)
            row=self.journal.db.execute('SELECT raw,mac,old,old_mac,auth,auth_mac FROM selected_origin_reward_bridge WHERE actor=?',(v['actor'],)).fetchone()
            vals=(raw,tag,old,oldtag,auth,authtag)
            if row is not None and row!=vals:
                prior=signed(row[0],row[1],self.keys['permit'],FIRST)
                need(now>=prior['expires'],'one active selected origin reward bridge per actor')
                self.journal.db.execute('DELETE FROM selected_origin_reward_bridge WHERE actor=?',(v['actor'],));row=None
            if row is None:self.journal.db.execute('INSERT INTO selected_origin_reward_bridge VALUES(?,?,?,?,?,?,?)',(v['actor'],*vals))
            return raw,tag
    def first_service_matches(self,v,now):
        try:
            with (nullcontext() if self.journal.db.in_transaction else self.journal.txn()):
                self._gate(now);need(v['scope']==self.next and v['originRevision']==5 and v['revision']==0,'exact selected first origin candidate')
                row=self.journal.db.execute('SELECT raw,mac,old,old_mac,auth,auth_mac FROM selected_origin_reward_bridge WHERE actor=?',(v['actor'],)).fetchone();need(row,'missing retained selected first service bridge')
                p=signed(row[0],row[1],self.keys['permit'],FIRST);o=signed(row[2],row[3],self.keys['old'],OLD)
                need(p['issued']<=v['observed']<=now<p['expires'] and self._first_quote(*row[2:],p['nonce'],p['issued'])==row[:2] and v['originBridgeSha']==digest(row[0]) and (v['actor'],v['session'],v['nativeProfileSha'],v['nativeFileSha'],v['xp'],v['level'],v['role'],v['realm'])==(p['actor'],p['session'],p['oldProfileSha'],p['oldFileSha'],3,3,o['role'],o['realm'].lower()),'wrong selected first service bridge evidence')
                milestones=self.journal._milestones(v['actor'],v['realm'],now)
                return len(milestones)==1 and digest(canonical(milestones))==p['selectedMilestoneSha']
        except (ValueError,TypeError,KeyError,AttributeError):return False
    def _plan_tag(self,p):return hmac.digest(self.lane,self.DOMAIN+b'PLAN\0'+self.fence_canonical(p.body()),'sha256')
    def prepare(self,p,old,oldtag,auth,authtag,permit,tag,now):
        need(type(p) is self.Plan and p.valid() and p.lane=='DUNGEON_REWARD' and p.intent==digest(permit),'wrong common migration plan')
        v=signed(permit,tag,self.keys['permit'],PERMIT);need((p.owner,p.session,p.nonce)==tuple(native_id(v[k]) for k in ('actor','session','nonce')) and (p.world,p.deployment)==(self.shared.world,self.shared.deployment) and p.observed<=now<=p.expires,'wrong exact migration scope')
        with self.journal.txn():
            self._gate(now);need(self._quote(old,oldtag,auth,authtag,v['nonce'],v['issued'])==(permit,tag) and now<v['expires'] and not self.journal.db.execute('SELECT 1 FROM selected_profile_migration WHERE actor=?',(v['actor'],)).fetchone(),'stale or prior migration')
        token=self.shared.reserve(p,self._plan_tag(p),now)
        with self.journal.txn():
            self._gate(now);self.journal.db.execute('INSERT INTO selected_profile_migration VALUES(?,?,?,?,?,?,?,?,?,\'reserved\',NULL,NULL)',(p.nonce,v['actor'],permit,tag,self.fence_canonical(p.body()),old,oldtag,auth,authtag))
        return token
    def _row(self,p):
        row=self.journal.db.execute('SELECT permit,permit_mac,plan,old,old_mac,auth,auth_mac,state,receipt,receipt_mac FROM selected_profile_migration WHERE nonce=?',(p.nonce,)).fetchone()
        need(row and row[2]==self.fence_canonical(p.body()) and digest(row[0])==p.intent,'wrong retained selected profile migration')
        return row
    def dispatch(self,p,now):
        with self.journal.txn():
            self._gate(now);row=self._row(p);v=signed(row[0],row[1],self.keys['permit'],PERMIT);need(row[7]=='reserved' and now<v['expires'] and self._quote(row[3],row[4],row[5],row[6],v['nonce'],v['issued'])==row[0:2],'stale exact migration')
        token=self.shared.start(p,self._plan_tag(p),now)
        try:
            with self.journal.txn():
                self._gate(now);need(self._row(p)[7]=='reserved','migration already dispatched');self.journal.db.execute('UPDATE selected_profile_migration SET state=\'started\' WHERE nonce=?',(p.nonce,))
        except BaseException:self.shared.quarantine(p);raise
        return token
    def expire_unstarted(self,p,now):
        need(self._row(p)[7]=='reserved','dispatched scope migration cannot expire')
        need(self.shared.expire(p,now) is True,'no independently confirmed common unstarted expiry')
        with self.journal.txn():
            self._gate(now);need(self._row(p)[7]=='reserved','migration was dispatched')
            self.journal.db.execute('DELETE FROM selected_profile_migration WHERE nonce=?',(p.nonce,))
    def _receipt(self,p,raw,tag,now):
        v=signed(raw,tag,self.keys['receipt'],SAVED);row=self._row(p);permit=signed(row[0],row[1],self.keys['permit'],PERMIT);old=signed(row[3],row[4],self.keys['old'],OLD)
        need(set(v)=={'scope','actor','session','nonce','permitSha','oldProfileSha','nativeFileSha','afterProfileSha','xp','level','role','profileRevision','milestones','observed'} and v['scope']==self.next and (v['actor'],v['session'],v['nonce'],v['permitSha'],v['oldProfileSha'])==(permit['actor'],permit['session'],p.nonce,p.intent,permit['oldProfileSha']) and type(v['profileRevision']) is int and v['profileRevision']==old['profileRevision']+1 and (v['xp'],v['level'],v['role'],v['milestones'])==(old['xp'],old['characterLevel'],old['role'],permit['milestones']) and p.observed<=ticks(v['observed'])<=now and v['observed']<permit['expires'],'wrong exact native migration receipt')
        need(hashid(v['nativeFileSha'])!=permit['oldFileSha'] and hashid(v['afterProfileSha'])!=permit['oldProfileSha'],'no native scope migration save')
        return self.Settlement(p,digest(raw+tag.encode()),v['nativeFileSha'],v['observed'])
    def durable_matches(self,s):
        try:r=self._row(s.plan);return r[7]=='settled' and self._receipt(s.plan,r[8],r[9],s.settled_tick)==s
        except (ValueError,TypeError,KeyError,AttributeError):return False
    def accept(self,p,raw,tag,now):
        s=self._receipt(p,raw,tag,now);state=self.shared.outstanding(p.owner)
        need((state is not None and state[0]==p and state[1] in ('started','quarantined') and state[2]<=s.settled_tick) or (state is None and self.durable_matches(s)),'selected migration not independently started')
        with self.journal.txn():
            self._gate(now);r=self._row(p)
            if r[7]=='settled':need(r[8:]==(raw,tag),'changed migration receipt')
            else:need(r[7]=='started','migration not started');self.journal.db.execute('UPDATE selected_profile_migration SET state=\'settled\',receipt=?,receipt_mac=? WHERE nonce=?',(raw,tag,p.nonce))
        need(self.durable_matches(s),'missing durable selected migration receipt')
        return self.shared.settle(s,hmac.digest(self.lane,self.DOMAIN+b'SETTLE\0'+self.fence_canonical(s.body()),'sha256'))
    def current_profile_matches(self,v,now):
        try:
            with (nullcontext() if self.journal.db.in_transaction else self.journal.txn()):
                self._gate(now);need(v['scope']==self.next,'wrong selected current scope')
                row=self.journal.db.execute('SELECT permit,permit_mac,plan,old,old_mac,receipt,receipt_mac FROM selected_profile_migration WHERE actor=? AND state=\'settled\'',(v['actor'],)).fetchone();need(row,'no exact selected migration')
                fields=json.loads(row[2]);fields.pop('schema')
                if not self.corrected:fields.pop('stage')
                p=self.Plan(**fields);receipt=signed(row[5],row[6],self.keys['receipt'],SAVED);permit=signed(row[0],row[1],self.keys['permit'],PERMIT)
                need(self._receipt(p,row[5],row[6],now).valid() and self.shared.release_permit(p) is not None and v['migrationProofSha']==p.intent and v['nativeProfileSha']==receipt['afterProfileSha'] and v['revision']==receipt['profileRevision'] and (v['xp'],v['level'],v['role'],v['milestones'])==(receipt['xp'],receipt['level'],receipt['role'],receipt['milestones']),'wrong selected current migration proof')
                milestones=self.journal._milestones(v['actor'],v['realm'],now);need(len(milestones)>=permit['milestones'] and digest(canonical(milestones[:permit['milestones']]))==permit['selectedMilestoneSha'],'selected milestone lineage changed')
                return True
        except (ValueError,KeyError,TypeError,AttributeError):return False
