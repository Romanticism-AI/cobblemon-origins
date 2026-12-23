"""OFF owner-bound field combat alternate of one exact original dry bed.

Shares signed generation/IDs/participant seat and transaction with ordinary battle,
capture and Guardian. No stock battle/capture proof or reward is created. A missing
one-shot ticket receipt quarantines the encounter until explicit saved absence.
"""
from pathlib import Path
import hmac,json,struct,math
from native_stage33_scheduler import canonical,digest,signed,need,hexid,hashid,ticks
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,ROW as PHYSICAL_ROW,IDENTITY,SEAT,CLASS_FIELD_V3_MODE as FIELD_MODE,CLASS_FIELD_V3_SITES,CLASS_FIELD_V3_INDEX,CLASS_FIELD_V3_REGISTRY as FIELD_REGISTRY,POLICY as OLD_POLICY
APPROVAL='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-ALTERNATE-APPROVAL-V3'
ROW='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-ROW-V3'
PREPARED='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-NATIVE-PREPARED-V3'
INSERT='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-INSERT-PERMIT-V3'
BOUND='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-NATIVE-BOUND-V3'
TICKET='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-ONE-ACTION-PERMIT-V3'
HIT='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-NATIVE-HIT-V3';EXPIRED='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-NATIVE-UNUSED-EXPIRED-V3'
FLUSH='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-NATIVE-FLUSH-V3';UNSTARTED_FLUSH='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-NATIVE-UNSTARTED-FLUSH-V3'
ABSENCE='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-NATIVE-SAVED-ABSENCE-V3';UNSTARTED_ABSENCE='ORIGINS-CORRECTED-CLASS-FIELD-COMBAT-NATIVE-UNSTARTED-SAVED-ABSENCE-V3'
MODE=FIELD_MODE
POLICY_ROOT=Path(__file__).with_name('class-field-v3')
KEY_DOMAIN="ORIGINS-CORRECTED-CLASS-FIELD-PER-SITE-KEY-V3"
PHASES=frozenset(('PREPARED','INSERTING','ACTIVE','ACTION_ISSUED','TERMINAL_PENDING','RETIRED'))
KEYS=('prepared','bound','ticket','hit','flush','absence')
REVIEW='explicit-class-field-combat-alternate-no-activation-or-reward'
# Separate class lane permits one exact original native strike and no AoE/reward.
ALLOWED_SKILLS=frozenset(('FRONT_GUARD','INCISION','AIM','BURST'))
# Independent minimum-level bound from exact native Stage33ClassTalentPlanner
# DIRECT_B nodes (strongest eligible only); native actual evidence still
# proves selected node facts and exact gear custody.
MIN_BONUS_LEVEL={
    'FRONT_GUARD':{0:1,10:6,16:9,18:10},
    'INCISION':{0:1,10:5,14:2,16:9,18:10},
    'AIM':{0:1,10:5,12:4,14:8,16:9,18:10},
    'BURST':{0:1,10:4,12:5,14:8,16:4,18:10},
}
BASE_CURVE='335597d75c02531130f2c3f94e0bef672f1b7fa9c1eca8a405c581a570ab58de'
def keyok(k):return type(k)is bytes and len(k)==32 and any(k)
def wire(domain,doc,key):
    raw=canonical([domain,doc]);return raw,hmac.digest(key,raw,'sha256').hex()
def fp(bits):
    need(type(bits)is int and 0<=bits<2**32,'exact native float bits required')
    value=struct.unpack('>f',bits.to_bytes(4,'big'))[0]
    need(math.isfinite(value) and value>=0 and value<=1000,'invalid native field HP/operand')
    return value
def bits(value):return int.from_bytes(struct.pack('>f',value),'big')
def ulp(value): # single precision tolerance for actual stock health arithmetic
    if value==0:return 2**-149
    return 2**max(-149,math.floor(math.log2(value))-23)
class Journal:
    def __init__(self,physical,slot,approval,mac,approval_key,extension_key,native_keys,now,*,explicit=False):
        need(explicit is True and type(physical)is CorrectedPhysicalModeFence and set(native_keys)==set(KEYS),'explicit separate field review required')
        need(slot in CLASS_FIELD_V3_SITES,'unknown independently reviewed class V3 site')
        self.slot,self.mode=slot,MODE;self.code,self.policySha=CLASS_FIELD_V3_SITES[slot]
        self.p=physical;self.j=physical.j;self.key=extension_key;self.keys=dict(native_keys);self.sitePins={k:digest(v) for k,v in dict(approval=approval_key,extension=extension_key,**native_keys).items()}
        independent=[approval_key,extension_key,*native_keys.values(),physical._key,self.j.deploy_key,*self.j.keys.values()]
        need(all(keyok(k) for k in independent) and len(set(independent))==len(independent) and all(digest(k)!=physical.approval[2] for k in independent),'independent field, physical and native keys')
        index=(POLICY_ROOT/'index.json').read_bytes();need(digest(index)==CLASS_FIELD_V3_INDEX,'wrong exact V3 site index');raw=(POLICY_ROOT/(self.code+'.json')).read_bytes();need(digest(raw)==self.policySha,'wrong exact field alternate policy')
        self.policy=json.loads(raw);site=self.policy['site'];q=self.j.scope
        need(self.policy['scope']==dict(geometry=q['archive'],stage=q['stage'],packset=q['packset']) and self.policy['basePolicySha']==OLD_POLICY and self.policy['mode']==self.mode and self.policy['siteCode']==self.code and site['slot']==self.slot and self.policy['nativeActivation'] is False and self.policy['rewardsApproved'] is False and self.policy['stockBattleModeAllowed'] is False and self.policy['captureModeAllowed'] is False,'foreign field geometry/mode')
        need(site=={k:physical.sites[self.slot][k] for k in site},'changed exact original dry bed evidence')
        a=signed(approval,mac,approval_key,APPROVAL)
        want=dict(scope=q,mode=self.mode,slot=self.slot,fieldPolicy=self.policySha,basePolicy=OLD_POLICY,baseApproval=physical.approvalPin,review=REVIEW,baseCurve=BASE_CURVE,extensionKey=digest(extension_key),nativeKeys={k:digest(v) for k,v in native_keys.items()},issued=a.get('issued'),expires=a.get('expires'))
        need(a==want and ticks(a['issued'])<=now<ticks(a['expires']),'inactive explicit field review')
        self.a=a;self.approval=(approval,mac,digest(approval_key))
        self._script("""CREATE TABLE IF NOT EXISTS corrected_class_field_v3_key_pin(pin TEXT PRIMARY KEY,slot TEXT NOT NULL,lane TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,UNIQUE(slot,lane));
CREATE TABLE IF NOT EXISTS corrected_class_field_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_class_field_generation(generation INTEGER PRIMARY KEY,phase TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_class_field_action(id TEXT PRIMARY KEY,generation INTEGER NOT NULL,ordinal INTEGER NOT NULL,status TEXT NOT NULL,ticket BLOB NOT NULL,ticketMac TEXT NOT NULL,hit BLOB,hitMac TEXT,UNIQUE(generation,ordinal));""")
        with self.j.txn():
            prior=physical._class_field_v3_registry_locked(self.slot)
            if prior is None:self.reserve_site_keys_locked(dict(approval=approval_key,extension=extension_key,**native_keys))
            else:self.verify_site_key_pins_locked(self.sitePins)
            self._execute('INSERT OR IGNORE INTO corrected_class_field_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
            r=physical._class_field_v3_registry_locked(self.slot)
            if r is None:
                physical._class_field_v3_head_locked(self.slot)
                need(not self._execute('SELECT 1 FROM corrected_class_field_generation').fetchone() and not self._execute('SELECT 1 FROM corrected_class_field_action').fetchone(),'lost independently signed field generation')
                self._registry(0)
            else:need(r['approvalSha']==digest(approval),'wrong previously reviewed field extension')
            self._latest()
    def _sql(self,sql):
        return sql.replace('corrected_class_field_policy','corrected_class_field_v3_'+self.code+'_policy').replace('corrected_class_field_generation','corrected_class_field_v3_'+self.code+'_generation').replace('corrected_class_field_action','corrected_class_field_v3_'+self.code+'_action')
    def _execute(self,sql,args=()):return self.j.db.execute(self._sql(sql),args)
    def _script(self,sql):return self.j.db.executescript(self._sql(sql))
    def historical_key_pins_locked(self):
        self.p._gate();out=set()
        for registry,table in ((self.p._field_registry_locked(),'corrected_field_policy'),(self.p._class_field_registry_locked(),'corrected_class_field_policy')):
            if registry is None:continue
            row=self.j.db.execute('SELECT raw,pin FROM '+table+' WHERE id=1').fetchone()
            need(row and digest(row[0])==registry['approvalSha'],'lost exact historical field approval')
            parsed=json.loads(row[0]);need(type(parsed)is list and len(parsed)==2 and canonical(parsed)==row[0] and type(parsed[1])is dict,'damaged historical field approval')
            a=parsed[1];need(type(a.get('nativeKeys'))is dict and hashid(a.get('extensionKey')) and hashid(row[1]),'damaged historical field key pins')
            out.update(hashid(x) for x in a['nativeKeys'].values());out.add(a['extensionKey']);out.add(row[1])
        if self.j.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",('corrected_support_field_key_pin',)).fetchone():
            for pin,slot,lane,raw,mac in self.j.db.execute('SELECT pin,slot,lane,raw,mac FROM corrected_support_field_key_pin'):
                need(signed(raw,mac,self.p._key,'ORIGINS-CORRECTED-SUPPORT-BOND-PER-SITE-KEY-V1')==dict(scope=self.j.scope,mode='support-bond-field-review-v1',slot=slot,lane=lane,pin=pin),'damaged other reviewed field key pin')
                out.add(hashid(pin))
        return out
    def reserve_site_keys_locked(self,keys):
        self.p._gate();need(type(keys)is dict and keys and len(set(keys.values()))==len(keys),'distinct V3 site key pins');prior=self.historical_key_pins_locked()
        for lane,key in keys.items():
            pin=digest(key);need(pin not in prior,'V3 key aliases independently signed historical field lane');want=dict(scope=self.j.scope,mode=self.mode,slot=self.slot,lane=lane,pin=pin)
            row=self.j.db.execute('SELECT slot,lane,raw,mac FROM corrected_class_field_v3_key_pin WHERE pin=?',(pin,)).fetchone()
            if row is None:
                raw,mac=self.p._sign(KEY_DOMAIN,want);self.j.db.execute('INSERT INTO corrected_class_field_v3_key_pin VALUES(?,?,?,?,?)',(pin,self.slot,lane,raw,mac))
            else:need(row[:2]==(self.slot,lane) and signed(row[2],row[3],self.p._key,KEY_DOMAIN)==want,'cross-site or damaged V3 signing key alias')
    def verify_site_key_pins_locked(self,pins):
        self.p._gate()
        for lane,pin in pins.items():
            row=self.j.db.execute('SELECT slot,lane,raw,mac FROM corrected_class_field_v3_key_pin WHERE pin=?',(pin,)).fetchone()
            need(row and row[:2]==(self.slot,lane) and signed(row[2],row[3],self.p._key,KEY_DOMAIN)==dict(scope=self.j.scope,mode=self.mode,slot=self.slot,lane=lane,pin=pin),'lost/changed independent V3 site key')
    def _gate(self,now=None):
        self.p._gate(now)
        self.verify_site_key_pins_locked(self.sitePins)
        need(self._execute('SELECT raw,mac,pin FROM corrected_class_field_policy WHERE id=1').fetchone()==self.approval,'exact field approval required in shared transaction')
        if now is not None:need(self.a['issued']<=ticks(now)<self.a['expires'],'expired field alternate review')
    def _registry(self,g):
        v=dict(scope=self.j.scope,mode=self.mode,slot=self.slot,policySha=self.policySha,approvalSha=digest(self.approval[0]),latestFieldGeneration=g)
        raw,mac=self.p._sign(FIELD_REGISTRY,v);self._execute('INSERT OR REPLACE INTO corrected_physical_class_field_v3_registry VALUES(?,?,?)',(self.slot,raw,mac))
        need(self.p._class_field_v3_registry_locked(self.slot)==v,'lost signed field registry')
    def _native(self,domain,raw,mac,k):return signed(raw,mac,self.keys[k],domain)
    def _write(self,v,new=False):
        raw,mac=wire(ROW,v,self.key)
        if new:self._execute('INSERT INTO corrected_class_field_generation VALUES(?,?,?,?)',(v['generation'],v['phase'],raw,mac))
        else:self._execute('UPDATE corrected_class_field_generation SET phase=?,raw=?,mac=? WHERE generation=?',(v['phase'],raw,mac,v['generation']))
        need(self._row(v['generation'])==v,'changed field generation write')
    def _doc(self,v):return dict(scope=self.j.scope,mode=self.mode,policy=self.policySha,slot=self.slot,generation=v['generation'],encounterBoot=v['encounterBoot'],actor=v['actor'],session=v['session'],lead=v['lead'],entity=v['entity'],pokemon=v['pokemon'])
    def _seat_doc(self,v):return dict(scope=self.j.scope,slot=self.slot,generation=v['generation'],mode=self.mode,actor=v['actor'],session=v['session'],lead=v['lead'])
    def _burn(self,g,ident,kind):
        need(kind in ('entity','pokemon','field-action') and hexid(ident) not in (self.j.scope['world'],self.j.scope['deployment']),'wrong field identity')
        p=self.p;need(p.identity_locked(ident) is None and not p._reference(ident) and not self._execute('SELECT 1 FROM selected_specimen WHERE id=?',(ident,)).fetchone() and not self._execute('SELECT 1 FROM selected_battle WHERE id=?',(ident,)).fetchone() and not self._execute('SELECT 1 FROM selected_run WHERE run=? OR nonce=?',(ident,ident)).fetchone(),'field global identity collision')
        v=dict(scope=self.j.scope,id=ident,slot=self.slot,generation=g,mode=self.mode,kind=kind);raw,mac=p._sign(IDENTITY,v)
        self._execute('INSERT INTO corrected_physical_identity VALUES(?,?,?,?,?,?,?)',(ident,self.slot,g,self.mode,kind,raw,mac))
    def _seat(self,v,claim=False,release=False):
        p=self.p;refs=(v['actor'],v['session'],v['lead']);doc=self._seat_doc(v);expected=p._seat(self.slot,v['generation'])
        if claim:
            p.reference_locked(refs)
            need(expected is None and set(refs).isdisjoint(p.active_refs_locked()) and all(set(refs).isdisjoint(row) for row in self._execute('SELECT actor,session,lead FROM selected_active_seat')),'another unresolved native participant seat')
            raw,mac=p._sign(SEAT,doc);self._execute('INSERT INTO corrected_physical_actor_seat VALUES(?,?,?,?,?,?,?,?)',(self.slot,v['generation'],self.mode,*refs,raw,mac))
            return
        if v['phase']=='RETIRED':need(expected is None,'retired field actor still held');return
        need(expected==doc and set(refs)<=p.active_refs_locked() and all(set(refs).isdisjoint(row) for row in self._execute('SELECT actor,session,lead FROM selected_active_seat')),'changed or competing field participant seat')
        if release:self._execute('DELETE FROM corrected_physical_actor_seat WHERE slot=? AND generation=?',(self.slot,v['generation']))
    def _physical(self,v,new=False,ready=None):
        state='held' if v['phase'] in ('PREPARED','INSERTING') else 'retired' if v['phase']=='RETIRED' else 'active'
        doc=dict(scope=self.j.scope,slot=self.slot,generation=v['generation'],mode=self.mode,state=state,entity=v['entity'],pokemon=v['pokemon'],preparedSha=v['preparedSha'],boundSha=v['boundSha'],retirementSha=v['absenceSha'],readyAt=ready if state=='retired' else None,observed=v['observed'])
        raw,mac=self.p._sign(PHYSICAL_ROW,doc)
        if new:self._execute('INSERT INTO corrected_physical_generation VALUES(?,?,?,?,?,?,?,?)',(self.slot,v['generation'],self.mode,state,v['entity'],v['pokemon'],raw,mac))
        else:self._execute('UPDATE corrected_physical_generation SET state=?,raw=?,mac=? WHERE slot=? AND generation=?',(state,raw,mac,self.slot,v['generation']))
        need(self.p.assert_locked(self.mode,self.slot,v['generation'],v['entity'],v['pokemon'])==doc,'lost exact shared field generation')
    def _row(self,g):
        row=self._execute('SELECT phase,raw,mac FROM corrected_class_field_generation WHERE generation=?',(g,)).fetchone()
        if row is None:return None
        v=signed(row[1],row[2],self.key,ROW)
        need(v['phase']==row[0] and v['phase'] in PHASES and v['generation']==g and v['scope']==self.j.scope and v['mode']==self.mode and v['slot']==self.slot and v['policy']==self.policySha and hexid(v['encounterBoot']) not in (self.j.scope['world'],self.j.scope['deployment'],v['actor'],v['session'],v['lead'],v['entity'],v['pokemon']),'damaged field row')
        p=self.p.assert_locked(self.mode,self.slot,g,v['entity'],v['pokemon'])
        state='held' if v['phase'] in ('PREPARED','INSERTING') else 'retired' if v['phase']=='RETIRED' else 'active'
        need(p['state']==state and p['preparedSha']==v['preparedSha'] and p['boundSha']==v['boundSha'] and p['retirementSha']==v['absenceSha'],'changed shared field row')
        self._seat(v);actions=list(self._execute('SELECT id,ordinal,status,ticket,ticketMac,hit,hitMac FROM corrected_class_field_action WHERE generation=? ORDER BY ordinal',(g,)))
        need(len(actions)==v['ticketCount']<=self.policy['maxActionTickets'],'lost field action history')
        for ordinal,a in enumerate(actions,1):
            doc=signed(a[3],a[4],self.keys['ticket'],TICKET);need(a[1]==ordinal and doc==dict(**self._doc(v),action=a[0],ordinal=ordinal,boundSha=v['boundSha'],issued=doc['issued'],expires=doc['expires']) and self.p.identity_locked(a[0])==dict(scope=self.j.scope,id=a[0],slot=self.slot,generation=g,mode=self.mode,kind='field-action'),'damaged action permit or global burn')
            if a[2]=='HIT':need(a[5] is not None and signed(a[5],a[6],self.keys['hit'],HIT)['action']==a[0],'damaged exact native hit receipt')
            elif a[2]=='EXPIRED_UNUSED':need(a[5] is not None and signed(a[5],a[6],self.keys['hit'],EXPIRED)['action']==a[0],'damaged native unused expiry')
            else:need(a[2] in ('ISSUED','UNCERTAIN_RETIRED') and a[5] is None and a[6] is None,'foreign field action state')
        if v['phase']=='ACTION_ISSUED':need(actions and actions[-1][0]==v['activeAction'] and actions[-1][2]=='ISSUED' and digest(actions[-1][3])==v['ticketSha'],'lost exact active ticket')
        else:need(v['activeAction'] is None and v['ticketSha'] is None and all(a[2]!='ISSUED' for a in actions),'orphan field action')
        return v
    def _latest(self):
        self.p._class_field_v3_head_locked(self.slot);r=self.p._class_field_v3_registry_locked(self.slot);need(r and r['approvalSha']==digest(self.approval[0]),'foreign field registry');g=r['latestFieldGeneration']
        rows=self._execute('SELECT generation,phase FROM corrected_class_field_generation ORDER BY generation').fetchall()
        if g==0:need(not rows,'orphan field history');return None
        need(rows and rows[-1][0]==g and all(x[1]=='RETIRED' for x in rows[:-1]),'damaged field generation ancestry');return self._row(g)
    def prepare(self,raw,mac,now):
        with self.j.txn():
            self._gate(now);last=self._latest();latest=self.p.latest_locked(self.slot);need(last is None or last['phase']=='RETIRED','field encounter unresolved')
            a=self._native(PREPARED,raw,mac,'prepared');g=a.get('generation');ids=tuple(a.get(k) for k in ('actor','session','lead','entity','pokemon'))
            want=dict(scope=self.j.scope,mode=self.mode,policy=self.policySha,slot=self.slot,generation=g,encounterBoot=a.get('encounterBoot'),**dict(zip(('actor','session','lead','entity','pokemon'),ids)),species=self.policy['site']['species'],family=self.policy['site']['family'],level=self.policy['site']['level'],geometryWitness=self.policy['site']['cellWitness'],characterLevel=a.get('characterLevel'),classRole=a.get('classRole'),regionalMilestoneLevel=a.get('regionalMilestoneLevel'),profileSha=a.get('profileSha'),authSha=a.get('authSha'),regionalSha=a.get('regionalSha'),observed=a.get('observed'),actualNativePrepared=True,inserted=False,uncatchable=True,stockBattleBlocked=True)
            need(a==want and hexid(a['encounterBoot']) not in (*ids,self.j.scope['world'],self.j.scope['deployment']) and all(hexid(x) for x in ids) and len(set(ids))==5 and set(ids).isdisjoint((self.j.scope['world'],self.j.scope['deployment'])) and type(g)is int and g>0 and type(a['characterLevel'])is int and self.policy['site']['level']<=a['characterLevel']<=10 and type(a['classRole']) is int and a['classRole'] in (1,2,3,4) and a['regionalMilestoneLevel'] in (0,3,6,10) and a['regionalMilestoneLevel']>=self.policy['site']['regionalMilestoneFloor'] and len({hashid(a[k]) for k in ('profileSha','authSha','regionalSha')})==3 and ticks(a['observed'])<=now<=a['observed']+40,'wrong exact native field prepared identity')
            need((latest is None and g==1) or latest and latest['state']=='retired' and latest['readyAt']<=now and g==latest['generation']+1,'physical original bed occupied/cooling or wrong global generation')
            v=dict(**{k:a[k] for k in ('scope','mode','policy','slot','generation','encounterBoot','actor','session','lead','entity','pokemon')},phase='PREPARED',preparedSha=digest(raw),boundSha=None,absenceSha=None,due=None,observed=now,preparedNativeTick=a['observed'],lastHitSha=None,characterLevel=a['characterLevel'],classRole=a['classRole'],profileSha=a['profileSha'],fieldBits=None,fieldMaxBits=None,absBits=None,pokemonHp=None,pokemonMax=None,ticketCount=0,activeAction=None,ticketSha=None,terminal=None)
            self._seat(v,claim=True);self._burn(g,v['entity'],'entity');self._burn(g,v['pokemon'],'pokemon');self._registry(g);self._physical(v,new=True);self._write(v,new=True);return v
    def schedule(self,g,now,due):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v and v['generation']==g and v['phase']=='PREPARED' and v['observed']<=now and now+2<=ticks(due)<=min(now+20,v['preparedNativeTick']+40),'exact future single native field insertion')
            v.update(phase='INSERTING',due=due,observed=now);self._physical(v);self._write(v)
            return wire(INSERT,dict(**self._doc(v),preparedSha=v['preparedSha'],due=due),self.key)
    def bound(self,raw,mac,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v and v['phase']=='INSERTING','no exact scheduled native field insertion')
            a=self._native(BOUND,raw,mac,'bound');b=a.get('fieldHpBits');maximum_field=a.get('fieldMaxHpBits');ab=a.get('absorptionBits');hp=a.get('pokemonHp');maximum=a.get('pokemonMax')
            want=dict(**self._doc(v),preparedSha=v['preparedSha'],inserted=v['due'],observed=a.get('observed'),fieldHpBits=b,fieldMaxHpBits=maximum_field,absorptionBits=ab,pokemonHp=hp,pokemonMax=maximum,actualNativeBound=True,actualEntityAssociation=True,uncatchable=True,stockBattleBlocked=True)
            need(a==want and v['due']<ticks(a['observed'])<=now<=v['due']+40 and fp(b)>0 and b==maximum_field and fp(ab)==0 and type(hp)is int and type(maximum)is int and 0<hp==maximum,'wrong actual native bound field specimen')
            v.update(phase='ACTIVE',boundSha=digest(raw),observed=now,fieldBits=b,fieldMaxBits=maximum_field,absBits=ab,pokemonHp=hp,pokemonMax=maximum);self._physical(v);self._write(v);return v
    def ticket(self,g,action,now,expires):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v and v['generation']==g and v['phase']=='ACTIVE' and v['observed']<=now<ticks(expires)<=now+self.policy['ticketLifetimeTicks'] and v['ticketCount']<self.policy['maxActionTickets'],'field one-write ticket unavailable')
            self._burn(g,hexid(action),'field-action');ordinal=v['ticketCount']+1;doc=dict(**self._doc(v),action=action,ordinal=ordinal,boundSha=v['boundSha'],issued=now,expires=expires)
            raw,mac=wire(TICKET,doc,self.keys['ticket']);self._execute('INSERT INTO corrected_class_field_action VALUES(?,?,?,?,?,?,NULL,NULL)',(action,g,ordinal,'ISSUED',raw,mac))
            v.update(phase='ACTION_ISSUED',ticketCount=ordinal,activeAction=action,ticketSha=digest(raw),observed=now);self._physical(v);self._write(v);return raw,mac
    def _operand(self,v,a):
        review=self.policy['classStrikes'][a['skill']]
        bonus=a['bonusPct'];gear=a['gearPowerBps'];base=a['baseMilliB']
        return v['classRole']==review['role'] and type(bonus)is int and bonus in review['bonuses'] and v['characterLevel']>=MIN_BONUS_LEVEL[a['skill']][bonus] and type(gear)is int and 0<=gear<=self.policy['gearPowerBpsMax'] and type(base)is int and type(a['nominalMilliDamage'])is int and a['nominalMilliDamage']==(base*(review['percent']+bonus)//100)*(10000+gear)//10000
    def hit(self,raw,mac,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v and v['phase']=='ACTION_ISSUED','no one-use active native field write')
            a=self._native(HIT,raw,mac,'hit');r=self._execute('SELECT ticket,ticketMac FROM corrected_class_field_action WHERE id=?',(v['activeAction'],)).fetchone();t=signed(r[0],r[1],self.keys['ticket'],TICKET)
            names=('fieldBeforeBits','fieldAfterBits','fieldMaxHpBits','absBeforeBits','absAfterBits','operandBits','pokemonBefore','pokemonAfter','pokemonMax','accepted','observed','skill','baseCurve','baseMilliB','nominalMilliDamage','bonusPct','gearPowerBps')
            evidence={k:a.get(k) for k in names}
            want=dict(**self._doc(v),action=v['activeAction'],ticketSha=v['ticketSha'],boundSha=v['boundSha'],**evidence,source='player_attack',actualNativeReadback=True,fieldOnly=True,battleHpProven=False,captureWeakeningProven=False,persistentPokemonHpProven=False)
            need(a==want and a['skill'] in ALLOWED_SKILLS and self._operand(v,a) and a['baseCurve']==BASE_CURVE and a['baseMilliB']==1000+125*(v['characterLevel']-1) and type(a['accepted'])is bool and t['issued']<=ticks(a['observed'])<=min(now,t['expires']) and a['fieldBeforeBits']==v['fieldBits'] and a['fieldMaxHpBits']==v['fieldMaxBits'] and a['absBeforeBits']==v['absBits'] and a['pokemonBefore']==v['pokemonHp'] and a['pokemonMax']==v['pokemonMax'],'wrong native field action/stock receipt scope')
            pre,post,abs_pre,abs_post,operand=map(fp,(a['fieldBeforeBits'],a['fieldAfterBits'],a['absBeforeBits'],a['absAfterBits'],a['operandBits']));p0,p1=a['pokemonBefore'],a['pokemonAfter']
            need(pre>0 and 0<=post<=pre and 0<=abs_post<=abs_pre and operand<=a['nominalMilliDamage']/1000 and a['nominalMilliDamage']/1000-operand<=ulp(operand) and operand>0 and type(p0)is type(p1)is int and 0<p0<=v['pokemonMax'] and 0<=p1<=p0,'invalid native field HP')
            total=pre-post+abs_pre-abs_post
            need((a['accepted'] and 0<total<=operand+ulp(pre)+ulp(abs_pre)) or (not a['accepted'] and total==0),'unconfirmed or excessive native field damage')
            need((post==0 and a['accepted'] and p1==0) or (post>0 and p1==p0),'field/Pokémon HP boundary mismatch')
            self._execute("UPDATE corrected_class_field_action SET status='HIT',hit=?,hitMac=? WHERE id=?",(raw,mac,v['activeAction']))
            v.update(phase='TERMINAL_PENDING' if post==0 else 'ACTIVE',lastHitSha=digest(raw),fieldBits=a['fieldAfterBits'],absBits=a['absAfterBits'],pokemonHp=p1,activeAction=None,ticketSha=None,terminal='FIELD_LETHAL_NO_REWARD' if post==0 else None,observed=now);self._physical(v);self._write(v);return v
    def expire_unused(self,raw,mac,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v and v['phase']=='ACTION_ISSUED','no actual pending native field ticket')
            a=self._native(EXPIRED,raw,mac,'hit');r=self._execute('SELECT ticket,ticketMac FROM corrected_class_field_action WHERE id=?',(v['activeAction'],)).fetchone();t=signed(r[0],r[1],self.keys['ticket'],TICKET)
            want=dict(**self._doc(v),action=v['activeAction'],ticketSha=v['ticketSha'],boundSha=v['boundSha'],observed=a.get('observed'),fieldHpBits=v['fieldBits'],fieldMaxHpBits=v['fieldMaxBits'],absorptionBits=v['absBits'],pokemonHp=v['pokemonHp'],pokemonMax=v['pokemonMax'],actualNativeReadback=True,noWriteFrame=True,noDamageEntered=True,fieldOnly=True)
            need(a==want and t['expires']<ticks(a['observed'])<=now<=a['observed']+40,'no exact unconsumed expired native field evidence')
            self._execute("UPDATE corrected_class_field_action SET status='EXPIRED_UNUSED',hit=?,hitMac=? WHERE id=?",(raw,mac,v['activeAction']))
            v.update(phase='ACTIVE',activeAction=None,ticketSha=None,observed=now);self._physical(v);self._write(v);return v
    def _verify_unstarted_locked(self,v,f,now):
        need(self.j.db.in_transaction and v and v['phase'] in ('PREPARED','INSERTING') and v['boundSha'] is None and v['lastHitSha'] is None and v['ticketCount']==0 and v['activeAction'] is None,'unstarted proof cannot retire an inserted/bound/action field generation')
        want=dict(**self._doc(v),preparedSha=v['preparedSha'],reason='UNSTARTED',observed=f.get('observed'),flushTick=f.get('flushTick'),boot=f.get('boot'),actualRemoval=False,nativeInsertionNeverAttempted=True,explicitFlush=True,loadedAbsence=True)
        need(f==want and f['boot']==v['encounterBoot'] and hexid(f['boot']) not in (self.j.scope['world'],self.j.scope['deployment'],v['entity'],v['pokemon'],v['actor'],v['session'],v['lead']) and v['observed']<=ticks(f['observed'])<=ticks(f['flushTick'])<=now,'wrong distinct native unstarted true-flush boundary')
    def retire_unstarted(self,flush_raw,flush_mac,raw,mac,now):
        with self.j.txn():
            self._gate(now);v=self._latest();f=self._native(UNSTARTED_FLUSH,flush_raw,flush_mac,'flush');self._verify_unstarted_locked(v,f,now)
            a=self._native(UNSTARTED_ABSENCE,raw,mac,'absence')
            want=dict(**self._doc(v),preparedSha=v['preparedSha'],reason='UNSTARTED',observed=f['observed'],flushTick=f['flushTick'],flushSha=digest(flush_raw),entityFileSha=a.get('entityFileSha'),actualRemoval=False,nativeInsertionNeverAttempted=True,explicitFlush=True,durableNativeAbsence=True,fieldOnly=True,rewardDelivered=False)
            need(a==want and hashid(a['entityFileSha']),'unproven distinct field native no-insertion saved absence')
            self._seat(v,release=True);v.update(phase='RETIRED',absenceSha=digest(raw),observed=now,terminal='FIELD_UNSTARTED_NO_REWARD');self._physical(v,ready=now+self.policy['site']['cooldownMinTicks']);self._write(v);return v
    def retire(self,flush_raw,flush_mac,raw,mac,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v and v['phase'] in ('INSERTING','ACTIVE','ACTION_ISSUED','TERMINAL_PENDING'),'no known native field attempt to retire')
            f=self._native(FLUSH,flush_raw,flush_mac,'flush');expected_flush=dict(**self._doc(v),boundSha=v['boundSha'],lastHitSha=v['lastHitSha'],reason=f.get('reason'),observed=f.get('observed'),flushTick=f.get('flushTick'),boot=f.get('boot'),actualRemoval=True,explicitFlush=True,loadedAbsence=True)
            need(f==expected_flush and f['boot']==v['encounterBoot'] and hexid(f['boot']) not in (self.j.scope['world'],self.j.scope['deployment'],v['entity'],v['pokemon'],v['actor'],v['session'],v['lead']) and v['observed']<=ticks(f['observed'])<=ticks(f['flushTick'])<=now,'wrong independent native true-flush boundary')
            a=self._native(ABSENCE,raw,mac,'absence');reason=a.get('reason')
            want=dict(**self._doc(v),boundSha=v['boundSha'],lastHitSha=v['lastHitSha'],reason=reason,observed=f['observed'],flushTick=f['flushTick'],flushSha=digest(flush_raw),entityFileSha=a.get('entityFileSha'),actualRemoval=True,explicitFlush=True,durableNativeAbsence=True,fieldOnly=True,rewardDelivered=False)
            need(a==want and reason==f['reason'] and reason in ('KILLED','DISCARDED') and (reason=='KILLED')==(v['phase']=='TERMINAL_PENDING') and v['observed']<=ticks(a['observed'])<=ticks(a['flushTick'])<=now and hashid(a['entityFileSha']),'unproven native field retirement')
            if v['phase']=='ACTION_ISSUED':self._execute("UPDATE corrected_class_field_action SET status='UNCERTAIN_RETIRED' WHERE id=?",(v['activeAction'],))
            self._seat(v,release=True);v.update(phase='RETIRED',absenceSha=digest(raw),observed=now,activeAction=None,ticketSha=None,terminal=v['terminal'] or 'FIELD_RETIRED_NO_REWARD');self._physical(v,ready=now+self.policy['site']['cooldownMinTicks']);self._write(v);return v
