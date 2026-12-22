"""Explicit stage-33 non-fixture canonical scheduler ingress, no native host or signing keys.

Only independently signed deployment and native event envelopes can invoke the
existing durable canonical reducer. The normal Scheduler public fixture methods
remain unavailable, and this database cannot adopt a historical/fixture run.
"""
from contextlib import contextmanager
from hashlib import sha256,md5
import hmac,json,re,sqlite3,uuid,stat
from pathlib import Path
from scheduler import Scheduler,Participant,Proof,PHASES,SOURCES,milestone_links

STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
GEOMETRY='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
PACKSET='8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873'
WORLD='minecraft:overworld'
POLICY='1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296'
CATALOG='6b4f6395a400cf650397dd26dbed25a3bc9ea84b00364ddb4da9d8b54461cf34'
LINKED_ROOTS='16e482d7599d200d833eb8bb106f7c49d66bfffe6b1ac1546b30923b9f0ef91c'
DEPLOYMENT_DOMAIN='ORIGINS-STAGE33-NATIVE-SCHEDULER-DEPLOYMENT-V1'
EVENT_DOMAIN='ORIGINS-STAGE33-NATIVE-SCHEDULER-EVENT-V1'
MILESTONE_DOMAIN='ORIGINS-STAGE33-NATIVE-SCHEDULER-MILESTONE-V1'
from stage33_return_routes import ROUTES,CATALOG_SHA,GEOMETRY_PROOF_SHA,valid_marks
from stage33_egg_contacts import CONTACTS,CONTACTS_SHA,CONTACT_GEOMETRY_SHA
PURPOSE={'admit':'admission','prepare':'survey','test':'survey','combine':'survey','bind':'binding','guardian':'guardian','egg':'egg','return':'return','leave':'presence'}
FAMILY={'admission','survey','binding','guardian','egg','return','presence'}
REALMS={'articuno':'Articuno','zapdos':'Zapdos','moltres':'Moltres'}
SCHEMA="""
CREATE TABLE IF NOT EXISTS native33_scope(singleton INTEGER PRIMARY KEY CHECK(singleton=1),scope BLOB NOT NULL,approval BLOB NOT NULL,mac TEXT NOT NULL,key_pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native33_approvals(digest TEXT PRIMARY KEY,raw BLOB NOT NULL,mac TEXT NOT NULL,key_pin TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native33_runs(run TEXT PRIMARY KEY,admission_event TEXT NOT NULL UNIQUE,scope_digest TEXT NOT NULL,roster BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS native33_binding(run TEXT PRIMARY KEY,event TEXT NOT NULL UNIQUE,guardian_entity TEXT NOT NULL UNIQUE,guardian_pokemon TEXT NOT NULL UNIQUE,support_entity TEXT UNIQUE,support_pokemon TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS native33_specimen_burn(id TEXT PRIMARY KEY,run TEXT NOT NULL,kind TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native33_proof_burn(proof_sha TEXT PRIMARY KEY,event TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS native33_guardian_evidence(event TEXT PRIMARY KEY,run TEXT NOT NULL UNIQUE,raw BLOB NOT NULL,mac TEXT NOT NULL,digest TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native33_egg_evidence(event TEXT PRIMARY KEY,run TEXT NOT NULL UNIQUE,guardian_event TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,digest TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS native33_return_evidence(event TEXT PRIMARY KEY,run TEXT NOT NULL,actor TEXT NOT NULL,qualification TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,digest TEXT NOT NULL,UNIQUE(run,actor));
CREATE TABLE IF NOT EXISTS native33_events(event TEXT PRIMARY KEY,run TEXT NOT NULL,kind TEXT NOT NULL,proof_id TEXT UNIQUE,purpose TEXT NOT NULL,raw BLOB NOT NULL,mac TEXT NOT NULL,digest TEXT NOT NULL,result TEXT NOT NULL,approval_digest TEXT NOT NULL);
"""
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')
def digest(v):return sha256(v).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def hexid(v):
    need(isinstance(v,str) and re.fullmatch('[0-9a-f]{32}',v) is not None and int(v,16)>0,'canonical nonzero UUID hex required')
    return v
def native_id(v):return str(uuid.UUID(hex=hexid(v)))
def hashid(v):
    need(isinstance(v,str) and re.fullmatch('[0-9a-f]{64}',v) is not None,'canonical SHA256 required')
    return v
def ticks(v):
    need(type(v) is int and 0<=v<=2**63-1,'canonical saved time range required');return v
def signed(raw,mac,key,domain):
    need(isinstance(raw,bytes) and 0<len(raw)<=32768 and isinstance(key,bytes) and len(key)>=32 and isinstance(mac,str) and re.fullmatch('[0-9a-f]{64}',mac) is not None and hmac.compare_digest(hmac.digest(key,raw,'sha256').hex(),mac),'invalid independent authority signature')
    v=json.loads(raw)
    need(isinstance(v,list) and len(v)==2 and v[0]==domain and isinstance(v[1],dict) and canonical(v)==raw,'noncanonical signed envelope')
    return v[1]
def scope_checked(s):
    need(isinstance(s,dict) and set(s)=={'deployment','world','archive','policy','stage','packset'},'exact deployment namespace required')
    hexid(s['deployment']);hexid(s['world']);need(s['deployment']!=s['world'],'deployment/world alias')
    need(s['archive']==GEOMETRY and s['stage']==STAGE and s['packset']==PACKSET,'wrong Stage33 geometry/packset')
    need(s['policy']==POLICY,'wrong exact regional policy');return s
def linked_roots():
    raw=Path(__file__).with_name('stage33-linked-root-identity.json').read_bytes()
    need(digest(raw)==LINKED_ROOTS,'changed exact linked root identity source')
    doc=json.loads(raw);need(doc['approval'] is False and len(doc['rows'])==90,'wrong root review')
    return {r['root']:r for r in doc['rows']}
def profile(v):
    need(isinstance(v,dict) and set(v)=={'actor','session','realm','level','profileProofSha','lead','root','species','className'} and v['realm'] in REALMS and type(v['level']) is int and 1<=v['level']<=10,'exact native profile required')
    hexid(v['actor']);hexid(v['session']);hexid(v['lead']);hashid(v['profileProofSha'])
    need(len({v['actor'],v['session'],v['lead']})==3,'actor/session/lead alias')
    r=linked_roots().get(v['root']);need(r is not None and r['species']==v['species'] and r['className']==v['className'] and v['realm'] in r['realm'],'wrong independently signed linked root/realm/class')
    return v

class NativeStage33Scheduler(Scheduler):
    def __init__(self,path,catalog,approval,mac,deployment_key,independent_pin,event_keys,now,*,explicit=False):
        need(explicit is True,'explicit independent native ingress required')
        ticks(now);hashid(independent_pin)
        need(isinstance(deployment_key,bytes) and len(deployment_key)>=32 and digest(deployment_key)==independent_pin,'exact deployment key pin')
        a=signed(approval,mac,deployment_key,DEPLOYMENT_DOMAIN)
        need(set(a)=={'scope','keys','issued','expires','review','catalogSha','installationProofSha','nativeHostProofSha'} and a['review']=='explicit-native-stage33-canonical-scheduler-no-reward','exact explicit deployment approval required')
        s=scope_checked(a['scope']);need(a['catalogSha']==CATALOG==digest(canonical(catalog)),'exact canonical catalog mismatch')
        hashid(a['installationProofSha']);hashid(a['nativeHostProofSha']);need(a['installationProofSha']!=a['nativeHostProofSha'],'independent installed-world/native-host provenance required')
        need(ticks(a['issued'])<=now<ticks(a['expires']) and a['expires']-a['issued']<=1440000,'deployment expired or excessive')
        need(isinstance(event_keys,dict) and set(event_keys)==FAMILY and isinstance(a['keys'],dict) and set(a['keys'])==FAMILY,'exact disjoint native authority purposes')
        for k,v in event_keys.items():need(isinstance(v,bytes) and len(v)>=32 and digest(v)==hashid(a['keys'][k]),'wrong event key pin')
        need(len(set(a['keys'].values())|{independent_pin})==len(FAMILY)+1,'cross-purpose authority key alias')
        path=Path(path).absolute();previous=None
        need(path.parent==path.parent.resolve(strict=True) and stat.S_IMODE(path.parent.stat().st_mode)==0o700,'canonical private native database directory required')
        # Refuse any existing historical/fixture content before Scheduler can
        # initialize or migrate it. A separate path/metadata domain is mandatory.
        if path.exists():
            need(path.is_file() and path==path.resolve(strict=True),'canonical separate native database')
            db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
            try:
                tables={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if tables:
                    need({'native33_scope','native33_approvals','native33_events','native33_runs','native33_binding','native33_proof_burn','native33_specimen_burn'}<=tables,'refusing historical or fixture database')
                    row=db.execute('SELECT scope,approval,mac,key_pin FROM native33_scope WHERE singleton=1').fetchone()
                    need(row is not None and row[0]==canonical(s) and row[3]==independent_pin,'different native deployment scope')
                    if row[1:3]!=(approval,mac):
                        old=signed(row[1],row[2],deployment_key,DEPLOYMENT_DOMAIN)
                        need(old['scope']==s and old['keys']==a['keys'] and old['issued']<a['issued'] and old['expires']<a['expires'],'native deployment renewal must be same scope/keys and monotonic')
                        previous=row
            finally:db.close()
        self._inside_ingress=False
        self.scope=dict(s);self.approval=approval;self.approval_mac=mac;self.deployment_key=bytes(deployment_key);self.pin=independent_pin
        self.event_keys={k:bytes(v) for k,v in event_keys.items()};self.approved=a
        super().__init__(path,catalog,fixture=False)
        self.db.executescript(SCHEMA)
        with self.db:
            self._begin()
            current=(canonical(s),approval,mac,independent_pin)
            if previous is not None:
                need(self.db.execute('SELECT scope,approval,mac,key_pin FROM native33_scope WHERE singleton=1').fetchone()==previous,'native deployment changed during renewal')
                need(self.db.execute('SELECT raw,mac,key_pin FROM native33_approvals WHERE digest=?',(digest(previous[1]),)).fetchone()==previous[1:],'lost prior native deployment receipt')
                self.db.execute('UPDATE native33_scope SET approval=?,mac=? WHERE singleton=1',(approval,mac))
            else:self.db.execute('INSERT OR IGNORE INTO native33_scope VALUES(1,?,?,?,?)',current)
            self.db.execute('INSERT OR IGNORE INTO native33_approvals VALUES(?,?,?,?)',(digest(approval),approval,mac,independent_pin))
            need(self.db.execute('SELECT raw,mac,key_pin FROM native33_approvals WHERE digest=?',(digest(approval),)).fetchone()==current[1:],'native deployment receipt conflict')
            need(self.db.execute('SELECT scope,approval,mac,key_pin FROM native33_scope WHERE singleton=1').fetchone()==(canonical(s),approval,mac,independent_pin),'wrong native deployment database')
            need(not self.db.execute('SELECT 1 FROM runs r LEFT JOIN native33_runs n ON n.run=r.id WHERE n.run IS NULL LIMIT 1').fetchone(),'historical run refused')
    def _gate(self):
        if not self._inside_ingress:raise PermissionError('only verified native stage33 ingress may invoke canonical reducer')
    @contextmanager
    def _verified_transaction(self):
        need(not self._inside_ingress and not self.db.in_transaction,'exclusive native ingress transaction')
        with self.db:
            self._begin();self._inside_ingress=True
            try:yield
            finally:self._inside_ingress=False
    def _deployment(self,now):
        a=signed(self.approval,self.approval_mac,self.deployment_key,DEPLOYMENT_DOMAIN)
        return a==self.approved and a['issued']<=ticks(now)<a['expires'] and self.db.execute('SELECT scope,approval,mac,key_pin FROM native33_scope WHERE singleton=1').fetchone()==(canonical(self.scope),self.approval,self.approval_mac,self.pin) and self._approved_at(digest(self.approval),now)
    def _approved_at(self,approval_digest,t):
        try:
            r=self.db.execute('SELECT raw,mac,key_pin FROM native33_approvals WHERE digest=?',(approval_digest,)).fetchone()
            if not r or r[2]!=self.pin or digest(r[0])!=approval_digest:return False
            a=signed(r[0],r[1],self.deployment_key,DEPLOYMENT_DOMAIN)
            return a['scope']==self.scope and a['keys']==self.approved['keys'] and a['catalogSha']==CATALOG and a['review']=='explicit-native-stage33-canonical-scheduler-no-reward' and hashid(a['installationProofSha'])!=hashid(a['nativeHostProofSha']) and a['issued']<=t<a['expires']
        except (ValueError,KeyError,TypeError):return False
    def _parse(self,raw,mac,purpose,now,*,historical=False,approval_digest=None):
        need(purpose in FAMILY,'unknown native authority purpose')
        v=signed(raw,mac,self.event_keys[purpose],EVENT_DOMAIN)
        need(set(v)=={'scope','kind','run','event','actor','session','observed','payload','nativeProofSha'} and v['scope']==self.scope and PURPOSE.get(v['kind'])==purpose,'wrong signed native event scope')
        for k in ('run','event','actor','session'):hexid(v[k])
        need(len({v[k] for k in ('run','event','actor','session')})==4,'native authority identity alias')
        hashid(v['nativeProofSha']);t=ticks(v['observed'])
        need(t<=ticks(now)<self.approved['expires'],'future or expired native event')
        if historical:
            if approval_digest is not None:need(self._approved_at(approval_digest,t),'missing original deployment approval')
        else:need(self.approved['issued']<=t and now-t<=40,'late or stale new native event')
        need(isinstance(v['payload'],dict),'exact native event payload required')
        return v
    def _roster(self,run,now):
        row=self.db.execute('SELECT roster,scope_digest,admission_event FROM native33_runs WHERE run=?',(run,)).fetchone()
        if not row or row[1]!=digest(canonical(self.scope)):return None
        retained=self.db.execute("SELECT raw,mac,digest,approval_digest FROM native33_events WHERE event=? AND run=? AND kind='admit' AND purpose='admission'",(row[2],run)).fetchone()
        if retained is None or digest(retained[0])!=retained[2]:return None
        try:
            a=self._parse(retained[0],retained[1],'admission',now,historical=True,approval_digest=retained[3])
            v=json.loads(row[0])
            need(self.db.execute('SELECT event FROM native33_proof_burn WHERE proof_sha=?',(a['nativeProofSha'],)).fetchone()==(a['event'],),'missing original admission proof burn')
            return v if isinstance(v,list) and canonical(v)==row[0] and a['payload']['roster']==v and a['run']==run and a['event']==row[2] else None
        except (ValueError,KeyError,TypeError):return None
    def _participant(self,v,roster):
        p=next((p for p in roster if p['actor']==v['actor']),None)
        return p is not None and p['session']==v['session']
    def _bound_ids(self,payload,roster):
        keys=('guardianEntity','guardianPokemon','supportEntity','supportPokemon') if len(roster)==2 else ('guardianEntity','guardianPokemon')
        ids=tuple(native_id(payload[k]) for k in keys)
        need(len(set(ids))==len(ids),'aliased native guardian/support specimen')
        return ids if len(ids)==4 else (*ids,None,None)
    def _binding_matches(self,run,payload,roster,expected_event=None):
        ids=self._bound_ids(payload,roster)
        row=self.db.execute('SELECT event,guardian_entity,guardian_pokemon,support_entity,support_pokemon FROM native33_binding WHERE run=?',(run,)).fetchone()
        if not row or row[1:]!=ids or expected_event is not None and row[0]!=expected_event:return False
        return all(self.db.execute('SELECT run,kind FROM native33_specimen_burn WHERE id=?',(value,)).fetchone()==(run,kind)
                   for value,kind in zip(ids,('guardian-entity','guardian-pokemon','support-entity','support-pokemon')) if value is not None)
    def _proof_from_event(self,v,roster):
        kind=v['kind'];actor=native_id(v['actor']);run=v['run'];t=v['observed'];p=v['payload'];members=tuple(native_id(x['actor']) for x in roster)
        if kind in ('prepare','test','combine'):
            return Proof('native33:'+v['event'],run,actor,kind,SOURCES[PHASES.index(kind)],t)
        if kind=='guardian':
            return Proof('cobblemon:'+native_id(p['battle']),run,actor,'guardian','native-victory',t,native_id(p['guardianEntity']),members)
        if kind=='egg':return Proof('native33:'+v['event'],run,actor,'egg','server-ritual',t,participants=members)
        if kind=='return':return Proof('native33:'+v['event'],run,actor,'return','server-spatial',t)
        raise ValueError('not a reducer proof event')
    def _record_event(self,v,raw,mac,purpose,proof_id,result):
        self.db.execute('INSERT INTO native33_proof_burn VALUES(?,?)',(v['nativeProofSha'],v['event']))
        self.db.execute('INSERT INTO native33_events VALUES(?,?,?,?,?,?,?,?,?,?)',(v['event'],v['run'],v['kind'],proof_id,purpose,raw,mac,digest(raw),result,digest(self.approval)))
    def _guardian_evidence(self,v,raw,mac,now):
        from stage33_guardian_evidence import verify_guardian_raw
        return verify_guardian_raw(self,v,now,raw,mac)
    def _retained_guardian(self,v,now):
        row=self.db.execute('SELECT run,raw,mac,digest FROM native33_guardian_evidence WHERE event=?',(v['event'],)).fetchone()
        need(row is not None and row==self._guardian_evidence(v,row[1],row[2],now),'missing or changed durable native guardian terminal evidence')
        return row
    def _egg_evidence(self,v,raw,mac,now):
        need(isinstance(raw,bytes) and 1<=len(raw)<=4096 and isinstance(mac,str) and re.fullmatch('[a-f0-9]{64}',mac) is not None and
             hmac.compare_digest(hmac.digest(self.event_keys['egg'],raw,'sha256').hex(),mac),'missing exact native egg raw signature')
        doc=json.loads(raw)
        need(isinstance(doc,list) and len(doc)==12 and canonical(doc)==raw and digest(raw)==v['nativeProofSha'],'changed native egg proof')
        domain,scope,run,site,contact_catalog,geometry,permit,guardian_event,guardian_tick,wire,contacts,continuous=doc
        need(domain=='ORIGINS-STAGE33-NATIVE-EGG-CONTACTS-V1' and scope==v['scope']==self.scope and run==v['run'] and site in CONTACTS and
             contact_catalog==CONTACTS_SHA and geometry==CONTACT_GEOMETRY_SHA and hashid(permit)!='0'*64 and
             len({contact_catalog,geometry,permit,v['nativeProofSha'],scope['archive'],scope['stage'],scope['policy'],scope['packset']})==8,'wrong exact native egg contact provenance')
        hexid(guardian_event);ticks(guardian_tick)
        roster=self._roster(run,now)
        need(roster is not None and len(roster)==2 and wire==[[x['actor'],x['session'],x['lead']] for x in roster] and
             v['actor']==roster[0]['actor'] and v['session']==roster[0]['session'] and v['payload']=={'participants':[x['actor'] for x in roster]},'wrong exact original egg pair')
        need(guardian_event not in {scope['deployment'],scope['world'],run,v['event'],*[x for row in wire for x in row]},'aliased original guardian event')
        expected=uuid.UUID(bytes=md5(('ORIGINS-STAGE33-NATIVE-EGG-V1\n'+run+'\n'+guardian_event).encode('ascii'),usedforsecurity=False).digest(),version=3).hex
        need(expected==v['event'] and self.db.execute('SELECT dungeon FROM runs WHERE id=?',(run,)).fetchone()==(site,),'wrong original capstone contact event')
        target,_,pads=CONTACTS[site];need(isinstance(contacts,list) and len(contacts)==2,'two original exact contacts required')
        for c,w,pad in zip(contacts,wire,pads,strict=True):
            need(isinstance(c,list) and len(c)==7 and c[:3]==w and type(c[3]) is int and guardian_tick<=c[3]<=v['observed'] and
                 c[4]==list(pad) and c[5]==list(target) and c[6] in ('UP','DOWN','NORTH','SOUTH','WEST','EAST'),'wrong original native contact')
        marks=[c[3] for c in contacts];need(max(marks)==v['observed'] and v['observed']-guardian_tick<1200 and
             max(marks)-min(marks)<=100 and type(continuous) is int and continuous==max(marks)-min(marks)+1,'wrong simultaneous native contact window')
        rows=self.db.execute("SELECT event,proof_id,purpose,raw,mac,digest,approval_digest FROM native33_events WHERE run=? AND kind='guardian'",(run,)).fetchall()
        need(len(rows)==1 and rows[0][0]==guardian_event and rows[0][2]=='guardian' and digest(rows[0][3])==rows[0][5],'missing exact retained guardian terminal')
        ge,gpid,gpurpose,graw,gmac,_,gapproval=rows[0]
        g=self._parse(graw,gmac,gpurpose,now,historical=True,approval_digest=gapproval)
        need(g['event']==ge and g['run']==run and g['kind']=='guardian' and g['observed']==guardian_tick and
             g['payload']['participants']==[x['actor'] for x in roster] and g['payload']['leads']==[x['lead'] for x in roster] and self._binding_matches(run,g['payload'],roster) and
             self.db.execute('SELECT event FROM native33_proof_burn WHERE proof_sha=?',(g['nativeProofSha'],)).fetchone()==(ge,),'wrong exact native guardian qualification')
        self._retained_guardian(g,now)
        proof=self._proof_from_event(g,roster)
        need(gpid==proof.event_id and self.db.execute('SELECT run,digest FROM proofs WHERE id=?',(gpid,)).fetchone()==(run,digest(repr(proof).encode())),'missing canonical guardian reducer proof')
        return run,guardian_event,raw,mac,digest(raw)
    def _retained_egg(self,v,now):
        row=self.db.execute('SELECT run,guardian_event,raw,mac,digest FROM native33_egg_evidence WHERE event=?',(v['event'],)).fetchone()
        need(row is not None and row==self._egg_evidence(v,row[2],row[3],now),'missing or changed durable native egg contact evidence')
        return row
    def _return_evidence(self,vpacket,raw,mac,now):
        """Independently signed native path evidence; called inside the
        same scheduler transaction as return application or retained readback."""
        event=vpacket['event']
        need(isinstance(raw,bytes) and 1<=len(raw)<=4096 and isinstance(mac,str) and re.fullmatch('[a-f0-9]{64}',mac) is not None and
             hmac.compare_digest(hmac.digest(self.event_keys['return'],raw,'sha256').hex(),mac),'missing exact native return raw signature')
        v=json.loads(raw)
        need(isinstance(v,list) and len(v)==15 and canonical(v)==raw and digest(raw)==vpacket['nativeProofSha'],'changed native return proof')
        domain,scope,run,site,catalog,geometry,permit,kind,qualification,qualified,roster_wire,role,marks,samples,trace=v
        need(domain=='ORIGINS-STAGE33-NATIVE-RETURN-EVIDENCE-V1' and scope==vpacket['scope']==self.scope and run==vpacket['run'] and site in ROUTES and
             catalog==CATALOG_SHA and geometry==GEOMETRY_PROOF_SHA and kind==ROUTES[site][0] and all(isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None and x!='0'*64 for x in (geometry,permit,trace)) and
             len({catalog,geometry,permit,trace,vpacket['nativeProofSha'],scope['archive'],scope['stage'],scope['policy'],scope['packset']})==9,'wrong return route or independent provenance')
        hexid(qualification)
        need(qualification not in (scope['deployment'],scope['world'],run,event),'aliased terminal event')
        roster=self._roster(run,now)
        need(roster is not None and len(roster) in (1,2) and (kind!='egg' or len(roster)==2) and
             roster_wire==[[p['actor'],p['session'],p['lead']] for p in roster] and type(role) is int and 1<=role<=len(roster),'wrong original return roster')
        actor,session,_=roster_wire[role-1]
        need((actor,session)==(vpacket['actor'],vpacket['session']) and vpacket['payload']=={'participant':actor} and
             qualification not in {x for seat in roster_wire for x in seat},'return actor/session mismatch')
        expected=uuid.UUID(bytes=md5(('ORIGINS-STAGE33-NATIVE-RETURN-V1\n'+run+'\n'+actor+'\n'+session+'\n'+qualification).encode('ascii'),usedforsecurity=False).digest(),version=3).hex
        need(expected==event and valid_marks(site,marks,qualified,vpacket['observed']) and type(samples) is int and samples==marks[-1]-marks[0]+1,
             'missing exact ordered, continuous native checkpoints')
        need(self.db.execute('SELECT dungeon FROM runs WHERE id=?',(run,)).fetchone()==(site,),'wrong original native dungeon')
        rows=self.db.execute('SELECT event,proof_id,purpose,raw,mac,digest,approval_digest FROM native33_events WHERE run=? AND kind=?',(run,kind)).fetchall()
        need(len(rows)==1 and rows[0][0]==qualification and rows[0][2]==kind,'missing independent terminal qualification')
        q,proof_id,purpose,data,signature,digest_saved,approval=rows[0]
        need(digest(data)==digest_saved,'changed retained terminal evidence')
        terminal=self._parse(data,signature,purpose,now,historical=True,approval_digest=approval)
        need(terminal['run']==run and terminal['event']==q and terminal['kind']==kind and terminal['observed']==qualified and
             terminal['payload']['participants']==[p['actor'] for p in roster] and self._participant(terminal,roster) and
             self.db.execute('SELECT event FROM native33_proof_burn WHERE proof_sha=?',(terminal['nativeProofSha'],)).fetchone()==(q,),'wrong original retained terminal proof')
        proof=self._proof_from_event(terminal,roster)
        need(proof_id==proof.event_id and self.db.execute('SELECT run,digest FROM proofs WHERE id=?',(proof_id,)).fetchone()==(run,digest(repr(proof).encode())),'missing canonical terminal reducer proof')
        if kind=='guardian':
            need(self._binding_matches(run,terminal['payload'],roster),'lost original native guardian binding')
            self._retained_guardian(terminal,now)
        # Egg requires its own original verified guardian immediately in retained
        # canonical lineage; an independent egg receipt alone is insufficient.
        else:
            self._retained_egg(terminal,now)
            prior=self.db.execute("SELECT event,proof_id,purpose,raw,mac,digest,approval_digest FROM native33_events WHERE run=? AND kind='guardian'",(run,)).fetchall()
            need(len(prior)==1 and digest(prior[0][3])==prior[0][5],'missing original native guardian before egg')
            ge,gp,gpurpose,graw,gmac,_,gapproval=prior[0]
            g=self._parse(graw,gmac,gpurpose,now,historical=True,approval_digest=gapproval)
            need(gpurpose=='guardian' and g['kind']=='guardian' and g['event']==ge and g['run']==run and g['observed']<=qualified and
                 g['payload']['participants']==[p['actor'] for p in roster] and self._binding_matches(run,g['payload'],roster) and
                 self.db.execute('SELECT event FROM native33_proof_burn WHERE proof_sha=?',(g['nativeProofSha'],)).fetchone()==(ge,),'lost native guardian before egg')
            self._retained_guardian(g,now)
            gproof=self._proof_from_event(g,roster)
            need(gp==gproof.event_id and self.db.execute('SELECT run,digest FROM proofs WHERE id=?',(gp,)).fetchone()==(run,digest(repr(gproof).encode())),'lost guardian reducer proof')
        return (vpacket['run'],vpacket['actor'],qualification,raw,mac,digest(raw))
    def _retained_return(self,v,now):
        row=self.db.execute('SELECT run,actor,qualification,raw,mac,digest FROM native33_return_evidence WHERE event=?',(v['event'],)).fetchone()
        need(row is not None and row==self._return_evidence(v,row[3],row[4],now),'missing or changed durable native return evidence')
        return row
    def _replace_invalid_clear_pointers(self,run,site,roster,prior,now):
        # The canonical reducer's base proof check does not know about
        # stricter Stage33 native receipts. A fresh fully verified clear
        # may repair the pointer, but never rewrite a still-valid old clear.
        previous=self.entries[site]['admission']['previousMilestone']
        for p,old in prior:
            player=native_id(p['actor'])
            if old is not None:
                oldrun,oldtime=old
                lineage=self._lineage(p['actor'],site,now)
                pred=self._lineage(p['actor'],previous,now) if previous else None
                repair=lineage is None or pred is not None and lineage is not None and lineage['completed']<pred['completed']
                # The base reducer may already have replaced generic damaged
                # proof linkage. If it did, leave the new exact pointer alone.
                current=self.db.execute('SELECT run FROM milestone_clears WHERE world=? AND dungeon=? AND player=?',(WORLD,site,player)).fetchone()
                if current==(oldrun,) and repair:
                    fresh=self.db.execute("SELECT r.victory_event,w.event,w.observed FROM runs r JOIN return_witness w ON w.run=r.id WHERE r.id=? AND r.status='complete' AND r.dungeon=? AND r.world=? AND w.player=? AND w.settled=1",(run,site,WORLD,player)).fetchone()
                    need(fresh is not None,'missing fresh settled native clear replacement')
                    need(self.db.execute('UPDATE milestone_clears SET run=?,native_victory=?,return_event=?,completed_at=? WHERE world=? AND dungeon=? AND player=? AND run=? AND completed_at=?',
                        (run,*fresh,WORLD,site,player,oldrun,oldtime)).rowcount==1,'native clear replacement conflict')
            verified=self._lineage(p['actor'],site,now)
            need(verified is not None,'fresh clear cannot repair exact native lineage')
            if previous:
                pred=self._lineage(p['actor'],previous,now)
                need(pred is not None and verified['completed']>=pred['completed'],'fresh clear lacks current preceding native lineage')
    def ingest(self,raw,mac,purpose,now,*,return_evidence=None,egg_evidence=None,guardian_evidence=None):
        try:
            with self._verified_transaction():
                need(self._deployment(now),'expired or changed deployment approval')
                v=self._parse(raw,mac,purpose,now,historical=True);run=v['run'];payload=v['payload'];kind=v['kind'];t=v['observed']
                existing=self.db.execute('SELECT run,kind,purpose,raw,mac,digest,result,proof_id,approval_digest FROM native33_events WHERE event=?',(v['event'],)).fetchone()
                if kind=='guardian':
                    need(isinstance(guardian_evidence,tuple) and len(guardian_evidence)==2,'native guardian requires signed exact terminal HP evidence')
                    guardian=self._guardian_evidence(v,*guardian_evidence,now)
                    if existing:need(guardian==self._retained_guardian(v,now),'changed exact native guardian retry')
                else:need(guardian_evidence is None,'wrong purpose guardian evidence')
                if kind=='return':
                    need(isinstance(return_evidence,tuple) and len(return_evidence)==2,'native return requires signed raw path evidence')
                    ret=self._return_evidence(v,*return_evidence,now)
                    if existing:need(ret==self._retained_return(v,now),'changed exact native return retry')
                else:need(return_evidence is None,'wrong purpose return evidence')
                if kind=='egg':
                    need(isinstance(egg_evidence,tuple) and len(egg_evidence)==2,'native egg requires signed raw dual contacts')
                    egg=self._egg_evidence(v,*egg_evidence,now)
                    if existing:need(egg==self._retained_egg(v,now),'changed exact native egg retry')
                else:need(egg_evidence is None,'wrong purpose egg evidence')
                if existing:
                    need(existing[:6]==(run,kind,purpose,raw,mac,digest(raw)) and self._approved_at(existing[8],t) and self.db.execute('SELECT event FROM native33_proof_burn WHERE proof_sha=?',(v['nativeProofSha'],)).fetchone()==(v['event'],),'native event or approval conflict')
                    if existing[7] is not None:
                        roster=self._roster(run,now);need(roster is not None,'lost original native roster')
                        proof=self._proof_from_event(v,roster)
                        need(proof.event_id==existing[7] and self.db.execute('SELECT run,digest FROM proofs WHERE id=?',(existing[7],)).fetchone()==(run,digest(repr(proof).encode())),'lost or changed native scheduler proof')
                        if kind=='guardian':need(self._binding_matches(run,payload,roster),'lost native guardian/support binding')
                    elif kind=='admit':need(self._roster(run,now) is not None,'lost original native admission')
                    elif kind=='bind':
                        roster=self._roster(run,now);need(roster is not None and self._binding_matches(run,payload,roster,v['event']),'lost original native binding')
                    elif kind=='leave':need(self.db.execute('SELECT present FROM roster WHERE run=? AND player=?',(run,native_id(v['actor']))).fetchone()==(0,),'lost native departure journal')
                    return 'repeat'
                need(self.approved['issued']<=t and now-t<=40,'expired new native event')
                need(not self.db.execute('SELECT 1 FROM native33_proof_burn WHERE proof_sha=?',(v['nativeProofSha'],)).fetchone(),'native proof already consumed')
                self._expire(WORLD,now,run=run)
                if kind=='admit':
                    need(set(payload)=={'dungeon','roster','expires'} and isinstance(payload['roster'],list) and len(payload['roster']) in (1,2),'exact original roster/admission required')
                    roster=[profile(x) for x in payload['roster']];members=[x['actor'] for x in roster]
                    all_seats=members+[x['session'] for x in roster]+[x['lead'] for x in roster]
                    need(len({x['profileProofSha'] for x in roster})==len(roster),'aliased native profile provenance')
                    need(len(set(all_seats+[run,v['event'],self.scope['world'],self.scope['deployment']]))==len(all_seats)+4 and self._participant(v,roster),'duplicate original seat or session mismatch')
                    need(t<ticks(payload['expires'])<=min(t+12000,self.approved['expires']),'bad canonical run expiry')
                    dungeon=payload['dungeon'];need(dungeon in self.entries,'unknown canonical milestone')
                    if self.entries[dungeon]['level']==10:need(len(roster)==2,'capstones require both original actors')
                    previous=self.entries[dungeon]['admission']['previousMilestone']
                    if previous is not None:
                        for p in roster:need(self._lineage(p['actor'],previous,now) is not None,'missing independently native prerequisite')
                    self._expire(WORLD,now)
                    self._open_locked(dungeon,WORLD,[Participant(native_id(x['actor']),x['level'],x['realm']) for x in roster],t,payload['expires'],run_id=run)
                    if len(roster)==2:self.db.execute('INSERT INTO strict_party_attempts VALUES(?,2)',(run,))
                    self.db.execute('INSERT INTO native33_runs VALUES(?,?,?,?)',(run,v['event'],digest(canonical(self.scope)),canonical(roster)))
                    self._record_event(v,raw,mac,purpose,None,'native-admitted');return 'native-admitted'
                roster=self._roster(run,now);need(roster is not None and self._participant(v,roster),'original actor/session not retained')
                state=self.db.execute('SELECT dungeon,stage,status,world,native_entity,started,observed,expires,native_bound_at,native_bound_size FROM runs WHERE id=?',(run,)).fetchone()
                need(state is not None and state[2]=='running' and state[3]==WORLD and state[5]<=t<=now<state[7] and self._strict_viable(run),'canonical run not current')
                need(t>=state[6] or kind=='return','nonmonotonic native phase')
                original=[x['actor'] for x in roster];actor=native_id(v['actor']);members=tuple(native_id(x) for x in original)
                if kind=='leave':
                    need(set(payload)=={'participant','reason'} and payload['participant']==v['actor'] and payload['reason'] in ('native-disconnect','voluntary-leave'),'exact original signed departure required')
                    need(self.db.execute('SELECT present FROM roster WHERE run=? AND player=?',(run,actor)).fetchone()==(1,),'original seat already departed')
                    need(self._leave_locked(run,actor,t)=='unblocked','canonical departure rejected')
                    self._record_event(v,raw,mac,purpose,None,'native-left');return 'native-left'
                if kind=='bind':
                    expected={'guardianEntity','guardianPokemon'}|({'supportEntity','supportPokemon'} if len(roster)==2 else set())
                    need(set(payload)==expected and state[1]==3 and state[4] is None,'wrong original guardian/support binding phase')
                    ge,gp,se,sp=self._bound_ids(payload,roster)
                    need(not {x for x in (ge,gp,se,sp) if x is not None}&{native_id(x) for x in original+[p['session'] for p in roster]+[p['lead'] for p in roster]+[run,v['event'],self.scope['deployment'],self.scope['world']]},'aliased native guardian/support specimen')
                    need(self.db.execute('SELECT count(*) FROM roster WHERE run=? AND present=1',(run,)).fetchone()==(len(members),),'original roster no longer present')
                    self.db.execute('INSERT INTO native33_binding VALUES(?,?,?,?,?,?)',(run,v['event'],ge,gp,se,sp))
                    self.db.executemany('INSERT INTO native33_specimen_burn VALUES(?,?,?)',((value,run,kind) for value,kind in zip((ge,gp,se,sp),('guardian-entity','guardian-pokemon','support-entity','support-pokemon')) if value is not None))
                    self.db.execute('UPDATE runs SET native_entity=?,native_bound_at=?,native_bound_size=? WHERE id=?',(ge,t,len(members),run))
                    self._record_event(v,raw,mac,purpose,None,'native-bound');return 'native-bound'
                if kind in ('prepare','test','combine'):
                    need(set(payload)=={'participants'} and payload['participants']==original,'native survey original witnesses required')
                    event='native33:'+v['event'];proof=Proof(event,run,actor,kind,SOURCES[PHASES.index(kind)],t)
                elif kind=='guardian':
                    expected={'guardianEntity','guardianPokemon','battle','participants','directContributionProofSha','leads'}|({'supportEntity','supportPokemon'} if len(roster)==2 else set())
                    need(set(payload)==expected and payload['participants']==original and payload['leads']==[x['lead'] for x in roster],'exact original native guardian participants/leads required')
                    hashid(payload['directContributionProofSha'])
                    ge,gp,se,sp=self._bound_ids(payload,roster)
                    need(self._binding_matches(run,payload,roster) and state[4]==ge and state[8] is not None and state[8]<=t and state[9]==len(members),'wrong exact native guardian binding')
                    battle=native_id(payload['battle']);need(battle not in {ge,gp,se,sp,*members,*[native_id(x['session']) for x in roster],*[native_id(x['lead']) for x in roster],native_id(run),native_id(v['event']),native_id(self.scope['deployment']),native_id(self.scope['world'])},'aliased battle')
                    event='cobblemon:'+battle;proof=Proof(event,run,actor,'guardian','native-victory',t,ge,members)
                elif kind=='egg':
                    need(set(payload)=={'participants'} and payload['participants']==original and len(members)==2 and self.entries[state[0]]['egg'],'capstone original ritual required')
                    event='native33:'+v['event'];proof=Proof(event,run,actor,'egg','server-ritual',t,participants=members)
                elif kind=='return':
                    need(set(payload)=={'participant'} and payload['participant']==v['actor'],'independent original return only')
                    event='native33:'+v['event'];proof=Proof(event,run,actor,'return','server-spatial',t)
                else:raise ValueError('unknown canonical phase')
                prior=[(p,self.db.execute('SELECT run,completed_at FROM milestone_clears WHERE world=? AND dungeon=? AND player=?',(WORLD,state[0],native_id(p['actor']))).fetchone()) for p in roster] if kind=='return' else []
                result=self._record_locked(proof,WORLD,now)
                need(result in ('advanced','return-witnessed','complete'),'canonical reducer rejected or conflicting event')
                if kind=='guardian':self.db.execute('INSERT INTO native33_guardian_evidence VALUES(?,?,?,?,?)',(v['event'],*guardian))
                if kind=='return':self.db.execute('INSERT INTO native33_return_evidence VALUES(?,?,?,?,?,?,?)',(v['event'],*ret))
                if kind=='egg':self.db.execute('INSERT INTO native33_egg_evidence VALUES(?,?,?,?,?,?)',(v['event'],*egg))
                self._record_event(v,raw,mac,purpose,event,result)
                if kind=='return' and result=='complete':self._replace_invalid_clear_pointers(run,state[0],roster,prior,now)
                return result
        except (ValueError,KeyError,TypeError,PermissionError,sqlite3.IntegrityError,sqlite3.OperationalError):return 'rejected'
    def _lineage(self,actor,dungeon,now):
        """Verified retained native event digest + canonical committed milestone."""
        player=native_id(actor);e=self.entries.get(dungeon)
        if not e:return None
        row=self.db.execute('SELECT c.run,c.native_victory,c.return_event,c.completed_at FROM milestone_clears c WHERE c.world=? AND c.dungeon=? AND c.player=? AND c.completed_at<=? AND EXISTS(SELECT 1 '+milestone_links(e['egg'])+')',(WORLD,dungeon,player,now)).fetchone()
        if not row:return None
        return self._lineage_from_row(actor,dungeon,now,row)
    def _exact_run_lineage(self,actor,dungeon,run,now):
        # Exact completed native attempt, independent of first-clear pointer.
        # Repeat attempts never become equivalent to a personal reward claim.
        e=self.entries.get(dungeon)
        if not e:return None
        player=native_id(actor);stage=5 if e['egg'] else 4
        row=self.db.execute("SELECT r.id,r.victory_event,w.event,w.observed FROM runs r JOIN roster k ON k.run=r.id AND k.player=? AND k.qualified=1 JOIN return_witness w ON w.run=r.id AND w.player=k.player AND w.settled=1 WHERE r.id=? AND r.world=? AND r.dungeon=? AND r.stage=? AND r.status='complete' AND r.observed<=? AND w.observed<=?",
            (player,run,WORLD,dungeon,stage,now,now)).fetchone()
        if not row or row[1] is None:return None
        if e['egg']:
            egg=self.db.execute("SELECT e.event FROM egg_seals e JOIN egg_witness h ON h.run=e.run AND h.player=? WHERE e.run=? AND e.sealed=1 AND e.native_victory=?",(player,run,row[1])).fetchone()
            if not egg:return None
        return self._lineage_from_row(actor,dungeon,now,row)
    def _lineage_from_row(self,actor,dungeon,now,row):
        run,victory,returned,completed=row;roster=self._roster(run,now)
        if not roster or actor not in {p['actor'] for p in roster}:return None
        events=self.db.execute('SELECT event,kind,proof_id,purpose,raw,mac,digest,result,approval_digest FROM native33_events WHERE run=? ORDER BY rowid',(run,)).fetchall()
        seen={};hashes=[]
        try:
            for identifier,kind,proof_id,purpose,raw,mac,stored,result,approval_digest in events:
                v=self._parse(raw,mac,purpose,now,historical=True,approval_digest=approval_digest)
                need(v['run']==run and v['event']==identifier and v['kind']==kind and digest(raw)==stored and self._participant(v,roster) and self.db.execute('SELECT event FROM native33_proof_burn WHERE proof_sha=?',(v['nativeProofSha'],)).fetchone()==(identifier,),'damaged native event provenance')
                if kind=='guardian':self._retained_guardian(v,now)
                if kind=='return':self._retained_return(v,now)
                if kind=='egg':self._retained_egg(v,now)
                if proof_id:
                    proofrow=self.db.execute('SELECT run,digest FROM proofs WHERE id=?',(proof_id,)).fetchone()
                    proof=self._proof_from_event(v,roster)
                    need(proof.event_id==proof_id and proofrow==(run,digest(repr(proof).encode())),'missing or changed canonical reducer proof')
                    hashes.append((identifier,kind,stored,approval_digest,proof_id,proofrow[1]))
                else:hashes.append((identifier,kind,stored,approval_digest))
                seen.setdefault(kind,[]).append((proof_id,v))
            need(all(len(seen.get(k,[]))==1 for k in ('admit','prepare','test','combine','bind','guardian')) and len(seen.get('egg',[]))==int(self.entries[dungeon]['egg']),'missing original event chain')
            need(seen['guardian'][0][0]==victory and any(pid==returned and v['actor']==actor and v['observed']==completed for pid,v in seen.get('return',[])),'wrong native victory/return lineage')
            need(seen['admit'][0][1]['payload']['roster']==roster and {v['actor'] for _,v in seen.get('return',[])}=={p['actor'] for p in roster} and len(seen.get('return',[]))==len(roster),'changed signed original roster or incomplete returns')
            returns=sorted((native_id(v['actor']),pid,v['observed'],1) for pid,v in seen['return'])
            need(self.db.execute('SELECT player,event,observed,settled FROM return_witness WHERE run=? ORDER BY player',(run,)).fetchall()==returns and
                 self.db.execute('SELECT player FROM roster WHERE run=? AND qualified=1 ORDER BY player',(run,)).fetchall()==[(native_id(x),) for x in sorted(p['actor'] for p in roster)],'lost original settled return seat')
            if self.entries[dungeon]['egg']:
                eid,ev=seen['egg'][0]
                need(self.db.execute('SELECT event,native_victory,sealed FROM egg_seals WHERE run=?',(run,)).fetchone()==(eid,victory,1) and
                     self.db.execute('SELECT player FROM egg_witness WHERE run=? ORDER BY player',(run,)).fetchall()==[(x[0],) for x in returns],'lost exact sealed egg witness group')
            b=seen['bind'][0][1];g=seen['guardian'][0][1]
            need(b['observed']<=g['observed'] and g['payload']['leads']==[x['lead'] for x in roster] and self._bound_ids(b['payload'],roster)==self._bound_ids(g['payload'],roster),'changed native binding or original linked leads')
            ge,gp=(native_id(b['payload'][k]) for k in ('guardianEntity','guardianPokemon'))
            need(self._binding_matches(run,b['payload'],roster,b['event']) and
                 self.db.execute('SELECT native_entity,native_bound_at,native_bound_size FROM runs WHERE id=?',(run,)).fetchone()==(ge,b['observed'],len(roster)),'missing original native binding lineage')
            leaves=[v['actor'] for _,v in seen.get('leave',[])]
            need(len(leaves)==len(set(leaves)),'duplicate signed departure')
            return dict(run=run,dungeon=dungeon,completed=completed,events=hashes)
        except (ValueError,KeyError,TypeError):return None
    def milestone(self,actor,realm,now):
        """Read-only snapshot. No character level, profile authority, or regional grant."""
        if self.db.in_transaction:return None
        try:
            self.db.execute('BEGIN')
            hexid(actor);need(realm in REALMS and self._deployment(now),'wrong milestone scope')
            sites={e['level']:e['id'] for e in self.entries.values() if e['realm']==realm}
            first=self._lineage(actor,sites[3],now);second=self._lineage(actor,sites[6],now) if first else None
            existing={r[0] for r in self.db.execute('SELECT dungeon FROM milestone_clears WHERE world=? AND player=? AND dungeon IN (?,?)',(WORLD,native_id(actor),sites[3],sites[6]))}
            completed={r[0] for r in self.db.execute("SELECT DISTINCT r.dungeon FROM runs r JOIN roster k ON k.run=r.id WHERE r.world=? AND r.status='complete' AND k.player=? AND k.qualified=1 AND r.dungeon IN (?,?)",(WORLD,native_id(actor),sites[3],sites[6]))}
            need(completed<=existing and (first is not None)==(sites[3] in existing) and (second is not None)==(sites[6] in existing),'damaged native milestone chain')
            # A newly repaired L3 pointer cannot authorize an earlier L6
            # pointer. Keep the independently verified L3 progression while
            # requiring a fresh L6 clear; never project the stale higher tier.
            if second and second['completed']<first['completed']:second=None
            level=6 if second else 3 if first else 0
            lineage=[r for r in (first,second) if r]
            payload=[MILESTONE_DOMAIN,self.scope,actor,REALMS[realm],level,lineage]
            return dict(scope=dict(self.scope),actor=actor,realm=REALMS[realm],regionalMilestoneLevel=level,observed=now,
                        schedulerMilestoneProofSha=digest(canonical(payload)),nativeLineage=lineage)
        except (ValueError,KeyError,TypeError,sqlite3.Error):return None
        finally:
            if self.db.in_transaction:self.db.rollback()
