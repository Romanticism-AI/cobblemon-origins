"""Distinct corrected-core durable owner exclusion. No legacy Stage33 envelope or DB can authorize these writes."""
from dataclasses import dataclass,asdict
from hashlib import sha256
from hmac import digest,compare_digest
from pathlib import Path
from contextlib import contextmanager
from uuid import UUID
import json,os,sqlite3

PITH="444eb0882d4cecdc530683e21b6fa2f9c0197656843b7486747e33aa2e78d3df"
WOODLAND="cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65"
GEOMETRY={PITH:"cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1",WOODLAND:"60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba"}
PACKSET="ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390"
SCHEMA="origins/corrected-owner-fence/1"
DOMAIN=(SCHEMA+"\0").encode()
LANES=frozenset(("GEAR","GEAR_CRAFT","DROP","XP","TALENT","CAPTURE_STOCK","WORKSHOP","HARVEST","FIELD_USE","TITLE_TRANSFER","CAPTURE_BARTER","BOND","DUNGEON_REWARD","COOK","TOOL_ISSUE","ALCHEMY","FOOD_HARVEST","ALCHEMY_USE","FISHING","ORIGIN","FROSTIRON_TOOL","FROSTIRON_HARVEST","FROSTIRON_FORGE","STARTER_REPAIR_CRAFT","TOOL_REPAIR_CRAFT","TOOL_REPAIR_USE","FROSTIRON_BRACE","SIGNATURE_CRAFT"))
PAIR_LANES=frozenset(("TITLE_TRANSFER","CAPTURE_BARTER"))
MAX=2**63-1
class Refused(ValueError):pass
def need(v,m):
    if not v:raise Refused(m)
def uid(v):
    try:return type(v) is str and str(UUID(v))==v and UUID(v).int!=0
    except (ValueError,TypeError):return False
def sh(v):return type(v) is str and len(v)==64 and set(v)<=set("0123456789abcdef") and v!="0"*64
def tick(v):return type(v) is int and 0<=v<=MAX
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")

@dataclass(frozen=True)
class Plan:
    stage:str;geometry:str;packset:str;world:str;deployment:str;owner:str;session:str;nonce:str;lane:str;revision:int;observed:int;expires:int;intent:str
    def valid(self):
        ids=(self.world,self.deployment,self.owner,self.session,self.nonce)
        return self.stage in GEOMETRY and self.geometry==GEOMETRY[self.stage] and self.packset==PACKSET and all(map(uid,ids)) and len(set(ids))==5 and self.lane in LANES and tick(self.revision) and self.revision>0 and tick(self.observed) and tick(self.expires) and self.observed<=self.expires<=self.observed+80 and sh(self.intent)
    def body(self):return dict(schema=SCHEMA,**asdict(self))

@dataclass(frozen=True)
class Settlement:
    plan:Plan;receipt:str;native_file:str;settled_tick:int
    def valid(self):return type(self.plan) is Plan and self.plan.valid() and sh(self.receipt) and sh(self.native_file) and tick(self.settled_tick) and self.settled_tick>=self.plan.observed
    def body(self):return dict(plan=self.plan.body(),receipt=self.receipt,nativeFile=self.native_file,settledTick=self.settled_tick)

@dataclass(frozen=True)
class Permit:
    payload:bytes;tag:bytes

class CorrectedOwnerFenceJournal:
    """One SQLite lock for each owner, irrespective of inventory writer. No auto-release after dispatch."""
    def __init__(self,path:Path,world:str,deployment:str,stage:str,geometry:str,packset:str,keys:dict[str,bytes],coordinator:bytes,host):
        need(type(path) is Path or isinstance(path,Path),"private path required")
        need(stage in GEOMETRY and geometry==GEOMETRY[stage] and packset==PACKSET and not path.is_symlink() and uid(world) and uid(deployment) and world!=deployment and host is not None,"invalid shared owner scope")
        need(type(keys) is dict and set(keys)==LANES and all(type(k) is bytes and len(k)==32 and any(k) for k in keys.values()),"independent keys per lane")
        need(type(coordinator) is bytes and len(coordinator)==32 and any(coordinator) and len(set(keys.values())|{coordinator})==len(keys)+1,"coordinator key must be distinct")
        self.world,self.deployment,self.stage,self.geometry,self.packset,self.keys,self._coordinator,self.host=world,deployment,stage,geometry,packset,dict(keys),coordinator,host
        self.db=sqlite3.connect(path,isolation_level=None)
        try:
            self.db.execute("PRAGMA synchronous=EXTRA")
            with self.txn():
                self.db.execute("CREATE TABLE IF NOT EXISTS meta(schema TEXT,world TEXT,deployment TEXT,stage TEXT,geometry TEXT,packset TEXT)")
                rows=self.db.execute("SELECT * FROM meta").fetchall()
                expected=(SCHEMA,world,deployment,stage,geometry,packset)
                if not rows:self.db.execute("INSERT INTO meta VALUES(?,?,?,?,?,?)",expected)
                else:need(rows==[expected],"wrong durable owner fence scope")
                self.db.execute("""CREATE TABLE IF NOT EXISTS owner_head(owner TEXT PRIMARY KEY,revision INTEGER NOT NULL,tick INTEGER NOT NULL)""")
                self.db.execute("""CREATE TABLE IF NOT EXISTS owner_operation(
                    nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,lane TEXT NOT NULL,revision INTEGER NOT NULL,plan BLOB NOT NULL,
                    state TEXT NOT NULL CHECK(state IN ('reserved','started','quarantined','settled','expired')),
                    started INTEGER,receipt BLOB,tag BLOB,receipt_sha TEXT UNIQUE)""")
                self.db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS owner_single_open ON owner_operation(owner)
                    WHERE state IN ('reserved','started','quarantined')""")
                # New independently checked read-only runtime cache authority.
                # Existing unsigned historical rows cannot be silently blessed.
                self.db.execute("""CREATE TABLE IF NOT EXISTS owner_cache_state(
                    nonce TEXT PRIMARY KEY,state TEXT NOT NULL,row_sha TEXT NOT NULL,tag BLOB NOT NULL)""")
                self.db.execute("""CREATE TABLE IF NOT EXISTS owner_cache_open_head(
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1),roster BLOB NOT NULL,tag BLOB NOT NULL)""")
                # Fresh empty/open-free journal only. Do not bless unsigned
                # active history or recreate a missing head with known rows.
                head=self.db.execute("SELECT 1 FROM owner_cache_open_head").fetchone()
                if head is None and not self.db.execute("SELECT 1 FROM owner_operation WHERE state IN ('reserved','started','quarantined')").fetchone() and not self.db.execute("SELECT 1 FROM owner_cache_state").fetchone():
                    self._cache_head_write()
                self.db.execute("""CREATE TABLE IF NOT EXISTS owner_death_hold(
                    nonce TEXT PRIMARY KEY,owner TEXT NOT NULL,session TEXT NOT NULL,revision INTEGER NOT NULL,observed INTEGER NOT NULL,
                    phase TEXT NOT NULL CHECK(phase IN ('held','quarantined','settled')),
                    start BLOB NOT NULL,start_tag BLOB NOT NULL,start_sha TEXT UNIQUE NOT NULL,
                    receipt BLOB,receipt_tag BLOB,receipt_sha TEXT UNIQUE,native_file TEXT UNIQUE,committed_tick INTEGER)""")
                self.db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS owner_death_single_open ON owner_death_hold(owner)
                    WHERE phase IN ('held','quarantined')""")
                self.db.execute("CREATE TABLE IF NOT EXISTS owner_death_cache_head(singleton INTEGER PRIMARY KEY CHECK(singleton=1),roster BLOB NOT NULL,tag BLOB NOT NULL)")
                # A fresh empty death journal can establish a signed complete
                # roster. Existing unsigned history cannot be auto-adopted.
                if not self.db.execute("SELECT 1 FROM owner_death_cache_head").fetchone() and not self.db.execute("SELECT 1 FROM owner_death_hold").fetchone():
                    self._death_cache_write()

            fd=os.open(path.parent.resolve(),os.O_RDONLY|os.O_DIRECTORY)
            try:os.fsync(fd)
            finally:os.close(fd)
        except BaseException:self.db.close();raise
    def close(self):self.db.close()
    @contextmanager
    def txn(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:yield;self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:self.db.execute("ROLLBACK")
            raise
    def _scope(self,p):
        need(type(p) is Plan and p.valid() and (p.world,p.deployment,p.stage,p.geometry,p.packset)==(self.world,self.deployment,self.stage,self.geometry,self.packset),"wrong exact owner operation")
    def _auth(self,p,tag):
        self._scope(p)
        need(type(tag) is bytes and len(tag)==32 and compare_digest(tag,digest(self.keys[p.lane],DOMAIN+b"PLAN\0"+canonical(p.body()),"sha256")),"unverified lane intent")
    def _row(self,p):
        self._scope(p)
        row=self.db.execute("SELECT plan,state,started,receipt,tag FROM owner_operation WHERE nonce=?",(p.nonce,)).fetchone()
        need(row is not None and row[0]==canonical(p.body()),"unrecognized or changed owner operation")
        return row
    def _cache_row(self,p):
        row=self.db.execute("SELECT nonce,owner,lane,revision,plan,state,started,receipt,tag,receipt_sha FROM owner_operation WHERE nonce=?",(p.nonce,)).fetchone()
        need(row is not None and row[:5]==(p.nonce,p.owner,p.lane,p.revision,canonical(p.body())),"changed cache source row")
        data=canonical([v.hex() if type(v) is bytes else v for v in row])
        return row[5],sha256(data).hexdigest()
    def _cache_roster(self):
        rows=self.db.execute("SELECT nonce,state,row_sha FROM owner_cache_state WHERE state IN ('reserved','started','quarantined') ORDER BY nonce").fetchall()
        return canonical(rows)
    def _cache_head_write(self):
        roster=self._cache_roster()
        tag=digest(self._coordinator,DOMAIN+b"CACHE-OPEN-HEAD\0"+roster,"sha256")
        self.db.execute("INSERT INTO owner_cache_open_head VALUES(1,?,?) ON CONFLICT(singleton) DO UPDATE SET roster=excluded.roster,tag=excluded.tag",(roster,tag))
    def _cache_head_verify(self):
        old=self.db.execute("SELECT roster,tag FROM owner_cache_open_head WHERE singleton=1").fetchone()
        roster=self._cache_roster()
        tag=digest(self._coordinator,DOMAIN+b"CACHE-OPEN-HEAD\0"+roster,"sha256")
        need(old is not None and old[0]==roster and type(old[1]) is bytes and compare_digest(old[1],tag),"missing/changed open owner roster head")
    def _cache_write(self,p):
        state,identity=self._cache_row(p)
        tag=digest(self._coordinator,DOMAIN+b"CACHE-STATE\0"+canonical([p.nonce,state,identity]),"sha256")
        self.db.execute("INSERT INTO owner_cache_state VALUES(?,?,?,?) ON CONFLICT(nonce) DO UPDATE SET state=excluded.state,row_sha=excluded.row_sha,tag=excluded.tag",(p.nonce,state,identity,tag))
        self._cache_head_write()
    def _cache_verify(self,p):
        self._cache_head_verify()
        state,identity=self._cache_row(p)
        row=self.db.execute("SELECT state,row_sha,tag FROM owner_cache_state WHERE nonce=?",(p.nonce,)).fetchone()
        tag=digest(self._coordinator,DOMAIN+b"CACHE-STATE\0"+canonical([p.nonce,state,identity]),"sha256")
        need(row is not None and row[:2]==(state,identity) and type(row[2]) is bytes and compare_digest(row[2],tag),"missing/changed independently recorded owner cache state")
    def _fresh(self,p,now):
        need(tick(now) and p.observed<=now<=p.expires,"unstarted intent expired")
        a=self.host.current_authenticated(p,now);need(a is True and self.host.current_authenticated(p,now) is True,"native owner/session not current")
    def _permit(self,p,phase,now,receipt=None):
        body=dict(plan=p.body(),phase=phase,tick=now)
        if receipt is not None:body["receipt"]=receipt
        payload=canonical(body)
        return Permit(payload,digest(self._coordinator,DOMAIN+b"PERMIT\0"+payload,"sha256"))
    def _death_roster(self):
        rows=self.db.execute("SELECT nonce,owner,session,revision,observed,phase,start,start_tag,start_sha,receipt,receipt_tag,receipt_sha,native_file,committed_tick FROM owner_death_hold ORDER BY nonce LIMIT 100001").fetchall()
        need(len(rows)<=100000,"death journal high-water bound")
        roster=[]
        for nonce,owner,session,revision,observed,phase,start,start_tag,start_sha,receipt,receipt_tag,receipt_sha,native_file,committed in rows:
            need(all(map(uid,(nonce,owner,session))) and len({nonce,owner,session,self.world,self.deployment})==5 and tick(revision) and tick(observed) and phase in ('held','quarantined','settled') and type(start)is bytes and 0<len(start)<=32768 and type(start_tag)is bytes and len(start_tag)==32 and sh(start_sha) and sha256(start).hexdigest()==start_sha,"changed death source")
            if phase=='settled':
                need(type(receipt)is bytes and 0<len(receipt)<=32768 and type(receipt_tag)is bytes and len(receipt_tag)==32 and sh(receipt_sha) and sha256(receipt).hexdigest()==receipt_sha and sh(native_file) and tick(committed) and committed>=observed,"changed death receipt")
            else:need(all(x is None for x in (receipt,receipt_tag,receipt_sha,native_file,committed)),"unexpected open death receipt")
            roster.append([nonce,owner,session,revision,observed,phase,start_sha,start_tag.hex(),receipt_sha,receipt_tag.hex() if receipt_tag else None,native_file,committed])
        return canonical(roster)
    def _death_cache_write(self):
        roster=self._death_roster();tag=digest(self._coordinator,DOMAIN+b"DEATH-COMPLETE-HEAD\0"+roster,"sha256")
        self.db.execute("INSERT INTO owner_death_cache_head VALUES(1,?,?) ON CONFLICT(singleton) DO UPDATE SET roster=excluded.roster,tag=excluded.tag",(roster,tag))
    def _death_cache_verify(self):
        old=self.db.execute("SELECT roster,tag FROM owner_death_cache_head WHERE singleton=1").fetchone()
        roster=self._death_roster();tag=digest(self._coordinator,DOMAIN+b"DEATH-COMPLETE-HEAD\0"+roster,"sha256")
        need(old is not None and old[0]==roster and type(old[1])is bytes and compare_digest(old[1],tag),"missing/changed complete death custody roster")
    def death_held(self,owner):
        need(uid(owner),"invalid death hold owner")
        self._death_cache_verify()
        return self.db.execute("SELECT 1 FROM owner_death_hold WHERE owner=? AND phase IN ('held','quarantined')",(owner,)).fetchone() is not None
    def _reserve(self,p,now):
        self._cache_head_verify()
        self._fresh(p,now)
        need(not self.death_held(p.owner),"unresolved native death custody")
        need(self.db.execute("SELECT 1 FROM owner_operation WHERE nonce=?",(p.nonce,)).fetchone() is None and self.db.execute("SELECT 1 FROM owner_death_hold WHERE nonce=?",(p.nonce,)).fetchone() is None,"nonce already consumed")
        need(self.db.execute("SELECT 1 FROM owner_operation WHERE owner=? AND state IN ('reserved','started','quarantined')",(p.owner,)).fetchone() is None,"another owner writer is unresolved")
        old=self.db.execute("SELECT revision,tick FROM owner_head WHERE owner=?",(p.owner,)).fetchone()
        if old is None:
            need(p.revision==1,"first shared owner revision must be one");self.db.execute("INSERT INTO owner_head VALUES(?,0,0)",(p.owner,))
        else:need(old[0]<MAX and p.revision==old[0]+1 and p.observed>=old[1],"old owner revision or saved tick")
        self.db.execute("INSERT INTO owner_operation VALUES(?,?,?,?,?,'reserved',NULL,NULL,NULL,NULL)",(p.nonce,p.owner,p.lane,p.revision,canonical(p.body())))
        self._cache_write(p)
        return self._permit(p,"RESERVED",now)
    def reserve(self,p,tag,now):
        self._auth(p,tag);need(p.lane not in PAIR_LANES,"two-owner operation requires paired lock")
        with self.txn():return self._reserve(p,now)
    def _pair(self,a,b):
        self._scope(a);self._scope(b)
        need(a.lane==b.lane and a.lane in PAIR_LANES and a.intent==b.intent and a.observed==b.observed and a.expires==b.expires and
            len({a.owner,b.owner,a.session,b.session,a.nonce,b.nonce})==6,"wrong independent pair lock scope")
    def reserve_pair(self,a,at,b,bt,now):
        self._auth(a,at);self._auth(b,bt);self._pair(a,b)
        with self.txn():return self._reserve(a,now),self._reserve(b,now)
    def _start(self,p,now):
        need(self._row(p)[1]=="reserved","owner operation already dispatched")
        self._cache_verify(p)
        self._fresh(p,now)
        need(self.host.exclusive_native_freeze(p,now) is True and self.host.exclusive_native_freeze(p,now) is True,"native freeze is not installed")
        self.db.execute("UPDATE owner_operation SET state='started',started=? WHERE nonce=?",(now,p.nonce))
        self._cache_write(p)
        return self._permit(p,"STARTED",now)
    def start(self,p,tag,now):
        self._auth(p,tag);need(p.lane not in PAIR_LANES,"two-owner operation requires paired start")
        with self.txn():return self._start(p,now)
    def start_pair(self,a,at,b,bt,now):
        self._auth(a,at);self._auth(b,bt);self._pair(a,b)
        with self.txn():return self._start(a,now),self._start(b,now)
    def quarantine(self,p):
        with self.txn():
            st=self._row(p)[1];need(st in ("started","quarantined"),"no dispatched owner operation")
            self._cache_verify(p)
            self.db.execute("UPDATE owner_operation SET state='quarantined' WHERE nonce=?",(p.nonce,))
            self._cache_write(p)
    def _expire(self,p,now):
        row=self._row(p)
        if row[1]!="reserved" or not tick(now) or now<=p.expires:return False
        need(self.host.no_native_dispatch(p) is True and self.host.no_native_dispatch(p) is True,"unstarted state not independently proved")
        self._cache_verify(p)
        self.db.execute("UPDATE owner_operation SET state='expired' WHERE nonce=?",(p.nonce,))
        self._cache_write(p)
        return True
    def expire(self,p,now):
        self._scope(p);need(p.lane not in PAIR_LANES,"paired expiry required")
        with self.txn():return self._expire(p,now)
    def expire_pair(self,a,b,now):
        self._pair(a,b)
        with self.txn():
            if self._row(a)[1]!="reserved" or self._row(b)[1]!="reserved" or not tick(now) or now<=a.expires:return False
            need(self._expire(a,now) and self._expire(b,now),"partial paired expiry refused")
        return True
    def _settlement(self,s,tag):
        need(type(s) is Settlement and s.valid(),"invalid settlement")
        p=s.plan;self._scope(p);raw=canonical(s.body())
        need(type(tag) is bytes and len(tag)==32 and compare_digest(tag,digest(self.keys[p.lane],DOMAIN+b"SETTLE\0"+raw,"sha256")),"unverified lane settlement")
        return raw
    def _settle(self,s,tag,raw):
        p=s.plan;row=self._row(p)
        self._cache_verify(p)
        if row[1]=="settled":
            need(row[3:]==(raw,tag),"different repeated settlement");return "replay"
        need(row[1] in ("started","quarantined") and tick(row[2]) and s.settled_tick>=row[2],"not exact dispatched native generation")
        need(self.host.independently_durable_lane_commit(s) is True and self.host.independently_durable_lane_commit(s) is True,"lane journal has not durably committed")
        old=self.db.execute("SELECT revision,tick FROM owner_head WHERE owner=?",(p.owner,)).fetchone()
        need(old is not None and old[0]+1==p.revision and old[1]<=s.settled_tick,"wrong owner revision")
        need(self.db.execute("SELECT 1 FROM owner_operation WHERE receipt_sha=?",(s.receipt,)).fetchone() is None,"native receipt already used")
        self.db.execute("UPDATE owner_operation SET state='settled',receipt=?,tag=?,receipt_sha=? WHERE nonce=?",(raw,tag,s.receipt,p.nonce))
        self._cache_write(p)
        self.db.execute("UPDATE owner_head SET revision=?,tick=? WHERE owner=?",(p.revision,s.settled_tick,p.owner))
        return "settled"
    def settle(self,s,tag):
        raw=self._settlement(s,tag);need(s.plan.lane not in PAIR_LANES,"paired release required")
        with self.txn():return self._settle(s,tag,raw)
    def settle_pair(self,a,at,b,bt):
        ar=self._settlement(a,at);br=self._settlement(b,bt);self._pair(a.plan,b.plan)
        need(a.receipt!=b.receipt and a.native_file!=b.native_file and a.settled_tick==b.settled_tick,"distinct sides of one exact joint save required")
        with self.txn():
            need(self.host.independent_joint_native_commit(a,b) is True and self.host.independent_joint_native_commit(a,b) is True,"joint native save not proved")
            x=self._settle(a,at,ar);y=self._settle(b,bt,br)
            need(x==y,"partial paired settlement cannot release either owner")
            return x
    def release_permit(self,p):
        self._scope(p)
        row=self._row(p)
        if row[1]=="settled":
            need(type(row[3]) is bytes and type(row[4]) is bytes and compare_digest(row[4],digest(self.keys[p.lane],DOMAIN+b"SETTLE\0"+row[3],"sha256")),"stored settlement authentication changed")
            receipt=json.loads(row[3])
            need(type(receipt) is dict and set(receipt)=={"plan","receipt","nativeFile","settledTick"} and receipt["plan"]==p.body() and
                canonical(receipt)==row[3] and sh(receipt["receipt"]) and sh(receipt["nativeFile"]) and tick(receipt["settledTick"]),"invalid durable release")
            return self._permit(p,"SETTLED",receipt["settledTick"],receipt["receipt"])
        if row[1]=="expired":
            # Only an independently verified pre-dispatch reservation may expire.
            return self._permit(p,"EXPIRED",p.expires)
        return None
    def recovery_permit(self,p):
        self._scope(p);row=self._row(p)
        if row[1]=="reserved":return self._permit(p,"RESERVED",p.observed)
        if row[1] in ("started","quarantined"):
            need(tick(row[2]) and p.observed<=row[2]<=p.expires,"changed durable start tick")
            return self._permit(p,"STARTED",row[2])
        return None
    def outstanding(self,owner):
        need(uid(owner),"invalid owner")
        row=self.db.execute("SELECT plan,state,started FROM owner_operation WHERE owner=? AND state IN ('reserved','started','quarantined')",(owner,)).fetchone()
        if not row:return None
        body=json.loads(row[0]);need(body.pop("schema")==SCHEMA and body.get("stage")==self.stage and body.get("geometry")==self.geometry and body.get("packset")==self.packset,"wrong recovered scope")
        p=Plan(**body);self._scope(p);need(canonical(p.body())==row[0],"changed owner operation")
        return p,row[1],row[2]

def open_native_owner_fence(path):raise PermissionError("no reviewed corrected runtime and shared owner coordinator")
