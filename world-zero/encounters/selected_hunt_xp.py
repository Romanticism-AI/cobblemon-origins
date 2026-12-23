"""Independent corrected Woodland ordinary hunt XP authority, OFF by default.
No historical generation/terminal adoption. Selected native insertion, engagement,
actual ordinary victory and current saved player proof are independently signed.
Only existing sole earned profile; common XP owner fence; no automatic spawn.
"""
from pathlib import Path
import hmac,json
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks,native_id
from selected_guardian_journal import SelectedJournal
from native_stage33_rewards import Rewards
from stage33_owner_fence import Plan,Settlement,DOMAIN as FENCE,canonical as fence_wire
import corrected_owner_fence as corrected_fence
POLICY='ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-XP-POLICY-V1'
GEN='ORIGINS-STAGE33-CORRECTED-ORDINARY-GENERATION-V1'
ENG='ORIGINS-STAGE33-CORRECTED-ORDINARY-ENGAGEMENT-V1'
TERM='ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-TERMINAL-V1'
PROFILE='ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-PROFILE-V1'
SAVED='ORIGINS-STAGE33-CORRECTED-ORDINARY-HUNT-XP-SAVED-V1'
ARCHIVE='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
STAGE='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65'
SITES_PIN='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
class SelectedHuntXP:
    def __init__(self,journal,shared,approval,tag,approval_key,keys,now,*,population=None,explicit=False):
        need(explicit is True and type(journal) is SelectedJournal and set(keys)=={'generation','engagement','terminal','profile','receipt'},'explicit corrected ordinary hunt authority')
        from selected_ordinary_population import SelectedOrdinaryPopulation
        need(type(population) is SelectedOrdinaryPopulation and population.j is journal and population.a['policySha']==SITES_PIN and keys['generation']==population.keys['generation'] and keys['engagement']==population.keys['engagement'],'exact same corrected physical population lifecycle required')
        self.j,self.shared,self.keys=journal,shared,dict(keys);self.population=population;self.lane=shared.keys['XP'];self.sites=population.sites
        self.corrected=type(shared) is corrected_fence.CorrectedOwnerFenceJournal;self.terminal_ingress=None
        if 'survey' in journal.keys:need(self.corrected,'actual corrected native XP requires corrected owner fence')
        if self.corrected:need((shared.stage,shared.geometry,shared.packset)==(journal.scope['stage'],journal.scope['archive'],journal.scope['packset']),'exact corrected owner scope')
        self.Plan,self.Settlement,self.FENCE,self.fence_wire=(corrected_fence.Plan,corrected_fence.Settlement,corrected_fence.DOMAIN,corrected_fence.canonical) if self.corrected else (Plan,Settlement,FENCE,fence_wire)
        independent=[approval_key,journal.deploy_key,*journal.keys.values(),*keys.values(),*(population.keys[k] for k in ('prepared','reservation','absence')),*shared.keys.values(),shared._coordinator]
        need(all(type(k) is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'independent native hunt authorities')
        a=signed(approval,tag,approval_key,POLICY)
        need((journal.scope['archive'],journal.scope['stage'])==(ARCHIVE,STAGE) and (native_id(journal.scope['world']),native_id(journal.scope['deployment']))==(shared.world,shared.deployment),'stable explicitly selected Woodland only')
        need(set(a)=={'scope','review','keys','lane','sitePolicy','retentionSha','nativeHostSha','issued','expires'} and a['scope']==journal.scope and a['review']=='explicit-corrected-ordinary-native-hunt-xp-no-spawn' and a['keys']=={k:digest(v) for k,v in keys.items()} and a['lane']==digest(self.lane) and a['sitePolicy']==SITES_PIN and ticks(a['issued'])<=now<ticks(a['expires']),'wrong exact corrected ordinary hunt policy')
        need(hashid(a['retentionSha'])==population.a['geometryRetentionSha'] and a['retentionSha']!=hashid(a['nativeHostSha']),'independent installed site/host proof hashes')
        self.approval=(approval,tag,digest(approval_key));self.a=a
        self.j.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_hunt_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_hunt_terminal(terminal TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,entity TEXT UNIQUE NOT NULL,pokemon TEXT UNIQUE NOT NULL,battle TEXT UNIQUE NOT NULL,actor TEXT NOT NULL,session TEXT NOT NULL,gen BLOB NOT NULL,gen_mac TEXT NOT NULL,eng BLOB NOT NULL,eng_mac TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,UNIQUE(slot,generation),CHECK(entity<>pokemon));
CREATE TABLE IF NOT EXISTS corrected_hunt_identity(id TEXT PRIMARY KEY,terminal TEXT NOT NULL REFERENCES corrected_hunt_terminal(terminal));
CREATE TABLE IF NOT EXISTS corrected_hunt_actor_ref(id TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS corrected_hunt_operation(nonce TEXT PRIMARY KEY,terminal TEXT UNIQUE NOT NULL REFERENCES corrected_hunt_terminal(terminal),plan BLOB NOT NULL,marker BLOB NOT NULL,profile BLOB NOT NULL,profile_mac TEXT NOT NULL,state TEXT NOT NULL,receipt BLOB,receipt_mac TEXT);
""")
        with self.j.txn():
            self.j.db.execute('INSERT OR IGNORE INTO corrected_hunt_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
    def _gate(self,now):
        self.j._gate(now);need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin FROM corrected_hunt_policy WHERE id=1').fetchone()==self.approval,'inactive corrected hunt policy')
    def _sources(self,g,gt,e,et,t,tt,now,*,fresh=False):
        gen=signed(g,gt,self.keys['generation'],GEN);eng=signed(e,et,self.keys['engagement'],ENG);term=signed(t,tt,self.keys['terminal'],TERM)
        ids=('scope','slot','generation','entity','pokemon')
        need(set(gen)==set(ids)|{'species','family','realm','level','region','witness','mode','observed','insertionProofSha','retentionProofSha'} and all(gen[k]==term[k] for k in ids) and gen['scope']==self.j.scope and gen['mode']=='ordinary-battle-v2' and type(gen['generation']) is int and gen['generation']>0,'wrong exact corrected ordinary generation')
        site=self.sites[gen['slot']]
        need(all(gen[k]==site[k] for k in ('species','family','realm','level','region','witness')) and hashid(gen['insertionProofSha'])!=hashid(gen['retentionProofSha']),'wrong reviewed ordinary site/physical proof')
        seat=(*ids,'actor','session','lead','battle')
        need(set(eng)==set(seat)|{'generationSha','observed','authProofSha','regionalProofSha','reservationProofSha'} and all(eng[k]==term[k] for k in seat) and eng['generationSha']==digest(g),'wrong exact original ordinary engagement')
        need(len({hashid(eng[k]) for k in ('authProofSha','regionalProofSha','reservationProofSha')})==3,'ordinary engagement authority alias')
        need(set(term)==set(seat)|{'generationSha','engagementSha','started','ended','observed','reason','faintedAt','faced'} and term['generationSha']==digest(g) and term['engagementSha']==digest(e) and term['reason']=='NATIVE_PVW_DEFEAT' and term['faced'] is True and type(term['faintedAt']) is int and term['faintedAt']>=0,'actual stock ordinary native defeat required')
        actual=[hexid(term[k]) for k in ('entity','pokemon','actor','session','lead','battle')]
        need(len(set([*actual,self.j.scope['deployment'],self.j.scope['world']]))==8 and ticks(gen['observed'])<=ticks(eng['observed'])<=ticks(term['started'])<=ticks(term['ended'])<=ticks(term['observed'])<=now and term['observed']-term['ended']<=40 and term['ended']-term['started']<=12000 and (not fresh or now-term['observed']<=1200),'wrong ordinary original native timing or alias')
        return gen,eng,term
    def terminal(self,g,gt,e,et,t,tt,now):
        with self.j.txn():
            self._gate(now);gen,eng,v=self._sources(g,gt,e,et,t,tt,now,fresh=True);self.population.exact_terminal_ingress(g,gt,e,et,t,tt,v,now);d=digest(t);ids=(v['entity'],v['pokemon'],v['battle'])
            row=self.j.db.execute('SELECT slot,generation,entity,pokemon,battle,actor,session,gen,gen_mac,eng,eng_mac,raw,mac FROM corrected_hunt_terminal WHERE terminal=?',(d,)).fetchone()
            actor_refs=(v['actor'],v['session'],v['lead']);wanted=(v['slot'],v['generation'],*ids,v['actor'],v['session'],g,gt,e,et,t,tt)
            if row is not None:
                need(row==wanted and set(self.j.db.execute('SELECT id FROM corrected_hunt_identity WHERE terminal=?',(d,)))=={(x,) for x in ids} and all(self.j.db.execute('SELECT 1 FROM corrected_hunt_actor_ref WHERE id=?',(x,)).fetchone() for x in actor_refs),'changed ordinary terminal replay');return d
            need(not any(self.j.db.execute('SELECT 1 FROM corrected_hunt_identity WHERE id=?',(x,)).fetchone() for x in actor_refs) and not any(self.j.db.execute('SELECT 1 FROM corrected_hunt_actor_ref WHERE id=?',(x,)).fetchone() for x in ids),'cross-generation actor/target identity alias')
            self.j.db.execute('INSERT INTO corrected_hunt_terminal VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(d,*wanted))
            for ident in actor_refs:self.j.db.execute('INSERT OR IGNORE INTO corrected_hunt_actor_ref VALUES(?)',(ident,))
            for ident in ids:self.j.db.execute('INSERT INTO corrected_hunt_identity VALUES(?,?)',(ident,d))
            return d
    def _terminal(self,terminal,now):
        row=self.j.db.execute('SELECT slot,generation,entity,pokemon,battle,actor,session,gen,gen_mac,eng,eng_mac,raw,mac FROM corrected_hunt_terminal WHERE terminal=?',(hashid(terminal),)).fetchone();need(row and digest(row[11])==terminal,'missing exact corrected native terminal')
        g,e,v=self._sources(*row[7:],now);self.population.retained_terminal(*row[7:],v,now);need(row[:7]==tuple(v[k] for k in ('slot','generation','entity','pokemon','battle','actor','session')) and set(self.j.db.execute('SELECT id FROM corrected_hunt_identity WHERE terminal=?',(terminal,)))=={(v[k],) for k in ('entity','pokemon','battle')} and all(self.j.db.execute('SELECT 1 FROM corrected_hunt_actor_ref WHERE id=?',(v[k],)).fetchone() for k in ('actor','session','lead')),'damaged ordinary identity burns')
        return g,e,v
    def _profile(self,raw,tag,now):
        p=signed(raw,tag,self.keys['profile'],PROFILE)
        need(p['scope']==self.j.scope and ticks(p['observed'])<=now<=p['observed']+40 and p['revision']>0,'exact fresh selected sole earned profile')
        # Reuse profile arithmetic only; no historical source or key adaptation.
        Rewards._checked_profile(self,p)
        return p
    _level=staticmethod(Rewards._level)
    def _quote(self,terminal,raw,tag,now):
        if self.corrected:
            from selected_ordinary_terminal_ingress import SelectedOrdinaryTerminalIngress
            need(type(self.terminal_ingress) is SelectedOrdinaryTerminalIngress and self.terminal_ingress.xp is self and self.terminal_ingress.source_locked(terminal,now)['terminalSha']==terminal,'corrected XP requires same exact durable native terminal ingress')
        g,_,v=self._terminal(terminal,now);p=self._profile(raw,tag,now)
        need(p['actor']==v['actor'] and p['session']==v['session'] and p['realm']==g['realm'].lower() and now-v['observed']<=1200 and p['observed']>=v['observed'],'foreign or stale ordinary victory/current profile')
        proofs=self.j._milestones(p['actor'],p['realm'],now);need(len(proofs)>=p['milestones'],'current earned regional milestones damaged')
        site=self.sites[v['slot']];n=p['milestones'];lv=p['level'];xp=p['xp'];cohort=site['level']
        reason='LEVEL_CAP' if lv==10 else 'LEVEL_RANGE' if abs(cohort-lv)>1 else 'REGIONAL_MILESTONE_REQUIRED' if cohort>=7 and n<2 or cohort>=4 and n<1 else 'MILESTONE_REQUIRED' if lv==3 and xp==5 and n==0 or lv==6 and xp==20 and n==1 else 'EARNED'
        after=xp+int(reason=='EARNED');level=self._level(after);claim=digest(canonical([POLICY,self.j.scope,terminal]))
        return dict(scope=self.j.scope,claim=claim,terminal=terminal,slot=v['slot'],generation=v['generation'],actor=p['actor'],session=p['session'],realm=p['realm'],role=p['role'],beforeProfileSha=p['nativeProfileSha'],beforeFileSha=p['nativeFileSha'],beforeRevision=p['revision'],beforeXp=xp,beforeLevel=lv,beforePoints=p['points'],afterRevision=p['revision']+1,xp=after,level=level,points=p['points']+int(level>lv),talents=p['talents'],milestones=n,outcome=reason)
    def quote(self,terminal,raw,tag,now):
        with self.j.txn():
            self._gate(now);need(not self.j.db.execute('SELECT 1 FROM corrected_hunt_operation WHERE terminal=?',(terminal,)).fetchone(),'ordinary terminal already reserved');return self._quote(terminal,raw,tag,now)
    def _tag(self,p):return hmac.digest(self.lane,self.FENCE+b'PLAN\0'+self.fence_wire(p.body()),'sha256')
    def prepare(self,p,terminal,raw,tag,now):
        m=self.quote(terminal,raw,tag,now);need(type(p) is self.Plan and p.valid() and p.lane=='XP' and (p.world,p.deployment)==(self.shared.world,self.shared.deployment) and (p.owner,p.session)==(native_id(m['actor']),native_id(m['session'])) and p.intent==digest(canonical(m)),'wrong common XP owner plan')
        token=self.shared.reserve(p,self._tag(p),now)
        with self.j.txn():
            self._gate(now);self.j.db.execute('INSERT INTO corrected_hunt_operation VALUES(?,?,?,?,?,?,\'reserved\',NULL,NULL)',(p.nonce,terminal,self.fence_wire(p.body()),canonical(m),raw,tag))
        return token
    def _row(self,p):
        row=self.j.db.execute('SELECT terminal,plan,marker,profile,profile_mac,state,receipt,receipt_mac FROM corrected_hunt_operation WHERE nonce=?',(p.nonce,)).fetchone();need(row and row[1]==self.fence_wire(p.body()) and digest(row[2])==p.intent,'wrong immutable XP operation');return row
    def dispatch(self,p,now):
        with self.j.txn():
            self._gate(now);r=self._row(p);need(r[5]=='reserved' and canonical(self._quote(r[0],r[3],r[4],now))==r[2],'stale exact XP projection')
        token=self.shared.start(p,self._tag(p),now)
        try:
            with self.j.txn():
                self._gate(now);need(self._row(p)[5]=='reserved','already started');self.j.db.execute('UPDATE corrected_hunt_operation SET state=\'started\' WHERE nonce=?',(p.nonce,))
        except BaseException:self.shared.quarantine(p);raise
        return token
    def expire_unstarted(self,p,now):
        need(self._row(p)[5]=='reserved' and self.shared.expire(p,now) is True,'no independently verified unstarted XP expiry')
        with self.j.txn():
            self._gate(now);need(self._row(p)[5]=='reserved','started XP cannot expire');self.j.db.execute('DELETE FROM corrected_hunt_operation WHERE nonce=?',(p.nonce,))
    def _receipt(self,p,raw,tag,now):
        if self.j.db.in_transaction:return self._receipt_locked(p,raw,tag,now)
        with self.j.txn():return self._receipt_locked(p,raw,tag,now)
    def _receipt_locked(self,p,raw,tag,now):
        self._gate(now);r=self._row(p);m=json.loads(r[2]);
        if self.corrected:need(self.terminal_ingress is not None and self.terminal_ingress.source_locked(r[0],now)['terminalSha']==r[0],'missing shared terminal ingress at XP commit')
        _,_,terminal=self._terminal(r[0],now);need(m['terminal']==r[0] and m['actor']==terminal['actor'] and m['session']==terminal['session'],'damaged exact consumed native terminal');v=signed(raw,tag,self.keys['receipt'],SAVED)
        need(set(v)=={'scope','claim','terminal','nonce','actor','session','markerSha','nativeFileSha','afterProfileSha','after','observed'} and all(v[k]==m[k] for k in ('scope','claim','terminal','actor','session')) and v['nonce']==p.nonce and v['markerSha']==p.intent and p.observed<=ticks(v['observed'])<=now and hashid(v['afterProfileSha'])!=m['beforeProfileSha'] and hashid(v['nativeFileSha'])!=m['beforeFileSha'],'wrong exact native XP save')
        need(v['after']=={k:m[k] for k in ('afterRevision','xp','level','points','role','milestones','talents','outcome')},'changed XP result')
        return self.Settlement(p,digest(raw+tag.encode()),v['nativeFileSha'],v['observed'])
    def durable_matches(self,s):
        try:r=self._row(s.plan);return r[5]=='settled' and self._receipt(s.plan,r[6],r[7],s.settled_tick)==s
        except (ValueError,TypeError,KeyError,AttributeError):return False
    def accept(self,p,raw,tag,now):
        s=self._receipt(p,raw,tag,now);state=self.shared.outstanding(p.owner)
        need((state is not None and state[0]==p and state[1] in ('started','quarantined') and state[2]<=s.settled_tick) or (state is None and self.durable_matches(s)),'XP mutation not independently started')
        with self.j.txn():
            self._gate(now);r=self._row(p)
            if r[5]=='settled':need(r[6:]==(raw,tag),'changed settled XP receipt')
            else:need(r[5]=='started','XP not started');self.j.db.execute('UPDATE corrected_hunt_operation SET state=\'settled\',receipt=?,receipt_mac=? WHERE nonce=?',(raw,tag,p.nonce))
        need(self.durable_matches(s),'missing durable exact XP')
        return self.shared.settle(s,hmac.digest(self.lane,self.FENCE+b'SETTLE\0'+self.fence_wire(s.body()),'sha256'))
