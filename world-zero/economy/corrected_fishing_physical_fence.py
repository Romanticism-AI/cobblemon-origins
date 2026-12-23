"""Separate OFF lower-meltwater Fishing extension; no change to signed 40-slot policy.
Same SQLite transaction and signed global ID/actor-reference/seat namespace as
guardian, ordinary hunt and capture. Distinct explicit approval and native keys.
No implicit activation, capture conversion, absence inference or lease retry.
"""
from dataclasses import asdict
from uuid import UUID
import hmac,json
from corrected_owner_fence import Plan,canonical as common_canonical,need,uid
from corrected_fishing_paid import Journal as Paid,Ready,Spawn,EntitySave,Empty,Wire,READY,SPAWN,ENTITY,EMPTY,PHYSICAL,STAGE,GEOMETRY,PACKSET,SITE,ROOT,SPECIES,COOLDOWN,successful,known_empty,signed_fields,h
from native_stage33_scheduler import canonical,digest,signed,hexid,hashid,ticks
from corrected_physical_mode_fence import CorrectedPhysicalModeFence,IDENTITY,SEAT,POLICY
MODE='fishing-wild-review-v1'
APPROVAL='ORIGINS-CORRECTED-FISHING-PHYSICAL-EXTENSION-V1'
ROW='ORIGINS-CORRECTED-FISHING-PHYSICAL-ROW-V1'
HEAD='ORIGINS-CORRECTED-FISHING-PHYSICAL-HEAD-V1'
DISPATCH='ORIGINS-CORRECTED-FISHING-PHYSICAL-DISPATCH-V1'
ACTOR='origins/corrected-woodland-fishing-actor-site/1'
PREPARED='origins/corrected-woodland-fishing-prepared/1'
TERMINAL='origins/corrected-woodland-fishing-terminal-absence/1'
BANKS=((-1289,105,-441),(-1287,105,-440))
PHASES=frozenset(('RESERVED','PREPARED','SCHEDULED','SPAWNED','EMPTY','ACTIVE','RETIRED'))
MODES_ONLY='explicit-corrected-fishing-single-site-review-no-activation'
ROW_FIELDS=frozenset(('scope','site','mode','source','generation','phase','owner','session','nonce','bobber','planSha','orderSha','readySha','actorSha','readyTick','deadline','expires','preparedSha','entity','pokemon','due','spawnSha','entityProofSha','emptySha','terminalSha','commonReceipt','readyAt','observed','actorHeld'))
def tohex(v):
    need(uid(v),'exact native UUID string')
    return UUID(v).hex
def key_ok(k):return type(k)is bytes and len(k)==32 and any(k)
def sign_native(schema,v,k):
    raw=common_canonical(v);return Wire(raw,hmac.digest(k,(schema+'\0').encode()+raw,'sha256'))
def parse_native(schema,wire,key):
    need(type(wire)is Wire and type(wire.raw)is bytes and type(wire.tag)is bytes and 1<=len(wire.raw)<=8192 and len(wire.tag)==32,'exact native Fishing physical wire')
    v=json.loads(wire.raw);need(type(v)is dict and v.get('schema')==schema,'foreign native Fishing physical wire')
    signed_fields(schema,v,key,wire);return v

def native_identity(r):
    return dict(stage=STAGE,geometry=GEOMETRY,packset=PACKSET,source=PHYSICAL,site=SITE,root=ROOT,owner=r.owner,world=r.world,deployment=r.deployment,session=r.session,nonce=r.nonce,bobber=r.bobber)

def actor_fields(o,bank,ready_left):
    r=o.ready;need(type(bank)is tuple and bank in BANKS and type(ready_left)is int and 1<=ready_left<=40,'exact native bank and READY deadline')
    return dict(schema=ACTOR,**native_identity(r),ready_sha=o.ready_sha,rod_digest=r.rod_digest,selected=o.before.selected,bank=list(bank),observed=r.world_tick,callback_tick=r.callback_tick,ready_left=ready_left,deadline=r.world_tick+ready_left-1,authenticated=True,native_grounded=True,original_reel=True,old_writers_off=True)

def prepared_fields(o,p,actor_sha,entity,pokemon,observed,callback_tick):
    r=o.ready
    return dict(schema=PREPARED,**native_identity(r),ready_sha=o.ready_sha,actor_sha=actor_sha,plan_sha=h(common_canonical(p.body())),entity=entity,pokemon=pokemon,species=SPECIES,form='standard',level=3,mode='FISHING_WILD_REVIEW_NO_CAPTURE',observed=observed,callback_tick=callback_tick,native_uninserted=True,native_unowned=True,exact_footprint=True)

class CorrectedFishingPhysicalFence:
    def __init__(self,physical,paid,approval,tag,approval_key,extension_key,actor_key,prepared_key,terminal_key,now,*,explicit=False):
        need(explicit is True and type(physical)is CorrectedPhysicalModeFence and type(paid)is Paid,'explicit independent corrected Fishing physical lane')
        self.physical,self.paid,self.common,self.j=physical,paid,paid.shared,physical.j
        q=self.j.scope;f=self.common
        need((f.stage,f.geometry,f.packset)==(STAGE,GEOMETRY,PACKSET) and (q['stage'],q['archive'],q['packset'])==(STAGE,GEOMETRY,PACKSET) and (tohex(f.world),tohex(f.deployment))==(q['world'],q['deployment']) and paid.book.source==PHYSICAL,'exact same corrected Fishing/native shared scope')
        keys=(approval_key,extension_key,actor_key,prepared_key,terminal_key,*paid.keys,physical._key,self.j.deploy_key,*self.j.keys.values(),f._coordinator,*f.keys.values())
        need(all(key_ok(k) for k in keys) and len(set(keys))==len(keys) and all(physical.approval[2]!=digest(k) for k in keys),'independent Fishing approval, extension, source, common and global keys')
        a=signed(approval,tag,approval_key,APPROVAL)
        want=dict(scope=q,basePolicy=POLICY,baseApproval=physical.approvalPin,source=PHYSICAL,site=SITE,mode=MODE,root=ROOT,species=SPECIES,level=3,cooldown=COOLDOWN,review=MODES_ONLY,extensionKey=digest(extension_key),actorKey=digest(actor_key),preparedKey=digest(prepared_key),terminalKey=digest(terminal_key),nativeKeys=[digest(k) for k in paid.keys],issued=a.get('issued'),expires=a.get('expires'))
        need(a==want and ticks(a['issued'])<=now<ticks(a['expires']),'foreign or inactive exact Fishing extension approval')
        self.approval=(approval,tag,digest(approval_key));self.a=a;self.key=extension_key;self.actor_key=actor_key;self.prepared_key=prepared_key;self.terminal_key=terminal_key
        # Explicit separate tables. Never alter/repin the old 40-slot policy,
        # modes or generation roster. Global records retain base signatures.
        self.j.db.executescript("""CREATE TABLE IF NOT EXISTS corrected_fishing_physical_policy(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL,pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS corrected_fishing_generation(generation INTEGER PRIMARY KEY,phase TEXT NOT NULL,nonce TEXT UNIQUE NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS corrected_fishing_single_site ON corrected_fishing_generation((1)) WHERE phase<>'RETIRED';
CREATE TABLE IF NOT EXISTS corrected_fishing_head(id INTEGER PRIMARY KEY CHECK(id=1),raw BLOB NOT NULL,mac TEXT NOT NULL);""")
        with self.j.txn():
            self.j.db.execute('INSERT OR IGNORE INTO corrected_fishing_physical_policy VALUES(1,?,?,?)',self.approval);self._gate(now)
            if self.j.db.execute('SELECT 1 FROM corrected_fishing_head WHERE id=1').fetchone() is None:
                need(not self.j.db.execute('SELECT 1 FROM corrected_fishing_generation').fetchone() and not self.j.db.execute('SELECT 1 FROM corrected_physical_identity WHERE slot=? OR mode=?',(SITE,MODE)).fetchone() and not self.j.db.execute('SELECT 1 FROM corrected_physical_actor_seat WHERE slot=? OR mode=?',(SITE,MODE)).fetchone(),'missing prior signed Fishing head; no migration or site reset')
                raw,mac=self._sign(HEAD,dict(scope=self.j.scope,source=PHYSICAL,generation=0,rowSha=None));self.j.db.execute('INSERT INTO corrected_fishing_head VALUES(1,?,?)',(raw,mac))
            self._latest()
    def _gate(self,now=None):
        self.physical._gate(now)
        need(self.j.db.in_transaction and self.j.db.execute('SELECT raw,mac,pin FROM corrected_fishing_physical_policy WHERE id=1').fetchone()==self.approval,'Fishing extension exact same locked source and approval')
        if now is not None:need(self.a['issued']<=ticks(now)<self.a['expires'],'inactive independently reviewed Fishing extension')
    def _sign(self,domain,v):
        raw=canonical([domain,v]);return raw,hmac.digest(self.key,raw,'sha256').hex()
    def _global_burn(self,g,ident,kind):
        self._gate();need(kind in ('nonce','bobber','entity','pokemon') and hexid(ident) not in (self.j.scope['world'],self.j.scope['deployment']),'foreign Fishing physical global ID')
        p=self.physical
        need(p.identity_locked(ident) is None and not p._reference(ident) and not self.j.db.execute('SELECT 1 FROM selected_specimen WHERE id=?',(ident,)).fetchone() and not self.j.db.execute('SELECT 1 FROM selected_battle WHERE id=?',(ident,)).fetchone() and not self.j.db.execute('SELECT 1 FROM selected_run WHERE run=? OR nonce=?',(ident,ident)).fetchone(),'global Fishing native identity collision')
        v=dict(scope=self.j.scope,id=ident,slot=SITE,generation=g,mode=MODE,kind=kind);raw,mac=p._sign(IDENTITY,v)
        self.j.db.execute('INSERT INTO corrected_physical_identity VALUES(?,?,?,?,?,?,?)',(ident,SITE,g,MODE,kind,raw,mac))
    def _burn_check(self,g,ident,kind):
        need(self.physical.identity_locked(ident)==dict(scope=self.j.scope,id=ident,slot=SITE,generation=g,mode=MODE,kind=kind),'lost or changed globally signed Fishing ID')
    def _seat_doc(self,v):
        return dict(scope=self.j.scope,slot=SITE,generation=v['generation'],mode=MODE,actor=v['owner'],session=v['session'],lead=None)
    def _claim_seat(self,v):
        p=self.physical;refs=(v['owner'],v['session']);need(all(not self.j.db.execute('SELECT 1 FROM selected_run WHERE run=? OR nonce=?',(x,x)).fetchone() for x in refs),'Fishing actor aliases a guardian operation');p.reference_locked(refs)
        need(p._seat(SITE,v['generation']) is None and set(refs).isdisjoint(p.active_refs_locked()) and all(set(refs).isdisjoint(row) for row in self.j.db.execute('SELECT actor,session,lead FROM selected_active_seat')),'another unresolved guardian/ordinary/capture/Fishing seat')
        raw,mac=p._sign(SEAT,self._seat_doc(v));self.j.db.execute('INSERT INTO corrected_physical_actor_seat VALUES(?,?,?,?,?,?,?,?)',(SITE,v['generation'],MODE,*refs,None,raw,mac))
    def _assert_seat(self,v):
        p=self.physical;seat=p._seat(SITE,v['generation'])
        if v['actorHeld']:
            refs={v['owner'],v['session']};need(seat==self._seat_doc(v) and refs<=p.active_refs_locked() and all(refs.isdisjoint(row) for row in self.j.db.execute('SELECT actor,session,lead FROM selected_active_seat')),'changed or competing Fishing actor seat')
        else:need(seat is None,'retired Fishing actor still held')
    def _release_seat(self,v):
        self._assert_seat(v);need(v['actorHeld'] is True,'Fishing actor already released')
        self.j.db.execute('DELETE FROM corrected_physical_actor_seat WHERE slot=? AND generation=?',(SITE,v['generation']));v['actorHeld']=False
    def _row(self,g):
        self._gate();need(type(g)is int and g>0,'exact positive Fishing generation')
        row=self.j.db.execute('SELECT phase,nonce,raw,mac FROM corrected_fishing_generation WHERE generation=?',(g,)).fetchone()
        if row is None:return None
        v=signed(row[2],row[3],self.key,ROW);need(set(v)==ROW_FIELDS and v['scope']==self.j.scope and v['site']==SITE and v['mode']==MODE and v['source']==PHYSICAL and v['generation']==g and (v['phase'],v['nonce'])==row[:2] and v['phase'] in PHASES and type(v['actorHeld'])is bool,'damaged Fishing signed generation')
        need(all(hashid(v[k]) for k in ('planSha','orderSha','readySha','actorSha')) and ticks(v['readyTick'])<=ticks(v['deadline'])<=v['readyTick']+39 and v['readyTick']<=ticks(v['expires'])<=v['readyTick']+80 and ticks(v['observed'])>=v['readyTick'],'damaged exact Fishing clock/source')
        for k in ('owner','session','nonce','bobber'):hexid(v[k])
        need(len({v[k] for k in ('owner','session','nonce','bobber')})==4,'damaged Fishing original identity')
        self._burn_check(g,v['nonce'],'nonce');self._burn_check(g,v['bobber'],'bobber')
        if v['preparedSha'] is None:need(v['entity'] is None and v['pokemon'] is None and v['due'] is None and v['phase'] in ('RESERVED','RETIRED'),'damaged unprepared Fishing generation')
        else:
            hashid(v['preparedSha']);need(hexid(v['entity'])!=hexid(v['pokemon']),'damaged prepared Fishing specimen');self._burn_check(g,v['entity'],'entity');self._burn_check(g,v['pokemon'],'pokemon')
        if v['due'] is not None:need(v['readyTick']<=ticks(v['due'])<=min(v['deadline'],v['expires']) and v['preparedSha'] is not None,'damaged one-shot Fishing dispatch')
        if v['phase'] in ('SCHEDULED','SPAWNED','EMPTY','ACTIVE'):need(v['due'] is not None,'missing exact Fishing scheduled dispatch')
        if v['spawnSha'] is not None:need(hashid(v['spawnSha']) and hashid(v['entityProofSha']) and v['emptySha'] is None and v['phase'] in ('SPAWNED','ACTIVE','RETIRED'),'damaged saved Fishing spawn outcome')
        else:need(v['entityProofSha'] is None,'orphan Fishing entity save')
        if v['emptySha'] is not None:need(hashid(v['emptySha']) and v['spawnSha'] is None and v['phase'] in ('EMPTY','RETIRED'),'damaged known-empty Fishing outcome')
        if v['phase'] in ('SPAWNED','ACTIVE'):need(v['spawnSha'] is not None,'missing actual saved specimen')
        if v['phase']=='EMPTY':need(v['emptySha'] is not None,'missing actual known-empty')
        if v['phase']=='ACTIVE':need(hashid(v['commonReceipt']) and v['readyAt'] is None and v['terminalSha'] is None,'damaged paid occupied Fishing site')
        if v['phase']=='RETIRED':need(hashid(v['terminalSha']) and ticks(v['readyAt'])>=0,'damaged Fishing exact retirement')
        else:need(v['readyAt'] is None,'premature Fishing site release')
        need(v['actorHeld']==(v['phase'] not in ('ACTIVE','RETIRED')),'damaged Fishing actor phase')
        self._assert_seat(v);return v
    def _write(self,v,*,new=False):
        raw,mac=self._sign(ROW,v)
        if new:self.j.db.execute('INSERT INTO corrected_fishing_generation VALUES(?,?,?,?,?)',(v['generation'],v['phase'],v['nonce'],raw,mac))
        else:self.j.db.execute('UPDATE corrected_fishing_generation SET phase=?,raw=?,mac=? WHERE generation=?',(v['phase'],raw,mac,v['generation']))
        need(self._row(v['generation'])==v,'changed Fishing generation write')
        hr,hm=self._sign(HEAD,dict(scope=self.j.scope,source=PHYSICAL,generation=v['generation'],rowSha=digest(raw)));self.j.db.execute('UPDATE corrected_fishing_head SET raw=?,mac=? WHERE id=1',(hr,hm));need(self._latest()==v,'changed signed Fishing site head')
    def retained(self,g,p,now):
        with self.j.txn():
            self._gate(now);self._latest();v=self._row(g);need(v is not None,'unknown Fishing generation');self._plan(p,v);return v
    def _latest(self):
        head=self.j.db.execute('SELECT raw,mac FROM corrected_fishing_head WHERE id=1').fetchone()
        need(head is not None,'missing immutable signed Fishing head');v=signed(head[0],head[1],self.key,HEAD)
        need(set(v)=={'scope','source','generation','rowSha'} and v['scope']==self.j.scope and v['source']==PHYSICAL and type(v['generation'])is int and v['generation']>=0,'damaged immutable Fishing head')
        n=v['generation'];count,lo,hi=self.j.db.execute('SELECT count(*),min(generation),max(generation) FROM corrected_fishing_generation').fetchone()
        need(count==n and ((n==0 and lo is None and hi is None and v['rowSha'] is None) or (n>0 and lo==1 and hi==n and hashid(v['rowSha']))),'lost exact Fishing generation history')
        if n==0:
            need(not self.j.db.execute('SELECT 1 FROM corrected_physical_identity WHERE slot=? OR mode=?',(SITE,MODE)).fetchone() and not self.j.db.execute('SELECT 1 FROM corrected_physical_actor_seat WHERE slot=? OR mode=?',(SITE,MODE)).fetchone(),'orphan Fishing global ID or seat');return None
        row=self.j.db.execute('SELECT raw FROM corrected_fishing_generation WHERE generation=?',(n,)).fetchone();need(row is not None and digest(row[0])==v['rowSha'],'changed latest signed Fishing generation')
        need(not self.j.db.execute("SELECT 1 FROM corrected_fishing_generation WHERE generation<? AND phase<>'RETIRED'",(n,)).fetchone(),'multiple unresolved Fishing generations')
        current=self._row(n)
        total=self.j.db.execute('SELECT count(*) FROM corrected_physical_identity WHERE slot=? AND mode=?',(SITE,MODE)).fetchone()[0]
        prepared=self.j.db.execute("SELECT count(*) FROM corrected_fishing_generation WHERE json_extract(CAST(raw AS TEXT),'$[1].preparedSha') IS NOT NULL").fetchone()[0]
        need(total==2*n+2*prepared,'lost or orphan global Fishing identity burns')
        return current
    def _plan(self,p,v=None):
        need(type(p)is Plan and p.valid() and p.lane=='FISHING' and (p.world,p.deployment,p.stage,p.geometry,p.packset)==(self.common.world,self.common.deployment,STAGE,GEOMETRY,PACKSET),'foreign common Fishing plan')
        row,o,t=self.paid.row(p);ready=o.ready
        if v is not None:need((v['owner'],v['session'],v['nonce'],v['bobber'],v['planSha'],v['orderSha'],v['readySha'],v['readyTick'],v['expires'])==(tohex(ready.owner),tohex(ready.session),tohex(ready.nonce),tohex(ready.bobber),h(common_canonical(p.body())),h(common_canonical(asdict(o))),o.ready_sha,ready.world_tick,p.expires),'changed independently paid Fishing order')
        return row,o,t
    def reserve(self,p,actor_wire,now):
        with self.j.txn():
            self._gate(now);row,o,t=self._plan(p);r=o.ready;hold=self.common.outstanding(p.owner)
            need(row[0]=='PREPARED' and t is None and hold is not None and hold[:2]==(p,'reserved'),'exact common RESERVED Fishing before physical lease')
            a=parse_native(ACTOR,actor_wire,self.actor_key);bank=tuple(a.get('bank',()));expected=actor_fields(o,bank,a.get('ready_left'));need(a==expected and r.world_tick<=now<=min(a['deadline'],p.expires),'actual original authenticated native Fishing bank/selected rod/deadline')
            latest=self._latest()
            need(latest is None or latest['phase']=='RETIRED' and now>=latest['readyAt'],'lower-meltwater Fishing site occupied or cooling down')
            g=1 if latest is None else latest['generation']+1;need(g<2**63,'Fishing generation exhausted')
            v=dict(scope=self.j.scope,site=SITE,mode=MODE,source=PHYSICAL,generation=g,phase='RESERVED',owner=tohex(r.owner),session=tohex(r.session),nonce=tohex(r.nonce),bobber=tohex(r.bobber),planSha=h(common_canonical(p.body())),orderSha=h(common_canonical(asdict(o))),readySha=o.ready_sha,actorSha=h(actor_wire.raw),readyTick=r.world_tick,deadline=a['deadline'],expires=p.expires,preparedSha=None,entity=None,pokemon=None,due=None,spawnSha=None,entityProofSha=None,emptySha=None,terminalSha=None,commonReceipt=None,readyAt=None,observed=now,actorHeld=True)
            self._claim_seat(v);self._global_burn(g,v['nonce'],'nonce');self._global_burn(g,v['bobber'],'bobber');self._write(v,new=True);return v
    def prepared(self,g,p,wire,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v is not None and v['generation']==g and v['phase']=='RESERVED' and v['observed']<=now<=min(v['deadline'],v['expires']),'no current exact Fishing reserved opportunity')
            row,o,t=self._plan(p,v);r=o.ready;hold=self.common.outstanding(p.owner);need(row[0] in ('PREPARED','STARTED') and t is None and hold is not None and hold[0]==p and hold[1] in ('reserved','started'),'no actual reserved/started exact Fishing source')
            a=parse_native(PREPARED,wire,self.prepared_key);observed=a.get('observed');callback=a.get('callback_tick');entity=a.get('entity');pokemon=a.get('pokemon')
            need(type(observed)is int and r.world_tick<=observed<=now and type(callback)is int and observed-r.world_tick==callback-r.callback_tick and uid(entity) and uid(pokemon) and a==prepared_fields(o,p,v['actorSha'],entity,pokemon,observed,callback),'exact native uninserted prepared F005 proof')
            e,b=tohex(entity),tohex(pokemon);need(len({e,b,v['nonce'],v['bobber'],v['owner'],v['session']})==6,'prepared Fishing aliased native identity')
            self._global_burn(g,e,'entity');self._global_burn(g,b,'pokemon');v.update(phase='PREPARED',preparedSha=h(wire.raw),entity=e,pokemon=b,observed=now);self._write(v);return v
    def schedule(self,g,p,now,due):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v is not None and v['generation']==g and v['phase']=='PREPARED' and type(due)is int and v['observed']<=now and now+2<=due<=min(now+20,v['deadline'],v['expires']),'exact future single Fishing insertion schedule')
            row,o,t=self._plan(p,v);held=self.common.outstanding(p.owner);need(row[0]=='STARTED' and t is None and held is not None and held[:2]==(p,'started'),'exact independently STARTED paid Fishing')
            v.update(phase='SCHEDULED',due=due,observed=now);self._write(v)
            return self._sign(DISPATCH,dict(scope=self.j.scope,site=SITE,mode=MODE,source=PHYSICAL,generation=g,planSha=v['planSha'],readySha=v['readySha'],actorSha=v['actorSha'],preparedSha=v['preparedSha'],entity=v['entity'],pokemon=v['pokemon'],due=due))
    def spawned(self,g,p,spawn,spawn_wire,saved,entity_wire,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v is not None and v['generation']==g and v['phase']=='SCHEDULED' and v['observed']<=now,'no exact scheduled Fishing physical dispatch')
            row,o,t=self._plan(p,v);held=self.common.outstanding(p.owner)
            need(row[0]=='STARTED' and t is None and held is not None and held[0]==p and held[1] in ('started','quarantined'),'missing original common Fishing dispatch')
            outcome=successful(o,spawn,spawn_wire,saved,entity_wire,self.paid.keys[1],self.paid.keys[2]);need((tohex(spawn.entity),tohex(spawn.pokemon),spawn.world_tick)==(v['entity'],v['pokemon'],v['due']) and saved.flush_tick<=now,'wrong exact prepared native Fishing entity save')
            v.update(phase='SPAWNED',spawnSha=outcome.spawn_sha,entityProofSha=outcome.entity_proof_sha,observed=now);self._write(v);return v
    def known_empty(self,g,p,empty,wire,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v is not None and v['generation']==g and v['phase']=='SCHEDULED' and v['observed']<=now,'no scheduled exact Fishing physical dispatch')
            row,o,t=self._plan(p,v);held=self.common.outstanding(p.owner)
            need(row[0]=='STARTED' and t is None and held is not None and held[0]==p and held[1] in ('started','quarantined'),'missing original common Fishing attempt')
            out=known_empty(o,empty,wire,self.paid.keys[3]);need(empty.world_tick==v['due'] and empty.world_tick<=now,'known-empty terminal not exact scheduled native attempt')
            v.update(phase='EMPTY',emptySha=out.empty_sha,observed=now);self._write(v);return v
    def release_paid(self,g,p,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v is not None and v['generation']==g and v['phase'] in ('SPAWNED','EMPTY') and v['observed']<=now,'no verified actual native Fishing outcome to release')
            row,o,t=self._plan(p,v);value=self.paid.durable(p);permit=self.common.release_permit(p)
            need(row[0]=='COMMITTED' and permit is not None and permit.payload==common_canonical(dict(plan=p.body(),phase='SETTLED',tick=value.settled_tick,receipt=value.receipt)) and t is not None and (t.spawn_sha,t.entity_proof_sha,t.empty_sha)==(v['spawnSha'],v['entityProofSha'],v['emptySha']) and value.settled_tick<=now,'exact independently paid native Fishing outcome required')
            self._release_seat(v);v.update(commonReceipt=value.receipt,observed=now)
            if v['phase']=='EMPTY':v.update(phase='RETIRED',terminalSha=t.empty.terminal_sha,readyAt=value.settled_tick+COOLDOWN)
            else:v.update(phase='ACTIVE')
            self._write(v);return v
    def expire(self,g,p,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v is not None and v['generation']==g and v['phase'] in ('RESERVED','PREPARED') and now>v['expires'] and v['observed']<=now,'only unstarted expired Fishing physical lease')
            row,o,t=self._plan(p,v);permit=self.common.release_permit(p)
            need(row[0] in ('PREPARED','EXPIRED') and t is None and permit is not None and permit.payload==common_canonical(dict(plan=p.body(),phase='EXPIRED',tick=p.expires)),'exact independent common no-native-dispatch expiry')
            self._release_seat(v);v.update(phase='RETIRED',terminalSha=h(permit.payload),readyAt=now,observed=now);self._write(v);return v
    def terminal(self,g,p,wire,now):
        with self.j.txn():
            self._gate(now);v=self._latest();need(v is not None and v['generation']==g and v['phase']=='ACTIVE' and v['observed']<=now,'no exact paid occupied Fishing site to retire')
            row,o,t=self._plan(p,v);need(row[0]=='COMMITTED' and t.spawn is not None,'missing prior actual saved Fishing specimen')
            a=parse_native(TERMINAL,wire,self.terminal_key);observed=a.get('observed');flush=a.get('flush_tick');file=a.get('entity_file_sha');reason=a.get('removal_reason')
            want=dict(schema=TERMINAL,**native_identity(o.ready),generation=g,entity=t.spawn.entity,pokemon=t.spawn.pokemon,spawn_sha=v['spawnSha'],entity_proof_sha=v['entityProofSha'],observed=observed,flush_tick=flush,entity_file_sha=file,removal_reason=reason,actual_terminal=True,explicit_flush=True,durable_absence=True)
            need(type(observed)is int and v['observed']<=observed<=ticks(flush)<=now and flush<=2**63-601 and hashid(file) and reason in ('KILLED','DISCARDED') and a==want,'actual terminal and explicit durable native absence required')
            v.update(phase='RETIRED',terminalSha=h(wire.raw),readyAt=flush+COOLDOWN,observed=now);self._write(v);return v
