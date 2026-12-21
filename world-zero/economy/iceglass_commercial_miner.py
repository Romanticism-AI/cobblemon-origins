"""OFF durable authority for earned Articuno Tier-II issue and Iceglass stock.

This module authorizes/observes exact native atomic inventory receipts; it
does not create a host, mutate an inventory, or register a server callback.
Legacy or supervised tool/material identity never qualifies.
"""
from contextlib import contextmanager
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile
from dataclasses import asdict, dataclass, replace
import json
import os
from pathlib import Path
import sqlite3
from typing import Protocol
from uuid import UUID, uuid4

SCHEMA = 'origins/iceglass-commercial-miner/2'
GEOMETRY = 'b24e016d37e6d3836f200a092e0f5d2453464c45a4ba98ed507d6542d9acdeb8'
CURRENT_GEOMETRY = '02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
SHELF_GEOMETRY = '31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
SHELF_REGION = '5d2fa29c0a167d52b5617491651d0a53cb4dd46735222b2d695fbd4c95192e2c'
CURRENT_SCHEMA = 'origins/iceglass-commercial-miner/2/physical-shelf-31db'
REGION = '70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9'
BENCH = (-1677, 117, -1654)
FACE = (-1694, 86, -1967)
STANCE = (-1693, 84, -1967)
PICK = 'origins_forge:articuno/moraine_pick/t2'
SHELF = 'origins_private_forge_shelf:attempt/verified_work'
CURVE = (0, 1, 3, 6, 10, 15, 21, 28, 36, 45)
MAX_USES, STRIKE_COST, RENEW, LEASE = 18, 3, 800, 100
# Existing commercial grade tags, disjoint from origins_forge_training.
MATERIALS = tuple(
    f'minecraft:{carrier}/{model}/origins_forge:realm1/{kind}:1b/quality:{q}'
    for kind, carrier, model in (('ore','raw_iron',423213),('ingot','iron_ingot',423214))
    for q in (1,2,3)
)
ORE, INGOT = MATERIALS[:3], MATERIALS[3:]

class Refused(ValueError): pass

def need(ok, message):
    if not ok: raise Refused(message)

def integer(v, low=0, high=2**63-1): return type(v) is int and low <= v <= high

def uid(v):
    try: return type(v) is str and str(UUID(v)) == v and UUID(v).int != 0
    except (ValueError, TypeError): return False

def stable(read, *args):
    first = read(*args)
    need(first is not None and first == read(*args), 'native witness unavailable or changed')
    return first

@dataclass(frozen=True)
class Profile:
    player: str
    session: str
    world: str
    tick: int
    position: tuple
    realm: int
    home: int
    level: int
    xp: int
    class_id: int
    service: int
    expedition_step: int
    profile_id: int
    work_receipts: tuple # ordered west/lee/upper owned native shelf receipts
    authenticated: bool
    adventure: bool
    grounded: bool
    living: bool
    dimension: str = 'minecraft:overworld'

@dataclass(frozen=True)
class Site:
    world: str
    tick: int
    geometry: str
    region: str
    face: tuple
    stance: tuple
    face_block: str
    marker: str
    marker_count: int
    loaded: bool
    clear_footing: bool
    bench_verified: bool

@dataclass(frozen=True)
class Tool:
    identity: str
    owner: str
    serial: str
    realm: int
    tier: int
    model: int
    carrier: str
    uses: int
    hand: str

@dataclass(frozen=True)
class Inventory:
    owner: str
    session: str
    world: str
    tick: int
    revision: int
    stock: tuple # exactly six canonical commercial material counts
    free_slots: tuple
    tool: Tool | None

@dataclass(frozen=True)
class Hit:
    nonce: str
    player: str
    session: str
    world: str
    tick: int
    marker: str
    serial: str
    position: tuple
    native: bool
    direct: bool

@dataclass(frozen=True)
class Order:
    nonce: str
    owner: str
    session: str
    world: str
    tick: int
    profile_id: int
    action: str
    serial: str
    revision: int
    before: tuple
    after: tuple
    old_uses: int
    new_uses: int
    slot: int | None
    marker: str | None

@dataclass(frozen=True)
class Receipt:
    order: Order
    revision: int
    stock: tuple
    tool: Tool
    slot: int | None
    atomic: bool

class Authority(Protocol):
    # Trusted host must implement durable authoritative inventory/mailbox
    # mutation and receipt, not return data supplied by a player's packet.
    def profile(self, owner: str) -> Profile | None: ...
    def site(self, world: str) -> Site | None: ...
    def inventory(self, owner: str) -> Inventory | None: ...
    def receipt(self, order: Order) -> Receipt | None: ...

def profile(host, owner, where):
    p = stable(host.profile, owner)
    need(type(p) is Profile and p.player == owner and all(map(uid,(p.player,p.session,p.world)))
         and integer(p.tick) and p.position == where and integer(p.realm,1,1) and integer(p.home,1,1)
         and integer(p.level,6,10) and integer(p.xp,15,45)
         and p.level == sum(p.xp >= x for x in CURVE)
         and integer(p.class_id,1,5) and integer(p.service,4,4) and integer(p.expedition_step,3,7)
         and integer(p.profile_id,1) and p.work_receipts == (p.profile_id,)*3 and all(integer(n,1) for n in p.work_receipts)
         and all(v is True for v in (p.authenticated,p.adventure,p.grounded,p.living))
         and p.dimension == 'minecraft:overworld', 'earned Level 6 Articuno shelf work and exact living stance required')
    return p

def verify_current_geometry(raw):
    need(type(raw) is bytes and sha256(raw).hexdigest()==CURRENT_GEOMETRY,"exact independently reviewed 02c stage required")
    with ZipFile(BytesIO(raw)) as z:
        need(sha256(z.read("region/r.-4.-4.mca")).hexdigest()==REGION,"signed commercial region changed")
    return CURRENT_GEOMETRY

def verify_shelf_geometry(raw):
    need(type(raw) is bytes and sha256(raw).hexdigest()==SHELF_GEOMETRY,"exact physical qualification shelf required; 02c incomplete")
    with ZipFile(BytesIO(raw)) as z:
        need(sha256(z.read("region/r.-4.-4.mca")).hexdigest()==SHELF_REGION,"signed physical shelf region changed")
    return SHELF_GEOMETRY

def site(host,p,where,geometry=GEOMETRY):
    need(geometry in (GEOMETRY,SHELF_GEOMETRY),"unreviewed or incomplete commercial geometry")
    region=REGION if geometry==GEOMETRY else SHELF_REGION
    s = stable(host.site,p.world)
    need(type(s) is Site and (s.world,s.tick)==(p.world,p.tick)
         and (s.geometry,s.region,s.face,s.stance,s.face_block)==(geometry,region,FACE,STANCE,'minecraft:terracotta')
         and s.loaded is True and s.clear_footing is True
         and ((where == BENCH and s.bench_verified is True)
              or (where == STANCE and uid(s.marker) and integer(s.marker_count,1,1))),
         'exact loaded native Iceglass stage or verified Hangingwater bench required')
    return s

def tool(t,owner,serial,uses,hand):
    return type(t) is Tool and (t.identity,t.owner,t.serial,t.realm,t.tier,t.model,t.carrier,t.uses,t.hand)==(
      PICK,owner,serial,1,2,423215,'minecraft:stone_pickaxe',uses,hand) and uid(serial) and integer(uses,0,MAX_USES)

def inventory(host,p):
    i = stable(host.inventory,p.player)
    need(type(i) is Inventory and (i.owner,i.session,i.world,i.tick)==(p.player,p.session,p.world,p.tick)
         and integer(i.revision) and type(i.stock) is tuple and len(i.stock)==6
         and all(integer(n,0,2304) for n in i.stock)
         and type(i.free_slots) is tuple and all(integer(n,0,35) for n in i.free_slots)
         and len(set(i.free_slots))==len(i.free_slots)
         and sum(i.stock)<=64*(36-len(i.free_slots)), 'exact inventory revision required')
    return i

def payload(order):
    return json.dumps(asdict(order),sort_keys=True,separators=(',',':'))

def decode(raw):
    d=json.loads(raw)
    for key in ('before','after'):d[key]=tuple(d[key])
    return Order(**d)

class Journal:
    """A write-ahead reservation: unknown native outcome blocks replay/reissue."""
    def __init__(self,path,world,*,create=False,current_geometry=None):
        need(uid(world),'exact world required')
        self.world=world
        self.geometry=GEOMETRY if current_geometry is None else verify_shelf_geometry(current_geometry)
        self.schema=SCHEMA if current_geometry is None else CURRENT_SCHEMA
        path=Path(path).absolute()
        need(not path.is_symlink(),'no journal symlink')
        if create:
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            os.close(fd)
        need(path.is_file() and path.stat().st_nlink==1,'exact private journal file')
        self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=5)
        try:
            self.db.execute('PRAGMA journal_mode=DELETE')
            self.db.execute('PRAGMA synchronous=EXTRA')
            if create:
                with self.tx():
                    self.db.execute('CREATE TABLE meta (schema TEXT,world TEXT,last_tick INTEGER)')
                    self.db.execute('INSERT INTO meta VALUES (?,?,0)',(self.schema,world))
                    self.db.execute('CREATE TABLE tools (owner TEXT PRIMARY KEY, serial TEXT NOT NULL UNIQUE, uses INTEGER NOT NULL, profile_id INTEGER NOT NULL)')
                    self.db.execute('CREATE TABLE orders (nonce TEXT PRIMARY KEY,owner TEXT,action TEXT,payload TEXT,settled INTEGER NOT NULL DEFAULT 0)')
                    self.db.execute('CREATE UNIQUE INDEX one_pending ON orders(owner) WHERE settled=0')
                    self.db.execute('CREATE UNIQUE INDEX one_harvest ON orders(action) WHERE settled=0 AND action="harvest"')
                    self.db.execute('CREATE TABLE hits (nonce TEXT PRIMARY KEY)')
                    self.db.execute('CREATE TABLE native_plans (nonce TEXT PRIMARY KEY, payload TEXT NOT NULL, started INTEGER NOT NULL DEFAULT 0 CHECK(started IN (0,1)))')
                    if self.schema==CURRENT_SCHEMA:self.db.execute('CREATE TABLE current_native_receipts (nonce TEXT PRIMARY KEY, payload TEXT NOT NULL)')
                    self.db.execute('CREATE TABLE node (id INTEGER PRIMARY KEY CHECK(id=1), due INTEGER NOT NULL, owner TEXT,session TEXT,serial TEXT,marker TEXT,hits INTEGER,last INTEGER,grade INTEGER)')
                    self.db.execute('INSERT INTO node VALUES (1,0,NULL,NULL,NULL,NULL,0,0,1)')
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
                try:os.fsync(fd)
                finally:os.close(fd)
            need(self.db.execute('SELECT schema,world FROM meta').fetchall()==[(self.schema,world)],'wrong journal schema/world')
        except BaseException:
            self.db.close()
            raise

    @contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def close(self):self.db.close()
    def monotonic(self,p):
        need(p.world==self.world and self.db.execute('SELECT last_tick FROM meta').fetchone()[0]<=p.tick,'foreign world or backward clock')
        self.db.execute('UPDATE meta SET last_tick=?',(p.tick,))
    def pending(self,owner):
        row=self.db.execute('SELECT payload FROM orders WHERE owner=? AND settled=0',(owner,)).fetchone()
        return decode(row[0]) if row else None
    def ensure_free(self,owner):
        need(self.pending(owner) is None,'unresolved native order; no replay')
    def owned(self,owner,profile_id):
        row=self.db.execute('SELECT serial,uses FROM tools WHERE owner=? AND profile_id=?',(owner,profile_id)).fetchone()
        need(row is not None,'no independently observed earned commercial tool')
        return row
    def insert(self,o):
        need(self.db.execute('SELECT 1 FROM orders WHERE nonce=?',(o.nonce,)).fetchone() is None,'replayed order')
        need(o.action=='harvest' or self.db.execute('SELECT 1 FROM hits WHERE nonce=?',(o.nonce,)).fetchone() is None,'replayed cross-operation nonce')
        self.db.execute('INSERT INTO orders(nonce,owner,action,payload) VALUES(?,?,?,?)',(o.nonce,o.owner,o.action,payload(o)))
        return o
    def issue(self,host,owner,nonce,slot,*,expected_profile=None):
        need(uid(nonce) and integer(slot,0,35),'bad issue request')
        with self.tx():
            self.ensure_free(owner)
            need(self.db.execute('SELECT 1 FROM tools WHERE owner=?',(owner,)).fetchone() is None,'already earned tool; no replacement mint')
            p=profile(host,owner,BENCH)
            need(expected_profile is None or p==expected_profile,"native callback profile changed before reservation")
            self.monotonic(p);site(host,p,BENCH,self.geometry)
            i=inventory(host,p)
            need(slot in i.free_slots and i.tool is None,'empty delivery slot and no existing commercial item required')
            # Reward for exact witnessed field assessment; no training Ore/Ingot debit.
            return self.insert(Order(nonce,owner,p.session,p.world,p.tick,p.profile_id,'issue',str(uuid4()),i.revision,i.stock,i.stock,0,MAX_USES,slot,None))

    def strike(self,host,hit:Hit,*,expected_profile=None):
        need(type(hit) is Hit and uid(hit.nonce) and hit.native is True and hit.direct is True,'not an accepted native strike')
        with self.tx():
            self.ensure_free(hit.player)
            p=profile(host,hit.player,STANCE)
            need(expected_profile is None or p==expected_profile,"native callback profile changed before reservation")
            self.monotonic(p)
            s=site(host,p,STANCE,self.geometry);i=inventory(host,p);serial,uses=self.owned(p.player,p.profile_id)
            need((hit.player,hit.session,hit.world,hit.marker,hit.serial,hit.position)==
                 (p.player,p.session,p.world,s.marker,serial,STANCE) and
                 integer(hit.tick,max(0,p.tick-1),p.tick),'native strike scope mismatch')
            # Interaction NBT can be observed on the next world tick; all
            # cadence and resource availability still use the original native
            # callback's timestamp, not observer poll jitter.
            need(tool(i.tool,p.player,serial,uses,'mainhand') and uses>=STRIKE_COST,'hold the worn-account commercial pick with three uses')
            need(self.db.execute('SELECT 1 FROM hits WHERE nonce=?',(hit.nonce,)).fetchone() is None and
                 self.db.execute('SELECT 1 FROM orders WHERE nonce=?',(hit.nonce,)).fetchone() is None,'replayed hit or order nonce')
            need(self.db.execute('SELECT 1 FROM orders WHERE action="harvest" AND settled=0').fetchone() is None,'previous delivery unresolved')
            due,holder,session,active_serial,marker,count,last,grade=self.db.execute('SELECT due,owner,session,serial,marker,hits,last,grade FROM node').fetchone()
            need(hit.tick>=due,'shared face regrowing')
            if holder is not None and hit.tick-last>=LEASE:
                holder,session,active_serial,marker,count,last,grade=None,None,None,None,0,0,1
            if holder is not None:
                need((holder,session,active_serial,marker)==(p.player,p.session,serial,s.marker),'another native actor/session holds face')
                need(hit.tick-last>=6,'premature strike')
            else:
                holder,session,active_serial,marker=p.player,p.session,serial,s.marker
            if count and 8<=hit.tick-last<=14:grade+=1
            count+=1
            need(count<=3 and integer(grade,1,3),'invalid strike state')
            self.db.execute('INSERT INTO hits VALUES(?)',(hit.nonce,))
            if count<3:
                self.db.execute('UPDATE node SET owner=?,session=?,serial=?,marker=?,hits=?,last=?,grade=? WHERE id=1',(holder,session,active_serial,marker,count,hit.tick,grade))
                return None
            need(i.free_slots,'clear one exact main inventory slot before final strike')
            stock=list(i.stock);stock[grade-1]+=1
            need(stock[grade-1]<=2304,'commercial stock exceeds native capacity')
            return self.insert(Order(hit.nonce,p.player,p.session,p.world,p.tick,p.profile_id,'harvest',serial,i.revision,i.stock,tuple(stock),uses,uses-STRIKE_COST,min(i.free_slots),s.marker))

    def forge(self,host,owner,nonce,action,grade,*,expected_profile=None):
        need(uid(nonce) and action in ('smelt','repair','recovery') and integer(grade,1,3),'invalid forge request')
        with self.tx():
            self.ensure_free(owner);p=profile(host,owner,BENCH)
            need(expected_profile is None or p==expected_profile,"native callback profile changed before reservation")
            self.monotonic(p);site(host,p,BENCH,self.geometry)
            i=inventory(host,p);serial,uses=self.owned(owner,p.profile_id)
            need(tool(i.tool,owner,serial,uses,'mainhand'),'authentic worn commercial pick required')
            stock=list(i.stock);new_uses=uses;slot=None
            if action=='smelt':
                need(stock[grade-1]>=2 and i.free_slots,'two same-grade Ore and a clear output slot required')
                stock[grade-1]-=2;stock[grade+2]+=1;slot=min(i.free_slots)
            elif action=='repair':
                need(uses<MAX_USES and stock[grade+2]>=1,'matching ingot and worn tool required')
                stock[grade+2]-=1;new_uses=min(MAX_USES,uses+6+grade*2)
            else:
                need(grade==1 and uses<3 and sum(stock[:3])>=2 and i.free_slots,'mixed recovery only below three uses')
                take=2
                for k in range(3):
                    n=min(take,stock[k]);stock[k]-=n;take-=n
                stock[3]+=1;slot=min(i.free_slots)
            return self.insert(Order(nonce,owner,p.session,p.world,p.tick,p.profile_id,action,serial,i.revision,i.stock,tuple(stock),uses,new_uses,slot,None))

    def settle(self,host,owner,*,native_proof=None):
        # No re-issuing on reconnect. Only a separately recorded exact atomic
        # receipt may settle a previously reserved operation across restart.
        with self.tx():
            o=self.pending(owner);need(o is not None,'no unresolved order')
            r=stable(host.receipt,o)
            expected_hand='inventory' if o.action=='issue' else 'mainhand'
            need(type(r) is Receipt and r.order==o and r.atomic is True and integer(r.revision,o.revision+1,o.revision+1)
                 and r.stock==o.after and r.slot==o.slot and (tool(r.tool,owner,o.serial,o.new_uses,expected_hand)
                     or o.action=='issue' and tool(r.tool,owner,o.serial,o.new_uses,'mainhand')),
                 'native receipt is not the exact conservation/condition commit')
            if self.schema==CURRENT_SCHEMA:
                # Current stage never settles direct legacy Receipt-only calls.
                # Revalidate the exact durable pre-started native plan and
                # stage-qualified saved readback within the settlement tx.
                from iceglass_native_commit import SavedCommit,decode as decode_plan
                from iceglass_slot_plan import verify_observed,hv
                row=self.db.execute('SELECT payload,started FROM native_plans WHERE nonce=?',(o.nonce,)).fetchone()
                need(row is not None and row[1]==1,'current commercial order lacks durable STARTED')
                p=decode_plan(row[0],o);proof=native_proof
                need(type(proof) is SavedCommit and proof.order==o and proof.geometry==self.geometry and proof.native_same_file_receipt is True and proof.durable_readback is True and hv(proof.player_save_sha256) and proof.before_sha256==p.before_sha256 and proof.after_sha256==p.after_sha256 and verify_observed(p,proof.after),'exact current physical native same-file proof required')
                self.db.execute('INSERT INTO current_native_receipts VALUES (?,?)',(o.nonce,json.dumps(asdict(proof),sort_keys=True,separators=(',',':'))))
            if o.action=='issue':
                self.db.execute('INSERT INTO tools VALUES (?,?,?,?)',(owner,o.serial,o.new_uses,o.profile_id))
            else:
                need(self.owned(owner,o.profile_id)==(o.serial,o.old_uses),'tool head changed before settle')
                self.db.execute('UPDATE tools SET uses=? WHERE owner=?',(o.new_uses,owner))
            if o.action=='harvest':
                self.db.execute('UPDATE node SET due=?,owner=NULL,session=NULL,serial=NULL,marker=NULL,hits=0,last=0,grade=1 WHERE id=1',(o.tick+RENEW,))
            self.db.execute('UPDATE orders SET settled=1 WHERE nonce=?',(o.nonce,))
            return o

    def current_receipt(self,nonce):
        need(self.schema==CURRENT_SCHEMA and uid(nonce),'exact current receipt store required')
        with self.tx():
            row=self.db.execute('SELECT r.payload,o.payload,n.payload,n.started FROM current_native_receipts r JOIN orders o ON r.nonce=o.nonce JOIN native_plans n ON n.nonce=o.nonce WHERE r.nonce=? AND o.settled=1',(nonce,)).fetchone()
            need(row is not None and row[3]==1,'current commercial durable receipt absent')
            from iceglass_native_commit import decode as decode_plan,decode_saved
            from iceglass_slot_plan import verify_observed,hv
            order=decode(row[1]);plan=decode_plan(row[2],order);proof=decode_saved(row[0],order)
            need(proof.geometry==self.geometry and proof.native_same_file_receipt is True and proof.durable_readback is True and hv(proof.player_save_sha256) and proof.before_sha256==plan.before_sha256 and proof.after_sha256==plan.after_sha256 and verify_observed(plan,proof.after),'stored current commercial native proof changed')
            return row[0]
