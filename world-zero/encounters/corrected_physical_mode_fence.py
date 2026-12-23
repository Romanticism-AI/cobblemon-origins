"""Shared corrected physical slot/generation/UUID authority. OFF candidate."""
import hmac,json
from pathlib import Path
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from selected_guardian_journal import SelectedJournal
ORDINARY='ordinary-battle-v2'
CAPTURE='capture-only-v2'
MODES=frozenset((ORDINARY,CAPTURE))
# Independently reviewed alternate mode; never admitted by original reserve_locked.
FIELD_MODE='field-combat-review-v1'
FIELD_SLOT='frostpine-hollow/bed-01'
FIELD_POLICY='8f4afc50b32aa92a023cdea767f68288d2fd517941d2ccb58f1aeaf43dd6139e'
FIELD_REGISTRY='ORIGINS-CORRECTED-FIELD-ALTERNATE-SLOT-REGISTRY-V1'
CLASS_FIELD_MODE='class-field-combat-review-v2'
CLASS_FIELD_SLOT=FIELD_SLOT
CLASS_FIELD_POLICY='67beddcc1f30f66e7a87abbed3ed432d4dd8d0f709cdde503f4c1f43245c19de'
CLASS_FIELD_REGISTRY='ORIGINS-CORRECTED-CLASS-FIELD-ALTERNATE-SLOT-REGISTRY-V2'
CLASS_FIELD_V3_MODE='class-field-combat-review-v3'
CLASS_FIELD_V3_REGISTRY='ORIGINS-CORRECTED-CLASS-FIELD-PER-SITE-REGISTRY-V3'
CLASS_FIELD_V3_INDEX='87d78ac9d819b74379083c36d24c684063bacd7eef004fee2381f38438139d01'
CLASS_FIELD_V3_SITES={
    'cinderline-west-ash-fan-ekans/bed-01':('moltres_l3','269ede0d171c4638c284f014c3348aee4b5519d5e75dee03b6bb40b1f219e413'),
    'emberthorn-wash-igglybuff/bed-01':('moltres_l1','df0cc6facb7734f2b977e263d75421c507ee744936f8b45a3515469cb69434f9'),
    'frostpine-hollow/bed-01':('articuno_l3','234ce1bf0f31cf858422609ee90f9eede8d4c582bf30073d64ef37884e5491bc'),
    'frostwillow-run-igglybuff/bed-01':('articuno_l1','7ce8b32a0108e021aa194189eff28e825b0ee85ec46c3a178dd682d6b6683fcf'),
    'reedlock-fen-floodgate/bed-01':('zapdos_l3','4672648fce91b4532b96cb266c722e1c7d06a866a0624b765c650fa56e092a13'),
    'reedwind-meadows-igglybuff/bed-01':('zapdos_l1','f29c35667f0e83e0b69f0fe686fa567e65c2d97da20ffa864dcf8310beb7a7b8'),
}
SUPPORT_FIELD_MODE='support-bond-field-review-v1'
SUPPORT_FIELD_REGISTRY='ORIGINS-CORRECTED-SUPPORT-BOND-PER-SITE-REGISTRY-V1'
SUPPORT_FIELD_INDEX='e80c788e9e1b6bcc0aad96a700e47b684b37bbd836098720af29919481363647'
SUPPORT_FIELD_SITES={
    'cinderline-west-ash-fan-ekans/bed-01':('support_moltres_l3','b1627ba941cdbb066d97f91560209c30845c5b9e2decff8f8b4a3b8bff4a0fab'),
    'emberthorn-wash-igglybuff/bed-01':('support_moltres_l1','70d7644228ba434d9b4a30291d5026dbd2b47c196af9173bbe995833be9824cb'),
    'reedlock-fen-floodgate/bed-01':('support_zapdos_l3','37ada51af4714cfc65061d5c3364f877d23cc053b9d4288235cc73fde9172c92'),
    'reedwind-meadows-igglybuff/bed-01':('support_zapdos_l1','925aac49b698965028bcd7ec045e591c401cb277ebc548bb9494e7b608dd1255'),
}
POLICY='bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74'
APPROVAL='ORIGINS-STAGE33-CORRECTED-PHYSICAL-MODE-FENCE-POLICY-V1'
ROW='ORIGINS-STAGE33-CORRECTED-PHYSICAL-MODE-FENCE-ROW-V1'
IDENTITY='ORIGINS-STAGE33-CORRECTED-PHYSICAL-MODE-FENCE-IDENTITY-V1'
REFERENCE='ORIGINS-STAGE33-CORRECTED-PHYSICAL-MODE-FENCE-REFERENCE-V1'
SEAT='ORIGINS-STAGE33-CORRECTED-PHYSICAL-MODE-FENCE-ACTOR-SEAT-V1'
POLICY_PATH=Path(__file__).resolve().parents[1]/'qa/evidence/Dec22-Corrected-Woodland-Population-Relevel-V2-OFF.json'
class CorrectedPhysicalModeFence:
    def __init__(self,journal,approval,tag,approval_key,fence_key,now,*,explicit=False):
        need(explicit is True and type(journal) is SelectedJournal,'explicit corrected independent shared physical mode fence')
        independent=[approval_key,fence_key,journal.deploy_key,*journal.keys.values()]
        need(all(type(k) is bytes and len(k)==32 and any(k) for k in independent) and len(set(independent))==len(independent),'independent corrected shared physical fence keys')
        raw=POLICY_PATH.read_bytes();need(digest(raw)==POLICY,'wrong final corrected physical policy')
        p=json.loads(raw);need(p['geometry']==journal.scope['archive'] and p['stage']==journal.scope['stage'] and p['packset']==journal.scope['packset'] and p['nativeActivation'] is False and p['ratesApproved'] is False,'wrong exact corrected physical scope')
        self.j,self._key=journal,fence_key;self.sites={r['slot']:r for r in p['rows'] if r['disposition']=='STATIC_GROUND_NATIVE_ADMISSION_CANDIDATE'};need(len(self.sites)==40,'exact corrected forty static physical slots')
        a=signed(approval,tag,approval_key,APPROVAL)
        need(set(a)=={'scope','policySha','review','fenceKey','modes','issued','expires'} and a['scope']==journal.scope and a['policySha']==POLICY and a['review']=='explicit-corrected-physical-mode-fence-no-activation' and a['fenceKey']==digest(fence_key) and a['modes']==sorted(MODES) and ticks(a['issued'])<=now<ticks(a['expires']),'wrong exact shared corrected physical authority')
        self.a=a;self.approval=(approval,tag,digest(approval_key));self.approvalPin=digest(approval)
        self.j.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_physical_fence_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_physical_generation(slot TEXT NOT NULL,generation INTEGER NOT NULL,mode TEXT NOT NULL,state TEXT NOT NULL,entity TEXT UNIQUE NOT NULL,pokemon TEXT UNIQUE NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,PRIMARY KEY(slot,generation));
CREATE UNIQUE INDEX IF NOT EXISTS corrected_physical_exclusive_slot ON corrected_physical_generation(slot) WHERE state<>'retired';
CREATE TABLE IF NOT EXISTS corrected_physical_identity(id TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,mode TEXT NOT NULL,kind TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_physical_actor_ref(id TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_physical_field_registry(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_physical_class_field_registry(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_physical_class_field_v3_registry(slot TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_physical_support_field_registry(slot TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_physical_actor_seat(slot TEXT NOT NULL,generation INTEGER NOT NULL,mode TEXT NOT NULL,actor TEXT NOT NULL,session TEXT NOT NULL,lead TEXT,raw BLOB NOT NULL,mac TEXT NOT NULL,PRIMARY KEY(slot,generation));""")
        with self.j.txn():
            self.j.db.execute('INSERT OR IGNORE INTO corrected_physical_fence_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
    def _gate(self,now=None):
        need(self.j.db.in_transaction and self.j.db.execute('SELECT raw,mac,pin FROM corrected_physical_fence_policy WHERE id=1').fetchone()==self.approval,'corrected shared fence requires same locked transaction and exact approval')
        if now is not None:self.j._gate(now);need(self.a['issued']<=ticks(now)<self.a['expires'],'inactive corrected shared fence')
    def _sign(self,domain,v):
        raw=canonical([domain,v]);return raw,hmac.digest(self._key,raw,'sha256').hex()
    def _verify_identity(self,ident):
        row=self.j.db.execute('SELECT slot,generation,mode,kind,raw,mac FROM corrected_physical_identity WHERE id=?',(hexid(ident),)).fetchone()
        if row is None:return None
        v=signed(row[4],row[5],self._key,IDENTITY);need(v==dict(scope=self.j.scope,id=ident,slot=row[0],generation=row[1],mode=row[2],kind=row[3]),'damaged global corrected identity burn');return v
    def identity_locked(self,ident):self._gate();return self._verify_identity(ident)
    def _reference(self,ident):
        row=self.j.db.execute('SELECT raw,mac FROM corrected_physical_actor_ref WHERE id=?',(hexid(ident),)).fetchone()
        if row is None:return False
        need(signed(row[0],row[1],self._key,REFERENCE)==dict(scope=self.j.scope,id=ident),'damaged global participant reference')
        return True
    def reference_locked(self,ids):
        self._gate();need(type(ids) is tuple and 1<=len(ids)<=12 and len(set(ids))==len(ids),'exact distinct participant references')
        for ident in ids:
            need(hexid(ident) not in (self.j.scope['world'],self.j.scope['deployment']) and self._verify_identity(ident) is None and not self.j.db.execute('SELECT 1 FROM selected_specimen WHERE id=?',(ident,)).fetchone() and not self.j.db.execute('SELECT 1 FROM selected_battle WHERE id=?',(ident,)).fetchone() and not self.j.db.execute('SELECT 1 FROM selected_run WHERE run=? OR nonce=?',(ident,ident)).fetchone(),'participant alias with native identity or prior guardian operation')
            if not self._reference(ident):
                raw,mac=self._sign(REFERENCE,dict(scope=self.j.scope,id=ident));self.j.db.execute('INSERT INTO corrected_physical_actor_ref VALUES(?,?,?)',(ident,raw,mac))
    def _seat(self,slot,generation):
        row=self.j.db.execute('SELECT mode,actor,session,lead,raw,mac FROM corrected_physical_actor_seat WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        if row is None:return None
        v=signed(row[4],row[5],self._key,SEAT);need(v==dict(scope=self.j.scope,slot=slot,generation=generation,mode=row[0],actor=row[1],session=row[2],lead=row[3]),'damaged global physical seat')
        refs=(v['actor'],v['session'])+(() if v['lead'] is None else (v['lead'],))
        need(all(self._reference(x) and self._verify_identity(x) is None for x in refs),'damaged physical actor references');return v
    def active_refs_locked(self):
        self._gate();out=set()
        for slot,generation in self.j.db.execute('SELECT slot,generation FROM corrected_physical_actor_seat'):
            v=self._seat(slot,generation);refs={v['actor'],v['session']}|({v['lead']} if v['lead'] is not None else set());need(out.isdisjoint(refs),'damaged duplicate global participant seat');out.update(refs)
        return out
    def claim_seat_locked(self,mode,slot,generation,actor,session,lead=None):
        self._gate();v=self._row(slot,generation);need(v and v['state'] in ('held','active') and v['mode']==mode and ((mode==ORDINARY and lead is not None) or (mode==CAPTURE and lead is None)),'wrong physical participant mode')
        refs=(actor,session)+(() if lead is None else (lead,));self.reference_locked(refs)
        current=self._seat(slot,generation);want=dict(scope=self.j.scope,slot=slot,generation=generation,mode=mode,actor=actor,session=session,lead=lead)
        if current is not None:need(current==want,'changed exact global participant seat');self.assert_seat_locked(mode,slot,generation,actor,session,lead);return current
        need(set(refs).isdisjoint(self.active_refs_locked()) and all(set(refs).isdisjoint(row) for row in self.j.db.execute('SELECT actor,session,lead FROM selected_active_seat')),'another unresolved native participant seat')
        raw,mac=self._sign(SEAT,want);self.j.db.execute('INSERT INTO corrected_physical_actor_seat VALUES(?,?,?,?,?,?,?,?)',(slot,generation,mode,actor,session,lead,raw,mac));return want
    def assert_seat_locked(self,mode,slot,generation,actor,session,lead=None):
        self._gate();want=dict(scope=self.j.scope,slot=slot,generation=generation,mode=mode,actor=actor,session=session,lead=lead);refs={actor,session}|({lead} if lead is not None else set());need(self._seat(slot,generation)==want and refs<=self.active_refs_locked() and all(refs.isdisjoint(row) for row in self.j.db.execute('SELECT actor,session,lead FROM selected_active_seat')),'missing, changed or cross-mode global participant seat');return want
    def release_seat_locked(self,mode,slot,generation,actor,session,lead=None):
        self.assert_seat_locked(mode,slot,generation,actor,session,lead);self.j.db.execute('DELETE FROM corrected_physical_actor_seat WHERE slot=? AND generation=?',(slot,generation))
    def burn_locked(self,mode,slot,generation,ident,kind):
        self._gate();v=self._row(slot,generation);need(v and v['mode']==mode and v['state']=='active' and ((mode==ORDINARY and kind=='battle') or (mode==CAPTURE and kind=='ball')),'wrong active mode-specific identity burn')
        self._burn_locked(mode,slot,generation,ident,kind)
    def _burn_locked(self,mode,slot,generation,ident,kind):
        self._gate();need(mode in MODES and slot in self.sites and type(generation) is int and generation>0 and kind in ('entity','pokemon','battle','ball') and hexid(ident) not in (self.j.scope['world'],self.j.scope['deployment']),'wrong shared corrected identity')
        need(self._verify_identity(ident) is None and not self._reference(ident) and not self.j.db.execute('SELECT 1 FROM selected_specimen WHERE id=?',(ident,)).fetchone() and not self.j.db.execute('SELECT 1 FROM selected_battle WHERE id=?',(ident,)).fetchone() and not self.j.db.execute('SELECT 1 FROM selected_run WHERE run=? OR nonce=?',(ident,ident)).fetchone(),'global corrected identity already burned or participant alias')
        v=dict(scope=self.j.scope,id=ident,slot=slot,generation=generation,mode=mode,kind=kind);raw,mac=self._sign(IDENTITY,v)
        self.j.db.execute('INSERT INTO corrected_physical_identity VALUES(?,?,?,?,?,?,?)',(ident,slot,generation,mode,kind,raw,mac))
    def _field_registry_locked(self):
        self._gate();row=self.j.db.execute('SELECT raw,mac FROM corrected_physical_field_registry WHERE id=1').fetchone()
        if row is None:return None
        v=signed(row[0],row[1],self._key,FIELD_REGISTRY)
        need(set(v)=={'scope','mode','slot','policySha','approvalSha','latestFieldGeneration'} and v['scope']==self.j.scope and v['mode']==FIELD_MODE and v['slot']==FIELD_SLOT and v['policySha']==FIELD_POLICY and hashid(v['approvalSha']) and type(v['latestFieldGeneration']) is int and v['latestFieldGeneration']>=0,'damaged independently reviewed field alternate registry')
        return v
    def _class_field_v3_registry_locked(self,slot):
        self._gate();need(slot in CLASS_FIELD_V3_SITES,'unknown independent V3 class field bed')
        row=self.j.db.execute('SELECT raw,mac FROM corrected_physical_class_field_v3_registry WHERE slot=?',(slot,)).fetchone()
        if row is None:return None
        v=signed(row[0],row[1],self._key,CLASS_FIELD_V3_REGISTRY)
        need(set(v)=={'scope','mode','slot','policySha','approvalSha','latestFieldGeneration'} and v['scope']==self.j.scope and v['mode']==CLASS_FIELD_V3_MODE and v['slot']==slot and v['policySha']==CLASS_FIELD_V3_SITES[slot][1] and hashid(v['approvalSha']) and type(v['latestFieldGeneration']) is int and v['latestFieldGeneration']>=0,'damaged independently reviewed class V3 slot registry')
        return v
    def _class_field_v3_head_locked(self,slot):
        if slot not in CLASS_FIELD_V3_SITES:return
        r=self._class_field_v3_registry_locked(slot)
        rows=self.j.db.execute('SELECT generation FROM corrected_physical_generation WHERE slot=? AND mode=? ORDER BY generation',(slot,CLASS_FIELD_V3_MODE)).fetchall()
        burns=self.j.db.execute('SELECT count(*) FROM corrected_physical_identity WHERE slot=? AND mode=?',(slot,CLASS_FIELD_V3_MODE)).fetchone()[0]
        if r is None or r['latestFieldGeneration']==0:need(not rows and burns==0,'orphan V3 field global rows');return
        need(rows and rows[-1][0]==r['latestFieldGeneration'] and burns>=2*len(rows),'lost independent V3 field head')
        need(not self.j.db.execute('SELECT 1 FROM corrected_physical_identity i LEFT JOIN corrected_physical_generation g ON g.slot=i.slot AND g.generation=i.generation AND g.mode=i.mode WHERE i.slot=? AND i.mode=? AND g.generation IS NULL',(slot,CLASS_FIELD_V3_MODE)).fetchone(),'orphan V3 field identity')
    def _support_field_registry_locked(self,slot):
        self._gate();need(slot in SUPPORT_FIELD_SITES,'unknown independent support class field bed')
        row=self.j.db.execute('SELECT raw,mac FROM corrected_physical_support_field_registry WHERE slot=?',(slot,)).fetchone()
        if row is None:return None
        v=signed(row[0],row[1],self._key,SUPPORT_FIELD_REGISTRY)
        need(set(v)=={'scope','mode','slot','policySha','approvalSha','latestFieldGeneration'} and v['scope']==self.j.scope and v['mode']==SUPPORT_FIELD_MODE and v['slot']==slot and v['policySha']==SUPPORT_FIELD_SITES[slot][1] and hashid(v['approvalSha']) and type(v['latestFieldGeneration']) is int and v['latestFieldGeneration']>=0,'damaged independently reviewed support slot registry')
        return v
    def _support_field_head_locked(self,slot):
        if slot not in SUPPORT_FIELD_SITES:return
        r=self._support_field_registry_locked(slot)
        rows=self.j.db.execute('SELECT generation FROM corrected_physical_generation WHERE slot=? AND mode=? ORDER BY generation',(slot,SUPPORT_FIELD_MODE)).fetchall()
        burns=self.j.db.execute('SELECT count(*) FROM corrected_physical_identity WHERE slot=? AND mode=?',(slot,SUPPORT_FIELD_MODE)).fetchone()[0]
        if r is None or r['latestFieldGeneration']==0:need(not rows and burns==0,'orphan support field global rows');return
        need(rows and rows[-1][0]==r['latestFieldGeneration'] and burns>=2*len(rows),'lost independent support field head')
        need(not self.j.db.execute('SELECT 1 FROM corrected_physical_identity i LEFT JOIN corrected_physical_generation g ON g.slot=i.slot AND g.generation=i.generation AND g.mode=i.mode WHERE i.slot=? AND i.mode=? AND g.generation IS NULL',(slot,SUPPORT_FIELD_MODE)).fetchone(),'orphan support field identity')
    def _mode_row_locked(self,mode,slot,generation):
        if mode in MODES:return True
        if mode==SUPPORT_FIELD_MODE and slot in SUPPORT_FIELD_SITES:
            v=self._support_field_registry_locked(slot);return v is not None and 0<generation<=v['latestFieldGeneration']
        if mode==CLASS_FIELD_V3_MODE and slot in CLASS_FIELD_V3_SITES:
            v=self._class_field_v3_registry_locked(slot);return v is not None and 0<generation<=v['latestFieldGeneration']
        if mode==CLASS_FIELD_MODE and slot==CLASS_FIELD_SLOT:
            field=self._class_field_registry_locked();return field is not None and 0<generation<=field['latestFieldGeneration']
        if mode!=FIELD_MODE or slot!=FIELD_SLOT:return False
        field=self._field_registry_locked()
        return field is not None and 0<generation<=field['latestFieldGeneration']
    def _field_head_locked(self,slot):
        if slot!=FIELD_SLOT:return
        field=self._field_registry_locked()
        count=self.j.db.execute('SELECT count(*) FROM corrected_physical_generation WHERE slot=? AND mode=?',(slot,FIELD_MODE)).fetchone()[0]
        burns=self.j.db.execute('SELECT count(*) FROM corrected_physical_identity WHERE slot=? AND mode=?',(slot,FIELD_MODE)).fetchone()[0]
        if field is None:need(count==burns==0,'orphan native field mode rows');return
        last=field['latestFieldGeneration']
        if last==0:need(count==burns==0,'orphan unstarted field generation');return
        need(count>0 and burns>=2*count and self.j.db.execute('SELECT 1 FROM corrected_physical_generation WHERE slot=? AND mode=? AND generation=?',(slot,FIELD_MODE,last)).fetchone() and not self.j.db.execute('SELECT 1 FROM corrected_physical_generation WHERE slot=? AND mode=? AND generation>?',(slot,FIELD_MODE,last)).fetchone(),'lost or changed signed field generation head')
        need(not self.j.db.execute('SELECT 1 FROM corrected_physical_identity i LEFT JOIN corrected_physical_generation g ON g.slot=i.slot AND g.generation=i.generation AND g.mode=i.mode WHERE i.slot=? AND i.mode=? AND g.generation IS NULL',(slot,FIELD_MODE)).fetchone(),'orphan globally signed field identity')
    def _class_field_registry_locked(self):
        self._gate();row=self.j.db.execute('SELECT raw,mac FROM corrected_physical_class_field_registry WHERE id=1').fetchone()
        if row is None:return None
        v=signed(row[0],row[1],self._key,CLASS_FIELD_REGISTRY)
        need(set(v)=={'scope','mode','slot','policySha','approvalSha','latestFieldGeneration'} and v['scope']==self.j.scope and v['mode']==CLASS_FIELD_MODE and v['slot']==CLASS_FIELD_SLOT and v['policySha']==CLASS_FIELD_POLICY and hashid(v['approvalSha']) and type(v['latestFieldGeneration']) is int and v['latestFieldGeneration']>=0,'damaged independently reviewed field alternate registry')
        return v
    def _class_field_head_locked(self,slot):
        if slot!=CLASS_FIELD_SLOT:return
        field=self._class_field_registry_locked()
        count=self.j.db.execute('SELECT count(*) FROM corrected_physical_generation WHERE slot=? AND mode=?',(slot,CLASS_FIELD_MODE)).fetchone()[0]
        burns=self.j.db.execute('SELECT count(*) FROM corrected_physical_identity WHERE slot=? AND mode=?',(slot,CLASS_FIELD_MODE)).fetchone()[0]
        if field is None:need(count==burns==0,'orphan native field mode rows');return
        last=field['latestFieldGeneration']
        if last==0:need(count==burns==0,'orphan unstarted field generation');return
        need(count>0 and burns>=2*count and self.j.db.execute('SELECT 1 FROM corrected_physical_generation WHERE slot=? AND mode=? AND generation=?',(slot,CLASS_FIELD_MODE,last)).fetchone() and not self.j.db.execute('SELECT 1 FROM corrected_physical_generation WHERE slot=? AND mode=? AND generation>?',(slot,CLASS_FIELD_MODE,last)).fetchone(),'lost or changed signed field generation head')
        need(not self.j.db.execute('SELECT 1 FROM corrected_physical_identity i LEFT JOIN corrected_physical_generation g ON g.slot=i.slot AND g.generation=i.generation AND g.mode=i.mode WHERE i.slot=? AND i.mode=? AND g.generation IS NULL',(slot,CLASS_FIELD_MODE)).fetchone(),'orphan globally signed field identity')
    def _row(self,slot,generation):
        row=self.j.db.execute('SELECT mode,state,entity,pokemon,raw,mac FROM corrected_physical_generation WHERE slot=? AND generation=?',(slot,generation)).fetchone()
        if row is None:return None
        v=signed(row[4],row[5],self._key,ROW)
        need(set(v)=={'scope','slot','generation','mode','state','entity','pokemon','preparedSha','boundSha','retirementSha','readyAt','observed'} and v['scope']==self.j.scope and v['slot']==slot and v['generation']==generation and tuple(v[k] for k in ('mode','state','entity','pokemon'))==row[:4] and self._mode_row_locked(v['mode'],slot,generation) and v['state'] in ('held','active','retired') and slot in self.sites and hashid(v['preparedSha']) and ticks(v['observed'])>=0,'damaged shared corrected physical state')
        for field in ('entity','pokemon'):
            burn=self._verify_identity(v[field]);need(burn is not None and (burn['slot'],burn['generation'],burn['mode'],burn['kind'])==(slot,generation,v['mode'],field),'damaged shared corrected target burn')
        if v['state']=='held':need(v['boundSha'] is None and v['retirementSha'] is None and v['readyAt'] is None,'damaged held physical generation')
        elif v['state']=='active':need(hashid(v['boundSha']) and v['retirementSha'] is None and v['readyAt'] is None,'damaged bound physical generation')
        else:need(hashid(v['retirementSha']) and ticks(v['readyAt'])>=0 and (v['boundSha'] is None or hashid(v['boundSha'])),'damaged retired physical generation')
        return v
    def latest_locked(self,slot):
        self._gate();need(slot in self.sites,'held/unknown corrected physical slot');self._field_head_locked(slot);self._class_field_head_locked(slot);self._class_field_v3_head_locked(slot);self._support_field_head_locked(slot);row=self.j.db.execute('SELECT generation FROM corrected_physical_generation WHERE slot=? ORDER BY generation DESC LIMIT 1',(slot,)).fetchone()
        return None if row is None else self._row(slot,row[0])
    def assert_locked(self,mode,slot,generation,entity,pokemon):
        self._gate();v=self._row(slot,generation);need(v and (v['mode'],v['entity'],v['pokemon'])==(mode,entity,pokemon),'wrong exact corrected physical mode/generation');return v
    def reserve_locked(self,mode,slot,generation,entity,pokemon,prepared_sha,now):
        self._gate(now);need(mode in MODES and slot in self.sites and type(generation) is int and generation>0 and hexid(entity)!=hexid(pokemon),'wrong corrected physical mode reservation')
        latest=self.latest_locked(slot);need((latest is None and generation==1) or (latest and latest['state']=='retired' and latest['readyAt']<=now and generation==latest['generation']+1),'physical bed occupied or cooldown not elapsed')
        self._burn_locked(mode,slot,generation,entity,'entity');self._burn_locked(mode,slot,generation,pokemon,'pokemon')
        v=dict(scope=self.j.scope,slot=slot,generation=generation,mode=mode,state='held',entity=entity,pokemon=pokemon,preparedSha=hashid(prepared_sha),boundSha=None,retirementSha=None,readyAt=None,observed=now)
        raw,mac=self._sign(ROW,v);self.j.db.execute('INSERT INTO corrected_physical_generation VALUES(?,?,?,?,?,?,?,?)',(slot,generation,mode,'held',entity,pokemon,raw,mac));return v
    def activate_locked(self,mode,slot,generation,entity,pokemon,prepared_sha,bound_sha,now):
        self._gate(now);need(mode in MODES,'external field activation requires independent authority');v=self.assert_locked(mode,slot,generation,entity,pokemon)
        need(v['state']=='held' and v['preparedSha']==hashid(prepared_sha) and hashid(bound_sha)!=prepared_sha and now>=v['observed'],'wrong same exact prepared physical generation')
        v.update(state='active',boundSha=bound_sha,observed=now);raw,mac=self._sign(ROW,v);self.j.db.execute('UPDATE corrected_physical_generation SET state=?,raw=?,mac=? WHERE slot=? AND generation=?',('active',raw,mac,slot,generation));return v
    def retire_locked(self,mode,slot,generation,entity,pokemon,retirement_sha,ready_at,now,*,expected='active'):
        self._gate(now);need(mode in MODES,'external field retirement requires independent authority');v=self.assert_locked(mode,slot,generation,entity,pokemon)
        need(expected in ('held','active') and v['state']==expected and now>=v['observed'] and now+self.sites[slot]['cooldownMinTicks']<=ticks(ready_at)<=now+self.sites[slot]['cooldownMaxTicks'] and hashid(retirement_sha) not in (v['preparedSha'],v['boundSha']),'wrong verified physical mode retirement/cooldown')
        v.update(state='retired',retirementSha=retirement_sha,readyAt=ready_at,observed=now);raw,mac=self._sign(ROW,v);self.j.db.execute('UPDATE corrected_physical_generation SET state=?,raw=?,mac=? WHERE slot=? AND generation=?',('retired',raw,mac,slot,generation));return v
