"""Explicit selected corrected journal reward authority.
No historical database adoption, automatic scope migration, native grant or activation."""
from native_stage33_rewards import Rewards,BIND,MEMBER,REWARD,canonical,digest,need,hexid,hashid,ticks,REALMS
from selected_guardian_journal import SelectedJournal,SITES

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
    def __init__(self,journal,shared,policy,policy_mac,policy_key,keys,now,*,effect_key=None,migration_authority=None,explicit=False):
        need(explicit is True and type(journal) is SelectedJournal,'explicit selected corrected reward authority')
        from selected_scope_migration import ScopeMigration
        need(migration_authority is None or type(migration_authority) is ScopeMigration and migration_authority.journal is journal and migration_authority.shared is shared and all(x not in migration_authority.keys.values() for x in [policy_key,*keys.values()]),'independent selected migration authority')
        self.journal=journal;self.migration_authority=migration_authority
        self._initialize(_SelectedCompletion(journal),shared,policy,policy_mac,policy_key,keys,now,effect_key=effect_key,review='explicit-selected-dungeon-reward-native-saved-no-item-grant')
    def _profile(self,raw,tag,now):
        from native_stage33_rewards import PROFILE
        v=self._envelope(raw,tag,'profile',PROFILE,now)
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
