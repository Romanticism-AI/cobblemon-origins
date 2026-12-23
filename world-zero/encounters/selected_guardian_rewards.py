"""Explicit selected corrected journal reward authority.
No historical database adoption, automatic scope migration, native grant or activation."""
from native_stage33_rewards import Rewards,BIND,MEMBER,REWARD,canonical,digest,need,hexid,hashid,ticks,REALMS
from selected_guardian_journal import SelectedJournal,SITES
from native_stage33_scheduler import signed
FRESH="ORIGINS-STAGE33-CORRECTED-FRESH-FIRST-SERVICE-V1"

class _SelectedCompletion:
    def __init__(self,journal):
        need(type(journal) is SelectedJournal and 'completion' in journal.keys,'exact selected completion journal')
        self.journal=journal;self.db=journal.db;self.scope=journal.scope;self.deployment_key=journal.deploy_key;self.event_keys=journal.keys
        self.entries={site:dict(id=site,realm=realm,level=level) for site,(realm,level) in SITES.items()}
    def _verified_transaction(self):return self.journal.txn()
    def _deployment(self,now):
        self.journal._gate(now);return True
    def _lineage(self,actor,site,now):
        row=self.db.execute('SELECT run,completed FROM selected_milestone WHERE actor=? AND site=?',(actor,site)).fetchone()
        if row is None:return None
        proof=self._exact_run_lineage(actor,site,row[0],now)
        return proof if proof is not None and proof['completed']==row[1] else None
    def _exact_run_lineage(self,actor,site,run,now):
        try:
            proof=self.journal._completion(run,now)
            need(proof['site']==site and actor in {a[0] for a in proof['seats']},'wrong selected original actor')
            return proof
        except (ValueError,TypeError,KeyError):return None

class SelectedRewards(Rewards):
    """Same reward state machine, separate exact selected deployment and
    selected corrected-native completion/party journal only."""
    def __init__(self,journal,shared,policy,policy_mac,policy_key,keys,now,*,effect_key=None,migration_authority=None,fresh_origin_key=None,explicit=False):
        need(explicit is True and type(journal) is SelectedJournal,'explicit selected corrected reward authority')
        from selected_scope_migration import ScopeMigration
        need(migration_authority is None or type(migration_authority) is ScopeMigration and migration_authority.journal is journal and migration_authority.shared is shared and all(x not in migration_authority.keys.values() for x in [policy_key,*keys.values(),*(() if fresh_origin_key is None else (fresh_origin_key,))]),'independent selected migration authority')
        from corrected_owner_fence import CorrectedOwnerFenceJournal
        if 'survey' in journal.keys:need(type(shared) is CorrectedOwnerFenceJournal,'actual selected guardian reward requires corrected owner fence')
        self.journal=journal;self.migration_authority=migration_authority
        self._initialize(_SelectedCompletion(journal),shared,policy,policy_mac,policy_key,keys,now,effect_key=effect_key,review='explicit-selected-dungeon-reward-native-saved-no-item-grant',fresh_origin_key=fresh_origin_key)
        self.journal.db.execute('CREATE TABLE IF NOT EXISTS selected_fresh_origin_reward(actor TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,sha TEXT NOT NULL UNIQUE)')
    def _fresh(self,raw,tag,now):
        need(self.fresh_origin_key is not None,'fresh corrected native origin authority OFF')
        f=signed(raw,tag,self.fresh_origin_key,FRESH)
        need(set(f)=={'scope','actor','session','realm','role','level','xp','points','talents','originRevision','phase','observed','markerSavedTick','nativeProfileSha','nativeFileSha','originAttachment','paidReceiptSha'} and f['scope']==self.journal.scope and f['phase']=='PAID' and f['originAttachment']=='origins:corrected_origin_profile' and f['originRevision']==5 and f['level']==3 and f['xp']==3 and ticks(f['markerSavedTick'])<=ticks(f['observed'])<=ticks(now)<=f['observed']+40,'exact current fresh corrected PAID origin')
        need(len({hashid(f[k]) for k in ('nativeProfileSha','nativeFileSha','paidReceiptSha')})==3,'fresh native proof hash alias')
        normal={k:f[k] for k in ('scope','actor','session','realm','role','level','xp','points','talents','originRevision','observed','nativeProfileSha','nativeFileSha')}
        self._checked_profile(dict(normal,milestones=0,revision=0))
        need(len(self.journal._milestones(f['actor'],f['realm'],now))==1,'fresh origin reward requires exact selected L3 milestone')
        return f
    def register_fresh_origin(self,raw,tag,now):
        with self.journal.txn():
            self._gate(now);f=self._fresh(raw,tag,now);d=digest(raw);row=self.journal.db.execute('SELECT raw,mac,sha FROM selected_fresh_origin_reward WHERE actor=?',(f['actor'],)).fetchone()
            if row is not None and row!=(raw,tag,d):
                old=signed(row[0],row[1],self.fresh_origin_key,FRESH)
                need(now>ticks(old['observed'])+40,'one active independent fresh origin proof per actor')
                self.journal.db.execute('DELETE FROM selected_fresh_origin_reward WHERE actor=?',(f['actor'],));row=None
            if row is None:self.journal.db.execute('INSERT INTO selected_fresh_origin_reward VALUES(?,?,?,?)',(f['actor'],raw,tag,d))
            return d
    def _fresh_matches(self,v,now):
        row=self.journal.db.execute('SELECT raw,mac,sha FROM selected_fresh_origin_reward WHERE actor=?',(v['actor'],)).fetchone()
        need(row and row[2]==digest(row[0])==v['originFreshSha'],'missing independently signed current fresh origin')
        f=self._fresh(row[0],row[1],now)
        need(all(f[k]==v[k] for k in ('scope','actor','session','realm','role','level','xp','points','talents','originRevision','observed','nativeProfileSha','nativeFileSha')),'fresh origin reward profile differs from independent native proof')
        return True
    def _profile(self,raw,tag,now):
        from native_stage33_rewards import PROFILE
        v=self._envelope(raw,tag,'profile',PROFILE,now)
        if 'originRevision' in v:
            need('migrationProofSha' not in v and ('originFreshSha' in v)!=('originBridgeSha' in v),'exactly one first-service authority required')
            k='originFreshSha' if 'originFreshSha' in v else 'originBridgeSha'
            need(self._fresh_matches(v,now) if k=='originFreshSha' else self.migration_authority is not None and self.migration_authority.first_service_matches(v,now),'selected first origin requires independent exact authority')
            normal=dict(v);proof=normal.pop(k);checked=self._checked_profile(normal);return dict(checked,**{k:proof})
        if 'migrationProofSha' not in v:return super()._profile(raw,tag,now)
        need(self.migration_authority is not None and self.migration_authority.journal is self.journal and self.migration_authority.shared is self.shared and self.migration_authority.current_profile_matches(v,now),'wrong selected same-file scope migration proof')
        # The already verified same authority signs the same normal profile fields;
        # no altered native wire is retained or treated as independently signed.
        normal=dict(v);normal.pop('migrationProofSha')
        return self._checked_profile(normal)
    def bind_faction(self,raw,tag,now):
        with self.s._verified_transaction():
            self._gate(now);v=self._envelope(raw,tag,'binding',BIND,now)
            need(set(v)=={'scope','run','realm','faction','admissionSha','roster','observed','memberships'},'exact selected faction binding')
            hexid(v['faction']);hexid(v['run']);hashid(v['admissionSha'])
            p,row=self.journal._row(v['run'],now);a=self.journal._admission(p,row[2],row[3])
            need(row[4]=='admitted' and p['mode']=='pair' and SITES[p['site']]==(v['realm'],10) and v['admissionSha']==digest(row[2]) and v['observed']==a['observed'] and v['roster']==[x[:2] for x in p['seats']] and len(v['memberships'])==2 and len(set(map(hashid,v['memberships'])))==2,'exact original capstone faction admission')
            self.s.db.execute('INSERT OR IGNORE INTO native33_reward_faction_binding VALUES(?,?,?)',(v['run'],raw,tag))
            need(self.s.db.execute('SELECT raw,mac FROM native33_reward_faction_binding WHERE run=?',(v['run'],)).fetchone()==(raw,tag),'changed selected original faction binding')
    def faction_entitlement(self,raw,tag,now):
        with self.s._verified_transaction():
            self._gate(now);m=self._envelope(raw,tag,'member',MEMBER,now)
            need(set(m)=={'scope','actor','session','realm','faction','observed','expires','membershipProofSha'} and m['realm'] in REALMS,'exact selected member lease')
            for k in ('actor','session','faction'):hexid(m[k])
            hashid(m['membershipProofSha']);need(now<ticks(m['expires'])<=m['observed']+80,'expired selected member lease')
            candidates=[]
            for run,braw,btag in self.s.db.execute('SELECT run,raw,mac FROM native33_reward_faction_binding'):
                b=self._envelope(braw,btag,'binding',BIND,now,False)
                if b['realm']!=m['realm']:continue
                p,row=self.journal._row(run,now)
                if row[4]!='complete':continue
                need(b['admissionSha']==digest(row[2]) and b['roster']==[x[:2] for x in p['seats']],'damaged selected binding')
                proof=self.journal._completion(run,now);candidates.append((proof['completed'],run,b['faction'],canonical(proof)))
            need(candidates,'no exact selected victorious duo capstone')
            _,run,faction,lineage=min(candidates)
            self.s.db.execute('INSERT OR IGNORE INTO native33_reward_faction VALUES(?,?,?,?)',(m['realm'],run,faction,lineage))
            need(self.s.db.execute('SELECT run,faction,lineage FROM native33_reward_faction WHERE realm=?',(m['realm'],)).fetchone()==(run,faction,lineage) and faction==m['faction'],'not exact first selected winning faction')
            return dict(scope=self.s.scope,realm=m['realm'],faction=faction,actor=m['actor'],session=m['session'],maxHealthBasisPoints=200,observed=m['observed'],expires=m['expires'],credentialProofSha=digest(lineage))
