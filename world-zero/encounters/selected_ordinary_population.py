"""Corrected Woodland ordinary-only generation lifecycle, default OFF.
Distinct selected scope and raw independent host proofs; no historical ledger
migration, no auto-respawn, no capture alias. Actual saved absence before rearm.
"""
import json,hmac
from pathlib import Path
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from selected_guardian_journal import SelectedJournal
from selected_hunt_xp import ARCHIVE,STAGE,GEN,ENG,TERM
APPROVAL='ORIGINS-STAGE33-CORRECTED-ORDINARY-POPULATION-POLICY-V1'
PREPARED='ORIGINS-STAGE33-CORRECTED-ORDINARY-PREPARED-V1'
RESERVE='ORIGINS-STAGE33-CORRECTED-ORDINARY-FIRST-ENGAGEMENT-V1'
ABSENCE='ORIGINS-STAGE33-CORRECTED-ORDINARY-SAVED-ABSENCE-V1'
RELEASE='ORIGINS-STAGE33-CORRECTED-ORDINARY-RESERVATION-RELEASE-V1'
STATIC='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE'
POLICY_PIN='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
POLICY_PATH=Path(__file__).resolve().parents[1]/'qa/evidence/Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json'
def sites(raw,pin,scope):
    need(type(raw) is bytes and digest(raw)==hashid(pin)==POLICY_PIN,'wrong exact reviewed corrected physical policy')
    p=json.loads(raw)
    need(p['geometry']==scope['archive']==ARCHIVE and p['stage']==scope['stage']==STAGE and p['packset']==scope['packset'] and p['nativeActivation'] is False and p['nativeActiveBeds']==0 and p['ratesApproved'] is False and p['physicalBeds']==72 and p['staticGroundCandidates']==40 and p['heldBeds']==32,'wrong unmounted corrected policy scope')
    rows={x['slot']:x for x in p['rows']};need(len(rows)==len(p['rows'])==72 and sum(r['disposition']==STATIC for r in rows.values())==p['staticGroundCandidates'] and sum(r['disposition']=='HELD' for r in rows.values())==p['heldBeds'],'wrong exact physical cohort')
    hashid(p['nativeGuardProof']);out={}
    for slot,r in rows.items():
        if r['disposition']!=STATIC:continue
        need(r['nativeActivation'] is False and r['actualBodySupportExact'] is True and r['sampledEyeRayClear'] is True and r['declaredGroundLocomotion'] is True and r['declaredFlying'] is False and not r['holds'] and r['slot']==r['site']+'/bed-01' and r['realm'] in ('Articuno','Zapdos','Moltres') and type(r['level']) is int and 1<=r['level']<=10 and r['characterLevelFloor']==r['level'] and r['regionalMilestoneFloor']==(6 if r['level']>=7 else 3 if r['level']>=4 else 0) and r['dayWindow'] in ('any','night','dusk-night') and 0<ticks(r['cooldownMinTicks'])<=ticks(r['cooldownMaxTicks']),'bad static native candidate')
        need(r['canonicalPlacement']['realm']==r['realm'] and int(r['canonicalPlacement']['level'])==r['level'] and r['canonicalPlacement']['family']==r['family'],'wrong canonical static placement')
        need(r['nativeGuardProof']==p['nativeGuardProof'],'wrong row native guard proof');hashid(r['regionSha']);hashid(r['cellWitness']);hashid(r['nativeSpeciesSha256'])
        out[slot]=dict(r,witness=r['cellWitness'],region=r['regionSha'])
    return p,out
class SelectedOrdinaryPopulation:
    def __init__(self,journal,policy_raw,approval,tag,approval_key,keys,now,*,physical=None,explicit=False):
        need(explicit is True and type(journal) is SelectedJournal and set(keys)=={'prepared','generation','reservation','engagement','absence'},'explicit corrected ordinary population')
        from corrected_physical_mode_fence import CorrectedPhysicalModeFence
        need((physical is None and 'survey' not in journal.keys) or (type(physical) is CorrectedPhysicalModeFence and physical.j is journal),'strict corrected ordinary requires same shared physical ledger')
        self.j,self.keys=journal,dict(keys);self.physical=physical
        independent=[approval_key,journal.deploy_key,*journal.keys.values(),*keys.values(),*(() if physical is None else (physical._key,))];need(all(type(k) is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'independent native population signers')
        a=signed(approval,tag,approval_key,APPROVAL);self.policy,self.sites=sites(policy_raw,a['policySha'],journal.scope)
        need(set(a)=={'scope','review','keys','policySha','geometryRetentionSha','nativeHostSha','issued','expires'} and a['scope']==journal.scope and a['review']=='explicit-corrected-static-ordinary-candidate-no-auto-spawn' and a['keys']=={k:digest(v) for k,v in keys.items()} and ticks(a['issued'])<=now<ticks(a['expires']) and hashid(a['geometryRetentionSha'])==self.policy['nativeGuardProof'] and a['geometryRetentionSha']!=hashid(a['nativeHostSha']),'wrong selected ordinary approval')
        self.a=a;self.approval=(approval,tag,digest(approval_key),policy_raw)
        self.j.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_population_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL,policy BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_population_generation(slot TEXT NOT NULL,generation INTEGER NOT NULL,state TEXT NOT NULL,entity TEXT UNIQUE NOT NULL,pokemon TEXT UNIQUE NOT NULL,prepared BLOB NOT NULL,prepared_mac TEXT NOT NULL,insertion_tick INTEGER,bound BLOB,bound_mac TEXT,reservation BLOB,reservation_mac TEXT,engagement BLOB,engagement_mac TEXT,battle TEXT UNIQUE,terminal BLOB,terminal_mac TEXT,absence BLOB,absence_mac TEXT,ready_at INTEGER,PRIMARY KEY(slot,generation));
CREATE UNIQUE INDEX IF NOT EXISTS corrected_population_live_slot ON corrected_population_generation(slot) WHERE state<>'retired';
CREATE TABLE IF NOT EXISTS corrected_population_identity(id TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_population_actor_ref(id TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS corrected_population_attempt(reservation TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,release BLOB,release_mac TEXT);
""")
        with self.j.txn():
            self.j.db.execute('INSERT OR IGNORE INTO corrected_population_policy VALUES(1,?,?,?,?)',self.approval);self._gate(now)
    def _gate(self,now):
        self.j._gate(now);need(self.a['issued']<=ticks(now)<self.a['expires'] and self.j.db.execute('SELECT raw,mac,pin,policy FROM corrected_population_policy WHERE id=1').fetchone()==self.approval,'inactive exact corrected population policy')
    def _site(self,slot):need(slot in self.sites,'held or unknown corrected native bed');return self.sites[slot]
    def _row(self,slot,generation):
        r=self.j.db.execute('SELECT state,entity,pokemon,prepared,prepared_mac,insertion_tick,bound,bound_mac,reservation,reservation_mac,engagement,engagement_mac,battle,terminal,terminal_mac,absence,absence_mac,ready_at FROM corrected_population_generation WHERE slot=? AND generation=?',(slot,generation)).fetchone();need(r,'missing corrected physical generation');ids={r[1],r[2]}|({r[12]} if r[12] is not None else set());need(set(self.j.db.execute('SELECT id FROM corrected_population_identity WHERE slot=? AND generation=?',(slot,generation)))=={(x,) for x in ids},'damaged physical generation identity burns')
        if self.physical is not None:
            v=self.physical.assert_locked('ordinary-battle-v2',slot,generation,r[1],r[2]);need(v['preparedSha']==digest(r[3]) and (r[6] is None or v['boundSha']==digest(r[6])) and v['state']==('held' if r[0] in ('prepared','inserting') else 'retired' if r[0]=='retired' else 'active'),'changed shared ordinary physical lifecycle')
            if r[8] is not None:
                a=signed(r[8],r[9],self.keys['reservation'],RESERVE);need(all(self.physical._reference(a[x]) for x in ('actor','session','lead')),'damaged retained original participant refs')
                if r[0] in ('reserved','engaged'):self.physical.assert_seat_locked('ordinary-battle-v2',slot,generation,a['actor'],a['session'],a['lead'])
            if r[0] not in ('reserved','engaged'):need(self.physical._seat(slot,generation) is None,'unexpected lingering ordinary participant seat')
            if r[12] is not None:
                burn=self.physical.identity_locked(r[12]);need(burn and (burn['slot'],burn['generation'],burn['mode'],burn['kind'])==(slot,generation,'ordinary-battle-v2','battle'),'changed shared native battle burn')
        return r
    def _base(self,v):
        need(v['scope']==self.j.scope and type(v['generation']) is int and v['generation']>0 and hexid(v['entity'])!=hexid(v['pokemon']),'wrong corrected physical generation')
        need(len({v['entity'],v['pokemon'],self.j.scope['deployment'],self.j.scope['world']})==4,'corrected target alias')
        return self._site(v['slot'])
    def _site_fields(self,v,s):
        need(all(v[k]==s[k] for k in ('species','family','realm','level','region','witness')) and v['mode']=='ordinary-battle-v2','wrong exact corrected static species/geometry')
    def _gate_actor(self,v,s,now):
        need(len({hexid(v['actor']),hexid(v['session']),v['entity'],v['pokemon'],self.j.scope['deployment'],self.j.scope['world']})==6 and type(v['characterLevel']) is int and s['characterLevelFloor']<=v['characterLevel']<=10 and len({hashid(v[k]) for k in ('profileProofSha','authProofSha','regionalProofSha')})==3,'wrong corrected actual actor gate')
        milestones=self.j._milestones(v['actor'],s['realm'].lower(),now)
        want=v['regionalMilestoneLevel'];need(type(want) is int and want in (0,3,6,10) and s['regionalMilestoneFloor']<=want<=(0,3,6,10)[len(milestones)] and digest(canonical(milestones[:(0,3,6,10).index(want)]))==v['regionalProofSha'],'missing exact selected regional milestone')
    def _prepared(self,raw,tag,now):
        v=signed(raw,tag,self.keys['prepared'],PREPARED)
        need(set(v)=={'scope','slot','generation','entity','pokemon','species','family','realm','level','region','witness','mode','observed','dayTime','actor','session','characterLevel','regionalMilestoneLevel','profileProofSha','authProofSha','regionalProofSha','retentionProofSha'} and ticks(v['observed'])<=now,'exact native prepared ordinary proof')
        s=self._base(v);self._site_fields(v,s);self._gate_actor(v,s,now)
        need(v['retentionProofSha']==self.a['geometryRetentionSha'] and type(v['dayTime']) is int and 0<=v['dayTime']<24000 and (s['dayWindow']=='any' or s['dayWindow']=='night' and 13000<=v['dayTime']<23000 or s['dayWindow']=='dusk-night' and 12000<=v['dayTime']<23000),'wrong native retained geometry or day window')
        return v
    def prepare(self,raw,tag,now):
        with self.j.txn():
            self._gate(now);v=self._prepared(raw,tag,now);need(now-v['observed']<=40,'stale native prepared')
            existing=self.j.db.execute('SELECT prepared,prepared_mac FROM corrected_population_generation WHERE slot=? AND generation=?',(v['slot'],v['generation'])).fetchone()
            if existing is not None:
                need(existing==(raw,tag) and self._row(v['slot'],v['generation'])[3:5]==existing,'changed native prepared replay');return digest(raw)
            prev=self.j.db.execute('SELECT generation,state,ready_at FROM corrected_population_generation WHERE slot=? ORDER BY generation DESC LIMIT 1',(v['slot'],)).fetchone()
            if self.physical is None:need((prev is None and v['generation']==1) or (prev and prev[1]=='retired' and prev[2]<=now and v['generation']==prev[0]+1),'occupied or unready physical bed')
            elif prev is not None:need(prev[1]=='retired' and prev[2]<=now and v['generation']>prev[0],'previous ordinary generation unresolved') # shared fence independently requires exact cross-mode generation succession
            if prev is not None:
                r=self._row(v['slot'],prev[0]);need(r[0]=='retired' and self._absence(r[15],r[16],r,now,False)==r[17]==prev[2],'damaged prior verified absence/cooldown')
            ids=(v['entity'],v['pokemon']);refs=(v['actor'],v['session']);need(not any(self.j.db.execute('SELECT 1 FROM corrected_population_identity WHERE id=?',(x,)).fetchone() for x in (*ids,*refs)) and not any(self.j.db.execute('SELECT 1 FROM corrected_population_actor_ref WHERE id=?',(x,)).fetchone() for x in ids),'retired native identity or actor alias cannot be used')
            if self.physical is not None:self.physical.reference_locked(refs);self.physical.reserve_locked('ordinary-battle-v2',v['slot'],v['generation'],v['entity'],v['pokemon'],digest(raw),now)
            for x in refs:self.j.db.execute('INSERT OR IGNORE INTO corrected_population_actor_ref VALUES(?)',(x,))
            self.j.db.execute('INSERT INTO corrected_population_generation(slot,generation,state,entity,pokemon,prepared,prepared_mac) VALUES(?,?,\'prepared\',?,?,?,?)',(v['slot'],v['generation'],*ids,raw,tag))
            for x in ids:self.j.db.execute('INSERT INTO corrected_population_identity VALUES(?,?,?)',(x,v['slot'],v['generation']))
            return digest(raw)
    def start_insertion(self,slot,generation,prepared_sha,now):
        with self.j.txn():
            self._gate(now);need('survey' not in self.j.keys,'strict ordinary requires independently scheduled future insertion');r=self._row(slot,generation);v=self._prepared(r[3],r[4],now);need(r[0]=='prepared' and digest(r[3])==prepared_sha and now-v['observed']<=40,'one exact prepared insertion only')
            self.j.db.execute('UPDATE corrected_population_generation SET state=\'inserting\',insertion_tick=? WHERE slot=? AND generation=?',(now,slot,generation))
    def schedule_insertion(self,slot,generation,prepared_sha,now,due):
        with self.j.txn():
            self._gate(now);need(self.physical is not None and ticks(now)+2<=ticks(due)<=now+20,'future exact ordinary insertion schedule')
            r=self._row(slot,generation);v=self._prepared(r[3],r[4],now);need(digest(r[3])==prepared_sha and due<=v['observed']+40,'stale or changed native prepared insertion')
            if r[0]=='inserting':need(r[5]==due,'changed exact one-attempt native insertion');return due
            need(r[0]=='prepared','already attempted native insertion');self.j.db.execute("UPDATE corrected_population_generation SET state='inserting',insertion_tick=? WHERE slot=? AND generation=?",(due,slot,generation));return due
    def _generation(self,raw,tag,now):
        v=signed(raw,tag,self.keys['generation'],GEN)
        need(set(v)=={'scope','slot','generation','entity','pokemon','species','family','realm','level','region','witness','mode','observed','insertionProofSha','retentionProofSha'} and ticks(v['observed'])<=now,'exact native bound original')
        s=self._base(v);self._site_fields(v,s);need(hashid(v['insertionProofSha'])!=hashid(v['retentionProofSha']) and v['retentionProofSha']==self.a['geometryRetentionSha'],'exact insertion and retained geometry')
        return v
    def bound(self,raw,tag,now):
        with self.j.txn():
            self._gate(now);v=self._generation(raw,tag,now);r=self._row(v['slot'],v['generation']);p=self._prepared(r[3],r[4],now)
            if r[0] in ('bound','reserved','engaged','terminal','retired'):
                need(r[6:8]==(raw,tag),'changed native bound replay');return digest(raw)
            need(r[0]=='inserting' and all(v[k]==p[k] for k in ('scope','slot','generation','entity','pokemon','species','family','realm','level','region','witness','mode','retentionProofSha')) and r[5] is not None and r[5]<v['observed']<=r[5]+40 and now-v['observed']<=40,'native first entity tick after one insertion required')
            if self.physical is not None:self.physical.activate_locked('ordinary-battle-v2',v['slot'],v['generation'],v['entity'],v['pokemon'],digest(r[3]),digest(raw),now)
            self.j.db.execute('UPDATE corrected_population_generation SET state=\'bound\',bound=?,bound_mac=? WHERE slot=? AND generation=?',(raw,tag,v['slot'],v['generation']));return digest(raw)
    def _reservation(self,raw,tag,now):
        v=signed(raw,tag,self.keys['reservation'],RESERVE)
        need(set(v)=={'scope','slot','generation','entity','pokemon','actor','session','lead','observed','expires','generationSha','characterLevel','regionalMilestoneLevel','profileProofSha','authProofSha','regionalProofSha'} and ticks(v['observed'])<=now and v['observed']<ticks(v['expires'])<=v['observed']+80,'exact first stock challenge reservation')
        s=self._base(v);self._gate_actor(v,s,now);need(hexid(v['lead']) not in (v['actor'],v['session'],v['entity'],v['pokemon'],self.j.scope['deployment'],self.j.scope['world']),'corrected lead alias');return v
    def reserve(self,raw,tag,now):
        with self.j.txn():
            self._gate(now);v=self._reservation(raw,tag,now);r=self._row(v['slot'],v['generation']);g=self._generation(r[6],r[7],now)
            if r[0] in ('reserved','engaged','terminal','retired'):
                attempt=self.j.db.execute('SELECT raw,mac,release FROM corrected_population_attempt WHERE reservation=?',(digest(raw),)).fetchone();need(r[8:10]==(raw,tag) and attempt==(raw,tag,None),'changed reservation replay');return digest(raw)
            need(r[0]=='bound' and v['observed']<=now<v['expires'] and v['generationSha']==digest(r[6]) and all(v[k]==g[k] for k in ('scope','slot','generation','entity','pokemon')),'no exact available ordinary original')
            need(not self.j.db.execute("SELECT 1 FROM corrected_population_generation WHERE state IN ('reserved','engaged') AND (json_extract(reservation,'$[1].actor')=? OR json_extract(reservation,'$[1].session')=?)",(v['actor'],v['session'])).fetchone(),'actor already has ordinary reservation')
            refs=(v['actor'],v['session'],v['lead']);need(not any(self.j.db.execute('SELECT 1 FROM corrected_population_identity WHERE id=?',(x,)).fetchone() for x in refs),'ordinary actor/lead target alias')
            if self.physical is not None:self.physical.claim_seat_locked('ordinary-battle-v2',v['slot'],v['generation'],v['actor'],v['session'],v['lead'])
            for x in refs:self.j.db.execute('INSERT OR IGNORE INTO corrected_population_actor_ref VALUES(?)',(x,))
            d=digest(raw);self.j.db.execute('INSERT INTO corrected_population_attempt VALUES(?,?,?,?,?,NULL,NULL)',(d,v['slot'],v['generation'],raw,tag))
            self.j.db.execute('UPDATE corrected_population_generation SET state=\'reserved\',reservation=?,reservation_mac=? WHERE slot=? AND generation=?',(raw,tag,v['slot'],v['generation']));return d
    def release(self,raw,tag,now):
        # Expiry/rejection is never proof by itself; native signer must retain
        # exact living original, no native battle and original actor reservation.
        with self.j.txn():
            self._gate(now);v=signed(raw,tag,self.keys['reservation'],RELEASE);r=self._row(v['slot'],v['generation'])
            existing=self.j.db.execute('SELECT release,release_mac FROM corrected_population_attempt WHERE reservation=?',(v['reservationSha'],)).fetchone()
            if existing is not None and existing[0] is not None:need(existing==(raw,tag),'changed reservation release replay');return
            a=self._reservation(r[8],r[9],now)
            need(set(v)=={'scope','slot','generation','entity','pokemon','reservationSha','observed','reason','nativeIdleProofSha'} and all(v[k]==a[k] for k in ('scope','slot','generation','entity','pokemon')) and v['reservationSha']==digest(r[8]) and v['reason'] in ('EXPIRED_IDLE','ACTUAL_NATIVE_REJECTION_IDLE') and ticks(v['observed'])<=now and now-v['observed']<=40 and (v['reason']!='EXPIRED_IDLE' or v['observed']>=a['expires']) and r[0]=='reserved','uncertain reservation cannot release')
            if self.physical is not None:self.physical.release_seat_locked('ordinary-battle-v2',v['slot'],v['generation'],a['actor'],a['session'],a['lead'])
            hashid(v['nativeIdleProofSha']);self.j.db.execute('UPDATE corrected_population_attempt SET release=?,release_mac=? WHERE reservation=?',(raw,tag,v['reservationSha']))
            self.j.db.execute('UPDATE corrected_population_generation SET state=\'bound\',reservation=NULL,reservation_mac=NULL WHERE slot=? AND generation=?',(v['slot'],v['generation']))
    def engage(self,raw,tag,now):
        with self.j.txn():
            self._gate(now);v=signed(raw,tag,self.keys['engagement'],ENG);r=self._row(v['slot'],v['generation'])
            if r[0] in ('engaged','terminal','retired'):
                need(r[10:12]==(raw,tag),'changed native engagement replay');return digest(raw)
            a=self._reservation(r[8],r[9],now)
            need(set(v)=={'scope','slot','generation','entity','pokemon','actor','session','lead','battle','generationSha','observed','authProofSha','regionalProofSha','reservationProofSha'} and all(v[k]==a[k] for k in ('scope','slot','generation','entity','pokemon','actor','session','lead','generationSha','authProofSha')) and v['reservationProofSha']==digest(r[8]) and v['regionalProofSha']==a['regionalProofSha'] and a['observed']<ticks(v['observed'])<a['expires'] and now-v['observed']<=40 and v['observed']<=now and r[0]=='reserved','wrong exact repeated native challenge accepted')
            battle=hexid(v['battle']);need(battle not in (v['entity'],v['pokemon'],v['actor'],v['session'],v['lead'],self.j.scope['deployment'],self.j.scope['world']) and not self.j.db.execute('SELECT 1 FROM corrected_population_identity WHERE id=?',(battle,)).fetchone() and not self.j.db.execute('SELECT 1 FROM corrected_population_actor_ref WHERE id=?',(battle,)).fetchone(),'native battle identity alias')
            if self.physical is not None:self.physical.burn_locked('ordinary-battle-v2',v['slot'],v['generation'],battle,'battle')
            self.j.db.execute('INSERT INTO corrected_population_identity VALUES(?,?,?)',(battle,v['slot'],v['generation']))
            self.j.db.execute('UPDATE corrected_population_generation SET state=\'engaged\',engagement=?,engagement_mac=?,battle=? WHERE slot=? AND generation=?',(raw,tag,battle,v['slot'],v['generation']));return digest(raw)
    def exact_terminal_ingress(self,g,gt,e,et,t,tt,v,now):
        # Called inside selected XP transaction. Retained generation/engagement
        # raw must be byte-identical to actual same selected lifecycle.
        self._gate(now);r=self._row(v['slot'],v['generation'])
        need(r[0] in ('engaged','terminal','retired') and r[6:8]==(g,gt) and r[10:13]==(e,et,v['battle']) and self._generation(g,gt,now)['entity']==v['entity'],'no retained actual corrected ordinary generation and engagement')
        need(set(self.j.db.execute('SELECT id FROM corrected_population_identity WHERE slot=? AND generation=?',(v['slot'],v['generation'])))=={(v[k],) for k in ('entity','pokemon','battle')},'damaged corrected generation identities')
        if r[0]=='engaged':
            if self.physical is not None:self.physical.release_seat_locked('ordinary-battle-v2',v['slot'],v['generation'],v['actor'],v['session'],v['lead'])
            self.j.db.execute('UPDATE corrected_population_generation SET state=\'terminal\',terminal=?,terminal_mac=? WHERE slot=? AND generation=?',(t,tt,v['slot'],v['generation']))
        else:need(r[13:15]==(t,tt),'changed corrected terminal replay')
    def retained_terminal(self,g,gt,e,et,t,tt,v,now):
        self._gate(now);r=self._row(v['slot'],v['generation'])
        need(r[0] in ('terminal','retired') and r[13:15]==(t,tt),'missing committed corrected native terminal')
        self.exact_terminal_ingress(g,gt,e,et,t,tt,v,now)
    def _absence(self,raw,tag,r,now,fresh):
        v=signed(raw,tag,self.keys['absence'],ABSENCE);s=self._site(v['slot'])
        need(set(v)=={'scope','slot','generation','entity','pokemon','terminalSha','flushTick','observed','worldSnapshotSha','entityScanSha','nativeFlushSha'} and v['scope']==self.j.scope and r[0] in ('terminal','retired') and (v['entity'],v['pokemon'],v['terminalSha'])==(r[1],r[2],digest(r[13])) and (v['slot'],v['generation'])==(json.loads(r[13])[1]['slot'],json.loads(r[13])[1]['generation']) and json.loads(r[13])[1]['observed']<ticks(v['flushTick'])<=ticks(v['observed'])<=now and (not fresh or now-v['observed']<=1200) and len({hashid(v[k]) for k in ('worldSnapshotSha','entityScanSha','nativeFlushSha')})==3,'exact saved native absence required')
        span=s['cooldownMaxTicks']-s['cooldownMinTicks']+1;delay=s['cooldownMinTicks']+int(digest(canonical([v['scope'],v['slot'],v['generation'],v['terminalSha']])),16)%span
        return ticks(v['observed']+delay)
    def retire(self,raw,tag,now):
        with self.j.txn():
            self._gate(now);v=signed(raw,tag,self.keys['absence'],ABSENCE);r=self._row(v['slot'],v['generation']);ready=self._absence(raw,tag,r,now,r[0]!='retired')
            if r[0]=='retired':need(r[15:18]==(raw,tag,ready),'changed native retirement replay');return ready
            if self.physical is not None:self.physical.retire_locked('ordinary-battle-v2',v['slot'],v['generation'],v['entity'],v['pokemon'],digest(raw),ready,v['observed'])
            self.j.db.execute('UPDATE corrected_population_generation SET state=\'retired\',absence=?,absence_mac=?,ready_at=? WHERE slot=? AND generation=?',(raw,tag,ready,v['slot'],v['generation']));return ready
