"""Exact nine-node talent budget via the actual shared owner lane and signed native same-file receipt.
The legacy four-node spend lane must be independently OFF. No effect application, native host mount or key creation."""
from pathlib import Path
import sqlite3,json
from contextlib import contextmanager
from hashlib import sha256
from hmac import digest,compare_digest
from uuid import UUID
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,Settlement,DOMAIN,canonical,need,uid,sh,tick
SCHEMA='origins/corrected-woodland-nine-talent/1';NATIVE_DOMAIN=(SCHEMA+'\0').encode();TREE='7bdcce84fcd81486aadced97f711a2b1f472a6150ae1f6220e63968cb778e187'
GEOMETRY='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
STAGE='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65'
PACKSET='ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390'
POLICY='1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296'
GEOMETRY_BASIS='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
PAIR='ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1';SOLO='cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09'
XP=(0,1,3,6,10,15,21,28,36,45);PRE={3:2,5:4,6:5,8:7,9:8}
FIELDS={'schema','owner','world','deployment','session','nonce','stage','geometry','packset','tree','role','xp','level','profileRevision','profileSha','revision','tick','node','branch','before','after'}
def strict(raw):
    need(type(raw) is bytes and 0<len(raw)<=8192,'invalid bounded native JSON')
    try:v=json.loads(raw);need(type(v) is dict and canonical(v)==raw,'invalid canonical native JSON');return v
    except (ValueError,TypeError,UnicodeError):raise ValueError('invalid native JSON')
def count(v):return sum(i!=0 for i in v)
def vec(v,level):return type(v) is list and len(v)==9 and all(type(b) is int and 0<=b<=2 and (b==0 or i+2<=level and (i+2 not in PRE or v[PRE[i+2]-2]!=0)) for i,b in enumerate(v)) and count(v)<=level-1
def valid(m):
    if type(m) is not dict or set(m)!=FIELDS or (m['schema'],m['stage'],m['geometry'],m['packset'],m['tree'])!=(SCHEMA,STAGE,GEOMETRY,PACKSET,TREE):return False
    ids=[m[k] for k in ('owner','world','deployment','session','nonce')]
    if not all(map(uid,ids)) or len(set(ids))!=5:return False
    role,xp,lv,node,branch=(m[k] for k in ('role','xp','level','node','branch'))
    if not all(type(v) is int for v in (role,xp,lv,node,branch)) or not (1<=role<=6 and 3<=xp<=45 and lv==sum(xp>=t for t in XP) and 2<=node<=lv and 1<=branch<=2):return False
    a,b=m['before'],m['after']
    return all(tick(m[k]) and m[k]>0 for k in ('revision','profileRevision')) and tick(m['tick']) and sh(m['profileSha']) and vec(a,lv) and vec(b,lv) and count(a)<lv-1 and a[node-2]==0 and b==[branch if i==node-2 else x for i,x in enumerate(a)] and (node not in PRE or a[PRE[node]-2]!=0)
class CorrectedTalentBridge:
    def __init__(self,path,shared,native_key,profile_key,legacy_host,tree,reward_authority=None):
        need(type(shared) is CorrectedOwnerFenceJournal and shared.stage==STAGE and shared.geometry==GEOMETRY and shared.packset==PACKSET and type(native_key) is bytes and type(profile_key) is bytes and len(native_key)==len(profile_key)==32 and any(native_key) and any(profile_key) and len({native_key,profile_key,*shared.keys.values(),shared._coordinator})==len(shared.keys)+3 and legacy_host is not None and sha256(tree).hexdigest()==TREE,'independent exact nine talent sources')
        self.shared,self.native_key,self.profile_key,self.host=shared,native_key,profile_key,legacy_host;self.key=shared.keys['TALENT'];self.reward_authority=reward_authority;self.db=sqlite3.connect(path,isolation_level=None)
        self.db.execute('PRAGMA synchronous=EXTRA')
        with self.txn():
            self.db.execute('CREATE TABLE IF NOT EXISTS corrected_talent_scope_v1(world TEXT,deployment TEXT,stage TEXT,geometry TEXT,packset TEXT,tree TEXT)')
            r=self.db.execute('SELECT * FROM corrected_talent_scope_v1').fetchall();scope=(shared.world,shared.deployment,STAGE,GEOMETRY,PACKSET,TREE)
            if not r:self.db.execute('INSERT INTO corrected_talent_scope_v1 VALUES(?,?,?,?,?,?)',scope)
            else:need(r==[scope],'wrong exact talent journal scope')
            self.db.execute("""CREATE TABLE IF NOT EXISTS corrected_talent_order_v1(
                nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,revision INTEGER NOT NULL,plan BLOB NOT NULL,profile BLOB NOT NULL,profile_tag BLOB NOT NULL,
                state TEXT NOT NULL CHECK(state IN ('RESERVED','STARTED','SETTLED')),native_file TEXT UNIQUE,receipt BLOB,receipt_tag BLOB,
                settlement BLOB,settle_tag BLOB, UNIQUE(owner,revision))""")
            self.db.execute("CREATE UNIQUE INDEX IF NOT EXISTS corrected_talent_open_per_owner_v1 ON corrected_talent_order_v1(owner) WHERE state IN ('RESERVED','STARTED')")
    def close(self):self.db.close()
    @contextmanager
    def txn(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:yield;self.db.execute('COMMIT')
        except BaseException:
            if self.db.in_transaction:self.db.execute('ROLLBACK')
            raise
    @staticmethod
    def intent(m):return sha256(canonical(m)).hexdigest()
    def _scope(self,p,m):
        need(type(p) is Plan and p.valid() and p.lane=='TALENT' and valid(m) and p.intent==self.intent(m) and (p.stage,p.geometry,p.packset)==(STAGE,GEOMETRY,PACKSET) and (p.world,p.deployment,p.owner,p.session,p.nonce)==tuple(m[k] for k in ('world','deployment','owner','session','nonce')) and p.observed==m['tick']<=p.expires<=p.observed+40,'wrong exact common talent operation')
    def _profile(self,m,raw,tag,now):
        v=strict(raw);scope=v.get('scope')
        need(type(tag) is bytes and len(tag)==32 and compare_digest(tag,digest(self.profile_key,canonical(['ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1',v]),'sha256')) and
             set(v)=={'scope','actor','session','realm','role','characterLevel','xp','profileRevision','phase','observed','nativeProfileSha','playerFileSha'} and type(scope) is dict and
             set(scope)=={'deployment','world','archive','policy','stage','packset','geometryBasis','pairSelection','soloSelection'} and
             (scope['deployment'],scope['world'],scope['archive'],scope['stage'],scope['packset'])==(UUID(m['deployment']).hex,UUID(m['world']).hex,GEOMETRY,STAGE,PACKSET) and (scope['policy'],scope['geometryBasis'],scope['pairSelection'],scope['soloSelection'])==(POLICY,GEOMETRY_BASIS,PAIR,SOLO) and
             (v['actor'],v['session'],v['role'],v['characterLevel'],v['xp'],v['profileRevision'],v['nativeProfileSha'])==(UUID(m['owner']).hex,UUID(m['session']).hex,m['role'],m['level'],m['xp'],m['profileRevision'],m['profileSha']) and
             v['phase'] in ('HUNT_XP','DUNGEON_REWARD','SCOPE_MIGRATION') and v['realm'] in ('Articuno','Zapdos','Moltres') and sh(v['playerFileSha']) and tick(v['observed']) and v['observed']<=now<=v['observed']+40 and self.host.current_selected_profile_matches(v) is True and self.host.legacy_talent_writer_off(m) is True,'current exact signed selected earned profile and legacy writer OFF required')
    def _head(self,m):
        row=self.db.execute("SELECT plan FROM corrected_talent_order_v1 WHERE owner=? AND state='SETTLED' ORDER BY revision DESC LIMIT 1",(m['owner'],)).fetchone()
        if row is None:return m['revision']==1 and m['before']==[0]*9
        a=strict(row[0]);return a['revision']+1==m['revision'] and a['role']==m['role'] and a['profileRevision']<=m['profileRevision'] and a['xp']<=m['xp'] and a['tick']<=m['tick'] and a['after']==m['before'] and (a['profileRevision']!=m['profileRevision'] or a['profileSha']==m['profileSha'])
    def _tag(self,p):return digest(self.key,DOMAIN+b'PLAN\0'+canonical(p.body()),'sha256')
    def prepare(self,p,m,profile,tag,now):
        self._scope(p,m);self._profile(m,profile,tag,now)
        with self.txn():need(self._head(m),"wrong previous corrected choice budget")
        permit=self.shared.reserve(p,self._tag(p),now)
        with self.txn():
            row=self.db.execute('SELECT plan,profile,profile_tag,state FROM corrected_talent_order_v1 WHERE nonce=?',(p.nonce,)).fetchone()
            if row is None:
                need(self._head(m),'wrong previous nine-choice budget')
                self.db.execute("INSERT INTO corrected_talent_order_v1(nonce,owner,revision,plan,profile,profile_tag,state) VALUES(?,?,?,?,?,?,'RESERVED')",(p.nonce,p.owner,m['revision'],canonical(m),profile,tag))
            else:need(row==(canonical(m),profile,tag,'RESERVED'),'changed talent reservation')
        return permit
    def dispatch(self,p,m,now):
        self._scope(p,m)
        with self.txn():
            row=self.db.execute('SELECT plan,profile,profile_tag,state FROM corrected_talent_order_v1 WHERE nonce=?',(p.nonce,)).fetchone()
            need(row is not None and row[0]==canonical(m) and row[3]=='RESERVED' and self._head(m),'no exact local talent reservation');self._profile(m,row[1],row[2],now)
        permit=self.shared.start(p,self._tag(p),now)
        try:
            with self.txn():
                need(self.db.execute("UPDATE corrected_talent_order_v1 SET state='STARTED' WHERE nonce=? AND state='RESERVED'",(p.nonce,)).rowcount==1,'talent STARTED race')
        except BaseException:self.shared.quarantine(p);raise
        return permit
    def expire(self,p,m,now):
        self._scope(p,m)
        row=self.db.execute("SELECT state,plan FROM corrected_talent_order_v1 WHERE nonce=?",(p.nonce,)).fetchone()
        old=self.shared.release_permit(p)
        if old is None:
            need(row==('RESERVED',canonical(m)) and self.shared.expire(p,now),'native unstarted expiry unproven')
            old=self.shared.release_permit(p)
        need(old is not None and strict(old.payload)['phase']=='EXPIRED','not a durably expired talent')
        with self.txn():
            if row is not None:need(row==('RESERVED',canonical(m)) and self.db.execute("DELETE FROM corrected_talent_order_v1 WHERE nonce=? AND state='RESERVED'",(p.nonce,)).rowcount==1,'changed expired talent row')
        return old

    def _native(self,p,raw,tag):
        b=strict(raw);m=dict(b);file=m.pop('nativeFileSha',None);committed=m.pop('committedTick',None);self._scope(p,m)
        need(tick(committed) and m['tick']<=committed<=min(m['tick']+40,p.expires) and sh(file) and type(tag) is bytes and len(tag)==32 and compare_digest(tag,digest(self.native_key,NATIVE_DOMAIN+raw,'sha256')),'unverified exact same-file talent receipt')
        s=Settlement(p,sha256(b'origins/corrected-woodland-common-nine-talent/1\0'+raw+tag).hexdigest(),file,committed)
        return m,s,digest(self.key,DOMAIN+b'SETTLE\0'+canonical(s.body()),'sha256')
    def durable_matches(self,s):
        try:
            row=self.db.execute('SELECT state,plan,native_file,receipt,receipt_tag,settlement,settle_tag FROM corrected_talent_order_v1 WHERE nonce=?',(s.plan.nonce,)).fetchone()
            if row is None or row[0]!='SETTLED':return False
            m,expected,seal=self._native(s.plan,row[3],row[4])
            return expected==s and row[1:3]==(canonical(m),s.native_file) and row[5:]==(canonical(s.body()),seal)
        except (ValueError,TypeError,KeyError):return False
    def accept(self,p,raw,tag):
        m,s,seal=self._native(p,raw,tag);state=self.shared.outstanding(p.owner)
        if state is not None:need(state[0]==p and state[1] in ('started','quarantined') and state[2]<=s.settled_tick,'wrong shared talent STARTED')
        else:need(self.durable_matches(s),'unknown closed talent operation')
        with self.txn():
            row=self.db.execute('SELECT state,plan,native_file,receipt,receipt_tag,settlement,settle_tag FROM corrected_talent_order_v1 WHERE nonce=?',(p.nonce,)).fetchone()
            need(row is not None and row[1]==canonical(m),'wrong retained talent intent')
            if row[0]=='STARTED':
                need(self._head(m),'talent budget changed during native write')
                self.db.execute("UPDATE corrected_talent_order_v1 SET state='SETTLED',native_file=?,receipt=?,receipt_tag=?,settlement=?,settle_tag=? WHERE nonce=?",(s.native_file,raw,tag,canonical(s.body()),seal,p.nonce))
            else:need(row==('SETTLED',canonical(m),s.native_file,raw,tag,canonical(s.body()),seal),'changed talent save replay')
        need(self.durable_matches(s),'missing durable talent budget')
        result=self.shared.settle(s,seal);permit=self.shared.release_permit(p);need(permit is not None,'missing shared signed talent release')
        return result,permit

    def current_settled(self,owner):
        need(uid(owner) and self.shared.outstanding(owner) is None,'owner mutation unresolved')
        row=self.db.execute("SELECT plan,receipt,receipt_tag,settlement FROM corrected_talent_order_v1 WHERE owner=? AND state='SETTLED' ORDER BY revision DESC LIMIT 1",(owner,)).fetchone()
        if row is None:return None
        m=strict(row[0]);body=strict(row[3]);p=Plan(**{k:v for k,v in body['plan'].items() if k!='schema'})
        native,settlement,seal=self._native(p,row[1],row[2]);permit=self.shared.release_permit(p)
        need(native==m and self.durable_matches(settlement) and permit is not None and strict(permit.payload).get('receipt')==settlement.receipt and self.shared.outstanding(owner) is None,'corrected talent receipt not exact common settled')
        return m,settlement


    def current_proof(self,profile,profile_tag,now,proof_key):
        """Read-only opaque native current talent claim. Separate key and current
        selected profile auth; historical native file SHA is write evidence,
        not a claim that later playerdata remains byte-identical."""
        need(type(proof_key) is bytes and len(proof_key)==32 and any(proof_key) and proof_key not in {self.native_key,self.profile_key,self.shared._coordinator,*self.shared.keys.values()},'independent corrected current talent proof key')
        v=strict(profile);scope=v.get('scope')
        need(type(profile_tag) is bytes and len(profile_tag)==32 and compare_digest(profile_tag,digest(self.profile_key,canonical(['ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1',v]),'sha256')) and type(scope) is dict and
             set(v)=={'scope','actor','session','realm','role','characterLevel','xp','profileRevision','phase','observed','nativeProfileSha','playerFileSha'} and set(scope)=={'deployment','world','archive','policy','stage','packset','geometryBasis','pairSelection','soloSelection'} and scope.get('policy')==POLICY and (scope['geometryBasis'],scope['pairSelection'],scope['soloSelection'])==(GEOMETRY_BASIS,PAIR,SOLO) and scope.get('stage')==STAGE and scope.get('archive')==GEOMETRY and scope.get('packset')==PACKSET and scope.get('world')==UUID(self.shared.world).hex and scope.get('deployment')==UUID(self.shared.deployment).hex and v.get('phase') in ('HUNT_XP','DUNGEON_REWARD','SCOPE_MIGRATION') and
             type(v.get('role')) is int and 1<=v['role']<=6 and type(v.get('characterLevel')) is int and 3<=v['characterLevel']<=10 and type(v.get('xp')) is int and 3<=v['xp']<=45 and v['characterLevel']==sum(v['xp']>=t for t in XP) and sh(v.get('nativeProfileSha')) and sh(v.get('playerFileSha')) and v.get('realm') in ('Articuno','Zapdos','Moltres') and tick(v.get('profileRevision')) and v['profileRevision']>0 and tick(v.get('observed')) and tick(now) and v['observed']<=now<=v['observed']+20 and self.host.current_selected_profile_matches(v) is True,'exact current corrected selected profile')
        owner=str(UUID(hex=v['actor']));session=str(UUID(hex=v['session']));current=self.current_settled(owner)
        rev=0;mark='none';file='none';receipt='none'
        if current is not None:
            m,s=current
            need(m['role']==v['role'] and m['profileRevision']<=v['profileRevision'] and m['xp']<=v['xp'] and m['tick']<=s.settled_tick<=v['observed'] and vec(m['after'],v['characterLevel']),'changed corrected current earned identity')
            rev=m['revision'];mark=self.intent(m);file=s.native_file;receipt=s.receipt
        need(self.host.actual_corrected_talent_marker_observed(v,mark) is True and self.shared.outstanding(owner) is None and self.current_settled(owner)==current and self.host.current_selected_profile_matches(v) is True and self.host.actual_corrected_talent_marker_observed(v,mark) is True,'actual current marker or profile changed')
        claim=dict(owner=owner,session=session,world=self.shared.world,deployment=self.shared.deployment,stage=STAGE,geometry=GEOMETRY,packset=PACKSET,profileSha=v['nativeProfileSha'],profileRevision=v['profileRevision'],role=v['role'],level=v['characterLevel'],observed=v['observed'],markerSha=mark,talentRevision=rev,nativeFileSha=file,commonReceiptSha=receipt)
        raw=canonical(claim);return claim,digest(proof_key,b'origins/corrected-woodland-current-nine-talent/2\0'+raw,'sha256')
