"""Renewable population durable reference; OFF, independent native verifier required.
No native add, capture, drop, XP or currency writer. Never shares the pilot B/fleet
namespace. A new generation requires durable identity and exact terminal/save
evidence; the sight of an unloaded entity is not a terminal event.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
from uuid import UUID
import json,os,re,sqlite3,stat,threading

POLICY_SHA='2cad6d3872ce3c7d3f661bef9149b0d6cd4a4bfa136c8615d71c1970d10de1d4'
ARCHIVE='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
NAME='renewable-population-cadence.v2.sqlite'
MAX_TICK=(1<<63)-100_000
HELD=('PENDING','BOUND','TERMINAL','FENCED')
class Refused(RuntimeError):pass
class Conflict(RuntimeError):pass

def require(ok,msg):
    if not ok:raise Refused(msg)
def _uuid(x):
    require(isinstance(x,UUID) and x.int!=0,'real native UUID required')
    return x.hex
def _tick(x):
    require(type(x) is int and 0<=x<=MAX_TICK,'world saved clock required')
    return x
def _digest(x):return sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()

@dataclass(frozen=True)
class Slot:
    slot:str; site:str; family:str; species:str; realm:str; level:int
    region:str; witness:str; cooldown_min:int; cooldown_max:int; window:str
    def allowed(self,day):
        require(type(day) is int and 0<=day<24000,'independent native time of day required')
        return self.window=='any' or (13000<=day<23000 if self.window=='night' else 12000<=day<23000)
    def delay(self,scope,gen):
        stable=int(_digest([scope.deployment.hex,scope.world.hex,scope.archive,self.slot,gen])[:16],16)
        return self.cooldown_min+stable%(self.cooldown_max-self.cooldown_min+1)

def candidate_policy(path):
    raw=Path(path).read_bytes()
    require(sha256(raw).hexdigest()==POLICY_SHA,'exact candidate rates/site geometry required')
    obj=json.loads(raw)
    require(obj['archive']==ARCHIVE and obj['ratesApproved'] is False,'candidate is not independent approval')
    slots={}
    for r in obj['slots']:
        s=Slot(r['slot'],r['site'],r['family'],r['species'],r['realm'],r['level'],r['region'],r['witness'],
            r['cooldownMinTicks'],r['cooldownMaxTicks'],r['dayWindow'])
        require(s.slot not in slots and s.slot==s.site+'/bed-01' and s.cooldown_min>0 and s.cooldown_min<=s.cooldown_max,'bad exact slot')
        slots[s.slot]=s
    require(len(slots)==14,'one actual bed per physically reviewed habitat')
    return MappingProxyType(slots)

@dataclass(frozen=True)
class Scope:
    deployment:UUID; world:UUID; archive:str=ARCHIVE; policy_sha:str=POLICY_SHA
    def fields(self):
        d,w=_uuid(self.deployment),_uuid(self.world)
        require(d!=w and self.archive==ARCHIVE and self.policy_sha==POLICY_SHA,'wrong exact renewable scope')
        return dict(deployment=d,world=w,archive=self.archive,policy=self.policy_sha)

@dataclass(frozen=True)
class Receipt:
    serial:str; context:str

class NativeAuthority:
    """OFF by default. Trusted host supplies native-only evidence, never a request.
    A fixture can exercise protocol by overriding this method; that is not a
    released authority or an actual native callback. No production host exists.
    Review is an offline verification of transferred evidence; it must not call
    the server thread, network, or this ledger while a transaction is held.
    """
    def review(self,kind,scope,expected,opaque):return None

_SCHEMA="""
CREATE TABLE namespace(k TEXT PRIMARY KEY,v TEXT NOT NULL);
CREATE TABLE clock(id INTEGER PRIMARY KEY CHECK(id=1),tick INTEGER NOT NULL);
CREATE TABLE slots(slot TEXT PRIMARY KEY, generation INTEGER NOT NULL DEFAULT 0,
 state TEXT NOT NULL CHECK(state IN ('EMPTY','PENDING','BOUND','TERMINAL','COOLDOWN','FENCED')),
 due INTEGER NOT NULL DEFAULT 0, entity TEXT,pokemon TEXT,spawn_tick INTEGER,
 engage TEXT,actor TEXT,session TEXT,battle TEXT,engage_until INTEGER,terminal_kind TEXT,terminal_tick INTEGER,terminal_serial TEXT);
CREATE UNIQUE INDEX one_active_actor ON slots(actor) WHERE engage IS NOT NULL;
CREATE UNIQUE INDEX one_active_session ON slots(session) WHERE engage IS NOT NULL;
CREATE TABLE generations(slot TEXT NOT NULL REFERENCES slots(slot),generation INTEGER NOT NULL,entity TEXT NOT NULL,pokemon TEXT NOT NULL,
 planned_tick INTEGER NOT NULL,phase TEXT NOT NULL,insert_serial TEXT UNIQUE,terminal_serial TEXT UNIQUE,retire_serial TEXT UNIQUE,
 terminal_kind TEXT,terminal_tick INTEGER,terminal_actor TEXT,terminal_session TEXT,terminal_battle TEXT,terminal_context TEXT,
 retire_saved_tick INTEGER,retired_tick INTEGER,
 PRIMARY KEY(slot,generation));
CREATE TABLE aliases(alias TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,
 FOREIGN KEY(slot,generation) REFERENCES generations(slot,generation));
CREATE TABLE proofs(serial TEXT PRIMARY KEY,kind TEXT NOT NULL,context TEXT NOT NULL);
CREATE TABLE battles(battle TEXT PRIMARY KEY,slot TEXT NOT NULL,generation INTEGER NOT NULL,actor TEXT NOT NULL,started_tick INTEGER NOT NULL,
 FOREIGN KEY(slot,generation) REFERENCES generations(slot,generation));
"""
class RenewablePopulation:
    # Legacy 14-slot contract remains the default; explicitly reviewed
    # isolated subclasses select distinct scope, policy and namespace.
    _scope_type=Scope
    _policy_reader=staticmethod(candidate_policy)
    _policy_digest=POLICY_SHA
    _namespace=NAME
    _schema_version='renewable-v2'
    _schema_sql=_SCHEMA
    def __init__(self,directory,scope,policy_path,authority,*,fresh=False,review=None):
        require(type(fresh) is bool and type(scope) is self._scope_type and isinstance(authority,NativeAuthority),'bounded trusted scope')
        self.scope=scope;self.scope_fields=scope.fields();self.policy=self._policy_reader(policy_path);self.authority=authority
        self.base=Path(directory);require(self.base.is_absolute() and self.base.resolve(strict=True)==self.base,'canonical private namespace')
        before=self.base.stat();require(stat.S_ISDIR(before.st_mode) and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.geteuid(),'owner-only namespace')
        self.path=self.base/self._namespace
        action='FRESH_NAMESPACE' if fresh else 'REATTACH_NAMESPACE'
        ack=self._receipt(action,dict(slots=sorted(self.policy),candidateRates=self._policy_digest,namespace=self._namespace),review)
        if fresh:
            require(not any(self.base.iterdir()),'fresh namespace must not share pilot or old files')
            fd=os.open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600);os.close(fd)
        st=self.path.lstat();require(stat.S_ISREG(st.st_mode) and stat.S_IMODE(st.st_mode)==0o600 and st.st_uid==before.st_uid,'safe exact ledger file')
        self._lock=threading.RLock();self._file_identity=(st.st_dev,st.st_ino);self._parent_identity=(before.st_dev,before.st_ino);self._failed=False
        self.db=sqlite3.connect(self.path,timeout=5,isolation_level=None,check_same_thread=False)
        self.db.row_factory=sqlite3.Row
        try:
            self.db.execute('PRAGMA foreign_keys=ON');self.db.execute('PRAGMA journal_mode=DELETE');self.db.execute('PRAGMA synchronous=FULL')
            after=self.path.lstat();parent=self.base.stat()
            require((after.st_dev,after.st_ino)==(st.st_dev,st.st_ino) and (parent.st_dev,parent.st_ino)==(before.st_dev,before.st_ino),'namespace replaced')
            expected={**self.scope_fields,'schema':self._schema_version}
            if fresh:
                self.db.executescript(self._schema_sql)
                with self._tx() as tx:
                    tx.executemany('INSERT INTO namespace VALUES(?,?)',expected.items())
                    tx.execute('INSERT INTO clock VALUES(1,0)')
                    tx.executemany("INSERT INTO slots(slot,state) VALUES(?,'EMPTY')",[(x,) for x in self.policy])
                    self._spend(tx,ack,action)
                parentfd=os.open(self.base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
                try:os.fsync(parentfd)
                finally:os.close(parentfd)
            else:
                require(dict(self.db.execute('SELECT k,v FROM namespace'))==expected,'foreign/partial ledger')
                require({r[0] for r in self.db.execute('SELECT slot FROM slots')}==set(self.policy),'changed slot roster')
                with self._tx() as tx:self._spend(tx,ack,action)
        except BaseException:self.db.close();raise
    def close(self):
        with self._lock:self.db.close()
    def _receipt(self,kind,fields,opaque):
        expected=MappingProxyType(dict(fields));ctx=_digest([kind,self.scope_fields,dict(expected)])
        try:r=self.authority.review(kind,self.scope,expected,opaque)
        except Exception as e:raise Refused('native review refused') from e
        require(type(r) is Receipt and type(r.serial) is str and re.fullmatch('[0-9a-f]{64}',r.serial) is not None and r.context==ctx,'independent native receipt required')
        return r
    def _stable(self):
        require(not self._failed,'ledger namespace previously changed')
        try:
            f=self.path.lstat();d=self.base.stat()
            require(self.base.resolve(strict=True)==self.base and (f.st_dev,f.st_ino)==self._file_identity
                and (d.st_dev,d.st_ino)==self._parent_identity and stat.S_ISREG(f.st_mode)
                and stat.S_IMODE(f.st_mode)==0o600 and stat.S_IMODE(d.st_mode)==0o700
                and f.st_uid==d.st_uid==os.geteuid(),'ledger namespace replaced')
        except (OSError,Refused):self._failed=True;raise
    @contextmanager
    def _tx(self):
        with self._lock:
            self._stable();self.db.execute('BEGIN IMMEDIATE')
            try:
                yield self.db
                self._stable();self.db.execute('COMMIT')
            except BaseException:
                if self.db.in_transaction:self.db.execute('ROLLBACK')
                raise
            self._stable()
    @staticmethod
    def _spend(tx,r,kind):
        try:tx.execute('INSERT INTO proofs VALUES(?,?,?)',(r.serial,kind,r.context))
        except sqlite3.IntegrityError as e:raise Conflict('native proof already used') from e
    @staticmethod
    def _clock(tx,now):
        _tick(now);old=tx.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0]
        require(now>=old,'saved world clock regressed')
        tx.execute('UPDATE clock SET tick=? WHERE id=1',(now,))
    def _slot(self,tx,slot):
        require(slot in self.policy,'unknown/unreviewed habitat slot')
        return tx.execute('SELECT * FROM slots WHERE slot=?',(slot,)).fetchone()
    @staticmethod
    def _exact(r,generation,entity,pokemon):
        require(type(generation) is int and generation>0 and r['generation']==generation
            and r['entity']==_uuid(entity) and r['pokemon']==_uuid(pokemon),'stale or mismatched native generation')
    def _context(self,r,now,**extra):
        p=self.policy[r['slot']]
        return dict(slot=r['slot'],generation=r['generation'],entity=r['entity'],pokemon=r['pokemon'],now=now,
            family=p.family,species=p.species,realm=p.realm,level=p.level,region=p.region,witness=p.witness,**extra)
    def snapshot(self,slot):
        with self._lock:
            self._stable();r=self._slot(self.db,slot)
            return {k:r[k] for k in ('slot','generation','state','due','engage','engage_until')}
    def eligible(self,now,day):
        _tick(now)
        with self._lock:
            self._stable();require(now>=self.db.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0],'saved world clock regressed')
            return tuple(r['slot'] for r in self.db.execute("SELECT slot,due FROM slots WHERE state IN ('EMPTY','COOLDOWN') ORDER BY slot")
                if r['due']<=now and self.policy[r['slot']].allowed(day))
    def reserve_spawn(self,slot,entity,pokemon,now,day,planned,opaque,*,processing_now=None):
        e,p=_uuid(entity),_uuid(pokemon);_tick(now);_tick(planned)
        require(6<=planned-now<=24,'exact short native add preparation window')
        processing=self._receipt_processing(now,processing_now,eligible=True)
        require(processing<planned,'native prepare receipt arrived after selected add window')
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);spec=self.policy[slot]
            require(r['state'] in ('EMPTY','COOLDOWN') and now>=r['due'] and spec.allowed(day),'slot occupied, cooling or outside ecological time')
            generation=r['generation']+1;require(generation<MAX_TICK,'generation exhausted')
            fields=dict(slot=slot,generation=generation,entity=e,pokemon=p,now=now,day=day,planned=planned,
                        species=spec.species,realm=spec.realm,level=spec.level,region=spec.region,witness=spec.witness)
            # Must prove real authenticated nearby demand, actual empty safe bed,
            # loaded geometry, no active native creature, and no pilot alias.
            ack=self._receipt('SAFE_NATIVE_SPAWN_PREPARE',fields,opaque);self._spend(tx,ack,'SAFE_NATIVE_SPAWN_PREPARE')
            try:
                tx.execute("INSERT INTO generations(slot,generation,entity,pokemon,planned_tick,phase) VALUES(?,?,?,?,?,'PENDING')",(slot,generation,e,p,planned))
                tx.executemany('INSERT INTO aliases VALUES(?,?,?)',[(alias,slot,generation) for alias in sorted({e,p})])
            except sqlite3.IntegrityError as ex:raise Conflict('native UUID already used in any habitat/generation') from ex
            tx.execute("UPDATE slots SET generation=?,state='PENDING',entity=?,pokemon=?,spawn_tick=? WHERE slot=?",(generation,e,p,planned,slot))
            return generation
    def bind_spawn(self,slot,generation,entity,pokemon,now,native_tick,opaque,*,processing_now=None):
        _tick(native_tick)
        processing=self._receipt_processing(now,processing_now,eligible=now==native_tick)
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='PENDING' and native_tick==r['spawn_tick'] and native_tick<=now,'not exact selected native add')
            ack=self._receipt('EXACT_NATIVE_ADD_AND_LOAD',self._context(r,now,event_tick=native_tick),opaque)
            self._spend(tx,ack,'EXACT_NATIVE_ADD_AND_LOAD')
            tx.execute("UPDATE generations SET phase='BOUND',insert_serial=? WHERE slot=? AND generation=?",(ack.serial,slot,generation))
            tx.execute("UPDATE slots SET state='BOUND' WHERE slot=?",(slot,))
    def fence_pending(self,slot,generation,entity,pokemon,now,opaque):
        with self._tx() as tx:
            self._clock(tx,now);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='PENDING' and now>r['spawn_tick'],'no overdue pending attempt')
            ack=self._receipt('EXPIRED_NATIVE_ADD_UNCERTAINTY',self._context(r,now),opaque);self._spend(tx,ack,'EXPIRED_NATIVE_ADD_UNCERTAINTY')
            tx.execute("UPDATE slots SET state='FENCED' WHERE slot=?",(slot,))
            tx.execute("UPDATE generations SET phase='FENCED' WHERE slot=? AND generation=?",(slot,generation))
    def recover_restart(self,now,opaque):
        with self._tx() as tx:
            self._clock(tx,now)
            pending=tuple((r['slot'],r['generation']) for r in tx.execute("SELECT slot,generation FROM slots WHERE state='PENDING' ORDER BY slot"))
            ack=self._receipt('RETAINED_SERVER_RESTART',dict(now=now,pending=pending),opaque);self._spend(tx,ack,'RETAINED_SERVER_RESTART')
            tx.execute("UPDATE slots SET state='FENCED' WHERE state='PENDING'")
            tx.execute("UPDATE generations SET phase='FENCED' WHERE phase='PENDING'")
            return len(pending)
    def claim_engagement(self,slot,generation,entity,pokemon,actor,session,now,opaque,*,processing_now=None):
        a,s=_uuid(actor),_uuid(session);_tick(now+60)
        processing=self._receipt_processing(now,processing_now,eligible=True)
        require(processing<now+60,"native engagement receipt arrived after reservation window")
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(tx.execute('SELECT 1 FROM aliases WHERE alias=?',(a,)).fetchone() is None,'actor aliases a native specimen')
            require(r['state']=='BOUND' and r['engage'] is None and a not in (r['entity'],r['pokemon']),'active creature already contested')
            ack=self._receipt('FIRST_NATIVE_ENGAGEMENT',self._context(r,now,actor=a,session=s),opaque);self._spend(tx,ack,'FIRST_NATIVE_ENGAGEMENT')
            try:tx.execute("UPDATE slots SET engage='RESERVED',actor=?,session=?,engage_until=? WHERE slot=?",(a,s,now+60,slot))
            except sqlite3.IntegrityError as e:raise Conflict('native actor/session already engages another population slot') from e
    @staticmethod
    def _receipt_processing(observed,processing,*,eligible):
        # Native callback observation remains inside the authenticated receipt.
        # Only separately verified native PvW callback paths may deliver later.
        # The global ledger uses current processing time; unaffected slots cannot
        # regress it. Per-generation reservation/battle identity and event clocks
        # are still checked transactionally against actual durable rows.
        _tick(observed)
        if processing is None:return observed
        _tick(processing)
        require(eligible and processing>=observed,'unreviewed delayed native receipt or future observation')
        return processing
    def _receipt_clock(self,tx,observed,processing,explicit):
        # The callback only authenticates observed, not a caller-selected future
        # clock. Delayed processing may use an already durable world watermark,
        # never move the world clock past the latest authenticated observation.
        if explicit:
            current=tx.execute('SELECT tick FROM clock WHERE id=1').fetchone()[0]
            require(processing==max(observed,current),'processing time must equal authenticated durable watermark')
        self._clock(tx,processing)
    def begin_battle(self,slot,generation,entity,pokemon,actor,session,battle,now,native_tick,opaque,*,processing_now=None):
        a,s,b=_uuid(actor),_uuid(session),_uuid(battle);_tick(native_tick)
        processing=self._receipt_processing(now,processing_now,eligible=now==native_tick)
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='BOUND' and r['engage']=='RESERVED' and r['actor']==a and r['session']==s
                and native_tick<=now and native_tick<r['engage_until'] and native_tick>=r['engage_until']-60 and b not in (a,r['entity'],r['pokemon']),'wrong or expired native reservation')
            require(tx.execute('SELECT 1 FROM aliases WHERE alias=?',(b,)).fetchone() is None,'battle aliases a native specimen')
            ack=self._receipt('ACTUAL_NATIVE_BATTLE_ACCEPTED',self._context(r,now,actor=a,session=s,battle=b,event_tick=native_tick),opaque);self._spend(tx,ack,'ACTUAL_NATIVE_BATTLE_ACCEPTED')
            try:tx.execute('INSERT INTO battles VALUES(?,?,?,?,?)',(b,slot,generation,a,native_tick))
            except sqlite3.IntegrityError as e:raise Conflict('battle identity already used') from e
            tx.execute("UPDATE slots SET engage='BATTLE',battle=?,engage_until=NULL WHERE slot=?",(b,slot))
    def release_engagement(self,slot,generation,entity,pokemon,actor,session,now,reason,opaque,*,event_tick=None,processing_now=None):
        a,s=_uuid(actor),_uuid(session)
        require(reason in ('EXPIRED_IDLE','DISCONNECTED_IDLE','NATIVE_BATTLE_ABORT_SURVIVED','NATIVE_BATTLE_ENDED_SURVIVED'),'not a nonterminal native release')
        processing=self._receipt_processing(now,processing_now,eligible=reason.startswith('NATIVE_BATTLE_') or reason=='EXPIRED_IDLE')
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='BOUND' and r['actor']==a and r['session']==s,'wrong engagement owner')
            if reason in ('EXPIRED_IDLE','DISCONNECTED_IDLE'):
                require(r['engage']=='RESERVED' and (reason!='EXPIRED_IDLE' or now>=r['engage_until']),'cannot treat live battle/disconnect as terminal')
            else:
                require(r['engage']=='BATTLE','no actual native battle to close')
                _tick(event_tick)
                begin=tx.execute('SELECT started_tick FROM battles WHERE battle=? AND slot=? AND generation=?',(r['battle'],slot,generation)).fetchone()
                require(begin is not None and begin[0]<=event_tick<now<=event_tick+40,'actual native end and subsequent bounded alive/idle readback required')
            fields=self._context(r,now,actor=a,session=s,battle=r['battle'],reason=reason)
            if reason.startswith('NATIVE_BATTLE_'):fields['event_tick']=event_tick
            ack=self._receipt('NATIVE_ORIGINAL_STILL_ALIVE_IDLE',fields,opaque)
            self._spend(tx,ack,'NATIVE_ORIGINAL_STILL_ALIVE_IDLE')
            tx.execute('UPDATE slots SET engage=NULL,actor=NULL,session=NULL,battle=NULL,engage_until=NULL WHERE slot=?',(slot,))
    def record_terminal(self,slot,generation,entity,pokemon,now,event_tick,reason,opaque,*,actor=None,session=None,battle=None,processing_now=None):
        require(reason in ('NATIVE_PVW_DEFEAT','NATIVE_DIRECT_DEFEAT','NATIVE_CAPTURE','NATIVE_STOCK_DESPAWN'),'unload/restart/timeouts are not native terminal events')
        _tick(event_tick)
        a,s,b=(_uuid(x) if x is not None else None for x in (actor,session,battle))
        processing=self._receipt_processing(now,processing_now,eligible=reason=='NATIVE_PVW_DEFEAT' and now==event_tick)
        with self._tx() as tx:
            self._receipt_clock(tx,now,processing,processing_now is not None);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='BOUND' and r['spawn_tick']<=event_tick<=now,'not active native original')
            if reason=='NATIVE_STOCK_DESPAWN':require(r['engage'] is None and a is None and s is None and b is None,'cannot despawn contested original')
            else:
                require(a and s and a==r['actor'] and s==r['session'],'terminal belongs to exact engaged native actor')
                if reason=='NATIVE_PVW_DEFEAT':
                    require(r['engage']=='BATTLE' and b==r['battle'] and b is not None,'wrong native battle terminal')
                    begin=tx.execute('SELECT started_tick FROM battles WHERE battle=? AND slot=? AND generation=?',(b,slot,generation)).fetchone()
                    require(begin is not None and event_tick>=begin[0],'terminal predates exact native battle start')
                elif reason=='NATIVE_DIRECT_DEFEAT':require(r['engage']=='RESERVED' and b is None and r['engage_until']-60<=event_tick<r['engage_until'],'wrong direct native terminal')
                else:require(r['engage'] in ('RESERVED','BATTLE') and b==r['battle'] and (r['engage']=='BATTLE' or r['engage_until']-60<=event_tick<r['engage_until']),'wrong capture engagement')
            fields=self._context(r,now,event_tick=event_tick,reason=reason,actor=a,session=s,battle=b)
            ack=self._receipt('EXACT_NATIVE_TERMINAL',fields,opaque)
            self._spend(tx,ack,'EXACT_NATIVE_TERMINAL')
            # Immutable terminal owner/battle/payload survives later cooldown and next generation.
            result=tx.execute("UPDATE generations SET phase='TERMINAL',terminal_serial=?,terminal_kind=?,terminal_tick=?,terminal_actor=?,terminal_session=?,terminal_battle=?,terminal_context=? WHERE slot=? AND generation=? AND phase='BOUND' AND terminal_serial IS NULL",
                (ack.serial,reason,event_tick,a,s,b,json.dumps(fields,sort_keys=True,separators=(',',':')),slot,generation))
            require(result.rowcount==1,'terminal generation already recorded')
            tx.execute("UPDATE slots SET state='TERMINAL',terminal_kind=?,terminal_tick=?,terminal_serial=? WHERE slot=?",(reason,event_tick,ack.serial,slot))
    def confirm_saved_absence(self,slot,generation,entity,pokemon,now,saved_tick,opaque):
        _tick(saved_tick)
        with self._tx() as tx:
            self._clock(tx,now);r=self._slot(tx,slot);self._exact(r,generation,entity,pokemon)
            require(r['state']=='TERMINAL' and r['terminal_tick']<saved_tick<=now,'actual later native save acknowledgement required')
            # Native host must verify actual saved-world UUID absence AND, for capture,
            # the same owned Party/PC record survived persistence. Unload is not absence.
            ack=self._receipt('NATIVE_TERMINAL_SAVE_ABSENCE',self._context(r,now,saved_tick=saved_tick,reason=r['terminal_kind'],terminal_serial=r['terminal_serial']),opaque)
            self._spend(tx,ack,'NATIVE_TERMINAL_SAVE_ABSENCE')
            due=now+self.policy[slot].delay(self.scope,generation);_tick(due)
            tx.execute("UPDATE generations SET phase='RETIRED',retire_serial=?,retire_saved_tick=?,retired_tick=? WHERE slot=? AND generation=?",(ack.serial,saved_tick,now,slot,generation))
            tx.execute("""UPDATE slots SET state='COOLDOWN',due=?,entity=NULL,pokemon=NULL,spawn_tick=NULL,
                engage=NULL,actor=NULL,session=NULL,battle=NULL,engage_until=NULL,terminal_kind=NULL,terminal_tick=NULL,terminal_serial=NULL WHERE slot=?""",(due,slot))
            return due
