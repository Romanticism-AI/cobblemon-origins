"""Distinct future capture-only generation journal; no live capture or mode writer.
A separate combined physical-slot ledger must provide the authoritative mode
witness; this journal never makes an ordinary managed combat original catchable.
The paid native callback and persistent owned storage proof are separate.
"""
from dataclasses import dataclass,asdict
from uuid import UUID
from hashlib import sha256
import json,sqlite3
from fifty_capture_artifact import CaptureStorage,Scope,hx,DOMAIN
from capture_generation_scope import CaptureStageScope,ModePopulation
from reward_outbox import encoded
from cadence import require,Refused,Conflict

@dataclass(frozen=True)
class Reservation:
    scope:CaptureStageScope;reservation:UUID;slot:str;generation:int;owner:UUID;session:UUID;entity:UUID;specimen:UUID;family:str;species:str;realm:str;ballDebit:str;modeWitness:str;createdTick:int
@dataclass(frozen=True)
class OwnedResult:
    reservation:str;family:str;species:str;owner:str;specimen:str;realm:str;location:str;storageProof:str;restartProof:str;ordinaryLootGranted:bool=False
class Authority:
    def review_mode(self,reservation):return False
    def review_paid_callback(self,reservation,event):return False
    def review_stopped_artifact(self,reservation,event,sealed_capture_scope):return False
    def review_restart(self,reservation,event,witness,restart):return False

def open_live(*args,**kwargs):raise PermissionError('no combined capture-capable generation or native owner storage host registered')
def serial(r):
    d=asdict(r);d['scope']=r.scope.fields();return json.dumps(d,sort_keys=True,separators=(',',':'),default=str)
class _Reservations:
    def __init__(self,path,population,authority,storage):
        require(type(population) is ModePopulation and isinstance(authority,Authority) and type(storage) is CaptureStorage,'exact independent future combined mode review')
        self.population=population;self.scope=population.scope;scope=self.scope;self.a=authority;self.storage=storage;self.db=sqlite3.connect(path,isolation_level=None);self.db.execute('PRAGMA foreign_keys=ON');self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS capture_scope(id INTEGER PRIMARY KEY CHECK(id=1),payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS capture_attempt(reservation TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,owner TEXT NOT NULL,entity TEXT UNIQUE NOT NULL,specimen TEXT UNIQUE NOT NULL,ball_debit TEXT UNIQUE NOT NULL,payload TEXT NOT NULL,
          state TEXT NOT NULL CHECK(state IN ('RESERVED','NATIVE_PAID','SEALED','VERIFIED')),callback TEXT UNIQUE,storage TEXT UNIQUE,restart TEXT UNIQUE,result TEXT,UNIQUE(slot,generation));
        CREATE UNIQUE INDEX IF NOT EXISTS capture_one_owner_active ON capture_attempt(owner) WHERE state!='VERIFIED';''')
        value=encoded(scope.fields());self.db.execute('INSERT OR IGNORE INTO capture_scope VALUES(1,?)',(value,));require(self.db.execute('SELECT payload FROM capture_scope WHERE id=1').fetchone()==(value,),'future capture namespace changed')
    def close(self):self.db.close()
    def _valid(self,r):
        require(type(r) is Reservation and r.scope==self.scope and type(r.slot) is str and r.slot.endswith('/bed-01') and type(r.generation) is int and r.generation>0 and type(r.createdTick) is int and r.createdTick>=0,'exact capture-only generation')
        ids=(r.reservation,r.owner,r.session,r.entity,r.specimen);require(all(type(x) is UUID and x.int!=0 for x in ids) and len(set(ids))==len(ids) and hx(r.ballDebit) and hx(r.modeWitness),'exact paid ball/mode witness/native identity')
        p=self.storage.profiles.get(r.family);slot=self.population.policy.get(r.slot);require(p is not None and p.native_id==r.species and r.realm in p.realms and slot is not None and (slot.family,slot.species,slot.realm)==(r.family,r.species,r.realm),'wrong linked root/species/region or exact physical slot')
    def _approve(self,fn,*args):
        try:v=fn(*args)
        except Exception as e:raise Refused('independent capture authority unavailable') from e
        require(v is True,'unverified capture prerequisite')
    def reserve(self,r):
        self._valid(r);w=self.population.capture_mode_witness(r.slot,r.generation)
        require((w['scope'],w['actor'],w['session'],w['entity'],w['pokemon'],w['ballReservation'],w['paidBallProofSha'],w['witness'])==(r.scope.fields(),r.owner.hex,r.session.hex,r.entity.hex,r.specimen.hex,r.reservation.hex,r.ballDebit,r.modeWitness),'reservation does not match exact same-slot capture B and paid unit')
        self._approve(self.a.review_mode,r)  # exact shared bed generation-mode proof, not an ordinary B
        key=r.reservation.hex;raw=serial(r);self.db.execute('BEGIN IMMEDIATE')
        try:
            old=self.db.execute('SELECT payload,state FROM capture_attempt WHERE reservation=?',(key,)).fetchone()
            if old:require(old[0]==raw,'immutable capture attempt changed');self.db.commit();return old[1]
            try:self.db.execute("INSERT INTO capture_attempt VALUES(?,?,?,?,?,?,?,?,'RESERVED',NULL,NULL,NULL,NULL)",(key,r.slot,r.generation,r.owner.hex,r.entity.hex,r.specimen.hex,r.ballDebit,raw))
            except sqlite3.IntegrityError as e:raise Conflict('physical capture generation, original, ball, or actor already reserved') from e
            self.db.commit();return 'RESERVED'
        except BaseException:self.db.rollback();raise
    def paid(self,r,event):
        self._valid(r);require(hx(event),'exact actual native paid capture event digest required');self._approve(self.a.review_paid_callback,r,event)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            row=self.db.execute('SELECT payload,state,callback FROM capture_attempt WHERE reservation=?',(r.reservation.hex,)).fetchone();require(row and row[0]==serial(r),'unknown immutable capture reservation')
            if row[1]!='RESERVED':require(row[2]==event,'another native capture callback');self.db.commit();return row[1]
            self.db.execute("UPDATE capture_attempt SET state='NATIVE_PAID',callback=? WHERE reservation=?",(event,r.reservation.hex));self.db.commit();return 'NATIVE_PAID'
        except BaseException:self.db.rollback();raise
    def seal(self,r,capture_scope,root,manifest,tag,key):
        self._valid(r);row=self.db.execute('SELECT payload,state,callback,storage FROM capture_attempt WHERE reservation=?',(r.reservation.hex,)).fetchone();require(row and row[0]==serial(r) and row[1] in ('NATIVE_PAID','SEALED','VERIFIED') and hx(row[2]),'no actual native capture callback')
        s=capture_scope;require(type(s) is Scope and (s.deployment,s.world,s.account,s.specimen,s.entity,s.reservation,s.session,s.family,s.species,s.realm,s.paid_capture_proof)==(r.scope.deployment,r.scope.world,r.owner,r.specimen,r.entity,r.reservation,r.session,r.family,r.species,r.realm,row[2]) and s.origin_tick>=r.createdTick,'capture export changes original native paid identity')
        self._approve(self.a.review_stopped_artifact,r,row[2],s);w=self.storage.verify(root,s,manifest,tag,key);digest=w['witnessSha256'];payload=encoded(w)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            current=self.db.execute('SELECT payload,state,callback,storage FROM capture_attempt WHERE reservation=?',(r.reservation.hex,)).fetchone();require(current and current[0]==serial(r) and current[2]==row[2],'capture state changed during save review')
            if current[1] in ('SEALED','VERIFIED'):require(current[3]==payload,'another stopped artifact proof');self.db.commit();return w
            self.db.execute("UPDATE capture_attempt SET state='SEALED',storage=? WHERE reservation=? AND state='NATIVE_PAID'",(payload,r.reservation.hex));self.db.commit();return w
        except BaseException:self.db.rollback();raise
    def verify_restart(self,r,restart):
        self._valid(r);require(hx(restart),'exact genuine restart and original owned record proof')
        row=self.db.execute('SELECT payload,state,callback,storage,restart,result FROM capture_attempt WHERE reservation=?',(r.reservation.hex,)).fetchone();require(row and row[0]==serial(r) and row[1] in ('SEALED','VERIFIED') and row[3],'missing sealed original capture storage')
        witness=json.loads(row[3]);self._approve(self.a.review_restart,r,row[2],witness,restart)
        result=OwnedResult(r.reservation.hex,r.family,r.species,r.owner.hex,r.specimen.hex,r.realm,witness['location'],witness['witnessSha256'],restart)
        self.db.execute('BEGIN IMMEDIATE')
        try:
            current=self.db.execute('SELECT payload,state,callback,storage,restart,result FROM capture_attempt WHERE reservation=?',(r.reservation.hex,)).fetchone();require(current is not None and current[:4]==row[:4],'capture proof changed during restart review')
            if current[1]=='VERIFIED':require(current[4]==restart and current[5]==encoded(asdict(result)),'conflicting restart');self.db.commit();return result
            self.db.execute("UPDATE capture_attempt SET state='VERIFIED',restart=?,result=? WHERE reservation=? AND state='SEALED'",(restart,encoded(asdict(result)),r.reservation.hex));self.db.commit();return result
        except BaseException:self.db.rollback();raise
