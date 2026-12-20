"""OFF Lockbank Miner and paid pick policy. No registered host or inventory writer."""
from contextlib import contextmanager
from dataclasses import dataclass
import os
from pathlib import Path
import sqlite3
from typing import Protocol
from uuid import UUID, uuid4

SCHEMA='origins/lockbank-miner-authority/1'
GEOMETRY='dc8ccb543626136507ac9403d214562c9cf941ead43c07bb33d749327827d818'
REALM=2
MIN_LEVEL=3
CURVE=(0,1,3,6,10,15,21,28,36,45)
COURT=(672,79,290)
FACE=(1397,66,318)
STANCE=(1398,67,318)
SEAM='lockbank_seam'
PRACTICAL='origins:lockbank_supervised_practical'
HARVEST='origins:lockbank_harvest'
RECIPE='origins_workshop:lockbank_prospector_pick/q1'
PICK='origins_tool.zapdos/lockbank_prospector_pick/t1'
FIBER='minecraft:string/423231/origins_realm_harvest:realm2/gather1/q1'
WRAP='minecraft:paper/423241/origins_craft:stormfern_wrap/q1'
# Purchase from the tool bench's stocked blanks; this isn't a recipe made out of string.
PAY=((FIBER,2),(WRAP,1))
# Exact Q1 wrap reserve is stricter than the repair lane's graded selection.
KEEP=((WRAP,1),)


class Refused(ValueError):pass


def need(ok,why):
    if not ok:raise Refused(why)


def uuid(v):
    try:return type(v) is str and str(UUID(v))==v and UUID(v).int!=0
    except ValueError:return False


def integer(v,min_=0,max_=2**63-1):return type(v) is int and min_<=v<=max_


@dataclass(frozen=True)
class Profile:
    owner:str
    session:str
    world:str
    game_tick:int
    authenticated:bool
    dimension:str
    realm:int                  # canonical owz_realm
    home:int                   # canonical owpa_home
    entry_safe:int             # canonical owz_entry_safe
    level:int                  # canonical owzp_lv, not obsolete owzc_level
    survey_xp:int              # canonical owzp_xp
    avatar_class:int
    adventure:bool
    grounded:bool
    living:bool
    position:tuple
    survey_receipt:bool        # host reads earned owdsc.reedglass_sluice; not a client assertion


@dataclass(frozen=True)
class Stage:
    world:str
    game_tick:int
    geometry:str
    job:str
    installed_native_stage:int
    marker_count:int
    marker:str
    marker_scope:str
    blocks:tuple


@dataclass(frozen=True)
class Tool:
    identity:str
    owner:str
    serial:str
    realm:int
    tier:int
    model:int|None
    carrier:str
    hand:str
    condition:int


@dataclass(frozen=True)
class Hit:
    owner:str
    session:str
    world:str
    tool_serial:str
    marker:str
    nonce:str
    tick:int
    position:tuple
    grounded:bool
    native_attested:bool


@dataclass(frozen=True)
class Order:
    order:str
    owner:str
    session:str
    world:str
    serial:str
    before:int
    slot:int
    # Paid provider attests stock/capacity after hidden edits; it never trusts these numbers from a client.
    stock:tuple


@dataclass(frozen=True)
class PurchaseReceipt:
    order:Order
    recipe:str
    paid:tuple
    after:int
    reserve:tuple
    tool:Tool
    inventory_atomic:bool


class Authority(Protocol):
    # No producer is included. Security boundary is an authenticated native server
    # with durable exact inventory-debit and custody evidence and read-only snapshots.
    def current_profile(self,owner:str)->Profile|None: ...
    def current_stage(self,world:str)->Stage|None: ...
    def current_hand(self,owner:str)->Tool|None: ...
    def supervised_hits(self,owner:str)->tuple|None: ...
    def inspect_purchase(self,owner:str,session:str,slot:int,before:int)->tuple|None: ...
    def receipt(self,order:Order)->PurchaseReceipt|None: ...


FACE_BLOCKS=((FACE,'minecraft:clay'),((1398,66,318),'minecraft:andesite'),
             (STANCE,'minecraft:air'),((1398,68,318),'minecraft:air'),((1397,67,318),'minecraft:air'))


def steady(get,key):
    a,b=get(key),get(key)
    need(a is not None and a==b,'native evidence unavailable or changed')
    return a


def profile(host,owner,where):
    p=steady(host.current_profile,owner)
    need(type(p) is Profile and all(map(uuid,(p.owner,p.session,p.world))) and p.owner==owner
         and p.authenticated is True and p.dimension=='minecraft:overworld'
         and type(p.realm) is int and p.realm==REALM and type(p.home) is int and p.home==REALM
         and type(p.entry_safe) is int and p.entry_safe<=0
         and integer(p.game_tick) and integer(p.level,MIN_LEVEL,10)
         and integer(p.survey_xp,0,CURVE[-1])
         and p.level==sum(p.survey_xp>=x for x in CURVE)
         and integer(p.avatar_class,1,5) and p.survey_receipt is True
         and p.adventure is True and p.grounded is True and p.living is True
         and type(p.position) is tuple and p.position==where,
         'exact earned Zapdos route, class and physical stance required')
    return p


def tool(t,owner,serial,*,held=False):
    return type(t) is Tool and (t.identity,t.owner,t.serial,t.model,t.carrier)==(
         PICK,owner,serial,None,'minecraft:wooden_pickaxe') and all(map(uuid,(owner,serial))) \
         and type(t.realm) is int and t.realm==REALM and type(t.tier) is int and t.tier==1 \
         and integer(t.condition,1,12) and (t.hand=='mainhand' if held else t.hand=='inventory')


class Journal:
    def __init__(self,path:Path,world:str,*,create=False):
        need(uuid(world),'exact world required')
        self.world=world
        path=path.resolve()
        if create:
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600);os.close(fd)
        self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,timeout=5,isolation_level=None)
        try:
            self.db.execute('PRAGMA journal_mode=DELETE')
            self.db.execute('PRAGMA synchronous=EXTRA')
            if create:
                with self.tx():
                    self.db.execute('CREATE TABLE metadata (schema TEXT NOT NULL, world TEXT NOT NULL)')
                    self.db.execute('INSERT INTO metadata VALUES (?,?)',(SCHEMA,world))
                    self.db.execute("""CREATE TABLE purchases (
                      owner TEXT PRIMARY KEY, nonce TEXT NOT NULL UNIQUE, session TEXT NOT NULL,
                      serial TEXT NOT NULL UNIQUE, before INTEGER NOT NULL, slot INTEGER NOT NULL,
                      fibers INTEGER NOT NULL, wraps INTEGER NOT NULL, after INTEGER)""")
                    self.db.execute("""CREATE TABLE assessments (
                      owner TEXT PRIMARY KEY, serial TEXT NOT NULL UNIQUE, marker TEXT NOT NULL,
                      first TEXT NOT NULL UNIQUE, second TEXT NOT NULL UNIQUE, third TEXT NOT NULL UNIQUE,
                      completed INTEGER NOT NULL)""")
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
                try:os.fsync(fd)
                finally:os.close(fd)
            need(self.db.execute('SELECT schema,world FROM metadata').fetchall()==[(SCHEMA,world)],
                 'exact authority journal identity required')
        except BaseException:
            self.db.close()
            raise

    def close(self):self.db.close()

    @contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    def order(self,owner):
        r=self.db.execute('SELECT nonce,session,serial,before,slot,fibers,wraps,after FROM purchases WHERE owner=?',
                          (owner,)).fetchone()
        need(r is not None,'no paid purchase order')
        nonce,session,serial,before,slot,f,w,after=r
        return Order(nonce,owner,session,self.world,serial,before,slot,((FIBER,f),(WRAP,w))),after

    def begin_purchase(self,host,owner,nonce,before,slot):
        need(uuid(owner) and uuid(nonce) and integer(before) and integer(slot,0,35),'invalid purchase request')
        with self.tx():
            need(self.db.execute('SELECT 1 FROM purchases WHERE owner=? OR nonce=?',(owner,nonce)).fetchone()
                 is None,'prior or unresolved purchase; no replay')
            p=profile(host,owner,COURT)
            need(p.world==self.world,'wrong native world')
            args=(owner,p.session,slot,before)
            stock=host.inspect_purchase(*args)
            need(stock is not None and stock==host.inspect_purchase(*args) and type(stock) is tuple
                 and len(stock)==2 and all(type(v) is tuple and len(v)==2 for v in stock)
                 and tuple(v[0] for v in stock)==(FIBER,WRAP) and all(integer(v[1],0,2304) for v in stock)
                 and (stock[0][1]>=2 and stock[1][1]>=2),'need authenticated vacant slot and exact repair-safe Q1 stock')
            result=Order(nonce,owner,p.session,self.world,str(uuid4()),before,slot,stock)
            self.db.execute('INSERT INTO purchases VALUES (?,?,?,?,?,?,?,?,NULL)',
                           (owner,nonce,p.session,result.serial,before,slot,stock[0][1],stock[1][1]))
        return result

    def observe_purchase(self,host,owner):
        with self.tx():
            order,after=self.order(owner)
            need(after is None,'purchase already durably consumed')
            r=steady(host.receipt,order)
            need(type(r) is PurchaseReceipt and r.order==order and r.recipe==RECIPE and r.paid==PAY
                 and integer(r.after,order.before+1) and r.inventory_atomic is True
                 and r.reserve==((WRAP,order.stock[1][1]-1),)
                 and tool(r.tool,owner,order.serial) and r.tool.condition==12,
                 'exact final native debit, repair reserve and uniquely issued tool required')
            self.db.execute('UPDATE purchases SET after=? WHERE owner=?',(r.after,owner))
        return order.serial

    def observe_workface(self,host,owner,scope):
        p=profile(host,owner,STANCE)
        need(p.world==self.world,'wrong native world')
        stage=steady(host.current_stage,p.world)
        need(type(stage) is Stage and (stage.world,stage.game_tick,stage.geometry,stage.job)==
             (p.world,p.game_tick,GEOMETRY,SEAM) and type(stage.installed_native_stage) is int
             and stage.installed_native_stage==2 and type(stage.marker_count) is int and stage.marker_count==1
             and uuid(stage.marker) and stage.marker_scope==scope and stage.blocks==FACE_BLOCKS,'current exact signed Lockbank stage is not ready')
        order,after=self.order(owner)
        need(after is not None,'no durable paid pick custody')
        t=steady(host.current_hand,owner)
        need(tool(t,owner,order.serial,held=True),'not the account-owned issued Lockbank Miner pick')
        need(profile(host,owner,STANCE)==p,'native actor/session changed during read')
        return p,stage,t

    def certify(self,host,owner):
        """Issue source-level Tier I evidence only after three real supervised cadence hits."""
        with self.tx():
            p,stage,t=self.observe_workface(host,owner,PRACTICAL)
            hits=steady(host.supervised_hits,owner)
            need(type(hits) is tuple and len(hits)==3 and all(type(h) is Hit
                and (h.owner,h.session,h.world,h.tool_serial,h.marker,h.position)==
                    (owner,p.session,p.world,t.serial,stage.marker,STANCE)
                and h.grounded is True and h.native_attested is True
                and uuid(h.nonce) and integer(h.tick) for h in hits)
                and len({h.nonce for h in hits})==3 and hits[-1].tick==p.game_tick
                and all(8<=q.tick-r.tick<=14 for r,q in zip(hits,hits[1:])),
                'exact three-tap supervised Miner assessment with two on-time intervals required')
            need(self.db.execute('SELECT 1 FROM assessments WHERE owner=? OR serial=?',
                 (owner,t.serial)).fetchone() is None,'assessment already certified')
            for hit in hits:
                need(self.db.execute('SELECT 1 FROM assessments WHERE first=? OR second=? OR third=?',
                    (hit.nonce,hit.nonce,hit.nonce)).fetchone() is None,'supervised attack receipt already spent')
            self.db.execute('INSERT INTO assessments VALUES (?,?,?,?,?,?,?)',(owner,t.serial,stage.marker,
                *(h.nonce for h in hits),p.game_tick))
        return hits[-1].nonce

    def qualifies(self,host,owner):
        p,stage,t=self.observe_workface(host,owner,HARVEST)
        r=self.db.execute('SELECT serial,third,completed FROM assessments WHERE owner=?',(owner,)).fetchone()
        need(r is not None and r[0]==t.serial and uuid(r[1]) and integer(r[2],0,p.game_tick),
             'no separately earned native Miner practical')
        return p.game_tick,t.serial,r[1]
