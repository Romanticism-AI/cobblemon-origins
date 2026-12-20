"""Unregistered journal for exact Shore Cook debit and recovery. Not an inventory writer."""
from contextlib import contextmanager
from dataclasses import dataclass
import os
from pathlib import Path
import sqlite3
from typing import Protocol
from uuid import UUID, uuid4

SCOPE='origins:shore_cook/meltwater_cake/q1'
PITH='minecraft:wheat:not_custom_model_data:origins_seed/river_pith:1'
CAKE='minecraft:bread:423245:origins_craft/meltwater_cake:1'
SCHEMA='origins-shore-cook-recovery/1'


class Refused(ValueError):
    pass


def need(ok,why):
    if not ok:
        raise Refused(why)


def uuid(v):
    if type(v) is not str:
        return False
    try:
        parsed=UUID(v)
    except ValueError:
        return False
    return str(parsed)==v and parsed.int!=0


def revision(v):
    return type(v) is int and 0<=v<2**63


@dataclass(frozen=True)
class Intent:
    order:str
    owner:str
    world:str
    session:str
    slot:int
    before:int


@dataclass(frozen=True)
class Dispatch:
    order:str
    owner:str
    world:str
    session:str
    slot:int
    token:str
    paid_revision:int
    inventory_before:int


@dataclass(frozen=True)
class Debit:
    intent:Intent
    scope:str
    item:str
    took:int
    after:int
    closed:bool


@dataclass(frozen=True)
class Decision:
    dispatch:Dispatch
    scope:str
    item:str
    after:int
    # 'inserted' = exact durable one-item native result.
    # 'absent' = durable native denial PLUS producer fence; no future insert for this token.
    outcome:str
    amount:int
    closed:bool


class NativeEvidence(Protocol):
    # Only a trusted native host may implement these. No implementation is registered.
    def debit(self,intent:Intent)->Debit|None: ...
    def delivery(self,request:Dispatch)->Decision|None: ...
    def vacancy(self,owner:str,world:str,session:str,slot:int,revision:int)->bool: ...


class Journal:
    def __init__(self,path:Path,world:str,*,create=False):
        need(uuid(world),'exact world UUID required')
        self.world=world
        path=path.resolve()
        if create:
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            os.close(fd)
        self.db=sqlite3.connect(path.as_uri()+'?mode=rw',uri=True,timeout=5,isolation_level=None)
        try:
            self.db.execute('PRAGMA journal_mode=DELETE')
            self.db.execute('PRAGMA synchronous=EXTRA')
            if create:
                with self.tx():
                    self.db.execute('CREATE TABLE metadata (schema TEXT NOT NULL, world TEXT NOT NULL)')
                    self.db.execute('INSERT INTO metadata VALUES (?,?)',(SCHEMA,world))
                    self.db.execute("""CREATE TABLE orders (
                        order_id TEXT PRIMARY KEY, owner TEXT NOT NULL, session TEXT NOT NULL,
                        slot INTEGER NOT NULL, before INTEGER NOT NULL, state TEXT NOT NULL,
                        paid INTEGER, expired_before INTEGER,
                        CHECK(state IN ('intent','paid','ambiguous','settled','partial','empty')))""")
                    self.db.execute("""CREATE UNIQUE INDEX one_unresolved_scope ON orders(owner)
                        WHERE state NOT IN ('settled','empty')""")
                    self.db.execute("""CREATE TABLE grants (
                        token TEXT PRIMARY KEY, order_id TEXT NOT NULL, session TEXT NOT NULL,
                        slot INTEGER NOT NULL, before INTEGER NOT NULL, outcome TEXT NOT NULL,
                        after INTEGER, CHECK(outcome IN ('unknown','absent','inserted')))""")
                    self.db.execute("""CREATE UNIQUE INDEX one_unresolved_grant ON grants(order_id)
                        WHERE outcome='unknown'""")
                fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
                try:os.fsync(fd)
                finally:os.close(fd)
            need(self.db.execute('SELECT schema, world FROM metadata').fetchall()==[(SCHEMA,world)],
                 'wrong world or journal schema')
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

    def begin(self,intent:Intent):
        need(type(intent) is Intent and all(map(uuid,(intent.order,intent.owner,intent.world,intent.session)))
             and intent.world==self.world and type(intent.slot) is int and 0<=intent.slot<36
             and revision(intent.before),'invalid native order')
        with self.tx():
            need(self.db.execute('SELECT 1 FROM orders WHERE order_id=? OR (owner=? AND state NOT IN (\'settled\',\'empty\'))',
                 (intent.order,intent.owner)).fetchone() is None,'duplicate or unsettled order')
            high=self.db.execute('SELECT MAX(expired_before) FROM orders WHERE owner=?',
                                 (intent.owner,)).fetchone()[0]
            need(high is None or intent.before>=high,'stale inventory revision')
            self.db.execute('INSERT INTO orders VALUES (?,?,?,?,?,?,NULL,NULL)',
                 (intent.order,intent.owner,intent.session,intent.slot,intent.before,'intent'))

    def order(self,order):
        r=self.db.execute('SELECT owner,session,slot,before,state,paid,expired_before FROM orders WHERE order_id=?',
                          (order,)).fetchone()
        need(r is not None,'unknown order')
        owner,session,slot,before,state,paid,fence=r
        return Intent(order,owner,self.world,session,slot,before),state,paid,fence

    def observe_debit(self,order,host:NativeEvidence):
        with self.tx():
            intent,state,_,_=self.order(order)
            need(state=='intent','debit already closed')
            d=host.debit(intent)
            need(type(d) is Debit and d.intent==intent and d.scope==SCOPE and d.item==PITH
                 and type(d.took) is int and 0<=d.took<=2 and d.closed is True and revision(d.after)
                 and (d.after>intent.before if d.took else d.after>=intent.before),
                 'independent final exact native debit required')
            state=['empty','partial','paid'][d.took]
            self.db.execute('UPDATE orders SET state=?,paid=?,expired_before=? WHERE order_id=?',
                            (state,d.after if state=='paid' else None,d.after,order))
            return state

    def dispatch(self,order,session,slot,before,host:NativeEvidence):
        with self.tx():
            intent,state,paid,fence=self.order(order)
            need(state=='paid' and uuid(session) and type(slot) is int and 0<=slot<36
                 and revision(before) and before>=paid and (fence is None or before>=fence)
                 and host.vacancy(intent.owner,intent.world,session,slot,before) is True,
                 'unsettled, stale or non-vacant delivery')
            token=str(uuid4())
            self.db.execute('INSERT INTO grants VALUES (?,?,?,?,?,\'unknown\',NULL)',
                            (token,order,session,slot,before))
            self.db.execute('UPDATE orders SET state=\'ambiguous\' WHERE order_id=?',(order,))
            result=Dispatch(order,intent.owner,intent.world,session,slot,token,paid,before)
        return result

    def observe_delivery(self,order,host:NativeEvidence):
        with self.tx():
            intent,state,paid,_=self.order(order)
            need(state=='ambiguous','no unresolved native delivery')
            r=self.db.execute('SELECT token,session,slot,before FROM grants WHERE order_id=? AND outcome=\'unknown\'',
                              (order,)).fetchone()
            need(r is not None,'missing native delivery')
            token,session,slot,before=r
            req=Dispatch(order,intent.owner,intent.world,session,slot,token,paid,before)
            d=host.delivery(req)
            need(type(d) is Decision and d.dispatch==req and d.scope==SCOPE and d.item==CAKE
                 and d.closed is True and type(d.amount) is int and revision(d.after)
                 and ((d.outcome=='inserted' and d.amount==1 and d.after>before)
                      or (d.outcome=='absent' and d.amount==0 and d.after>=before)),
                 'expected exact durable native delivery or fenced no-output decision')
            self.db.execute('UPDATE grants SET outcome=?,after=? WHERE token=?',(d.outcome,d.after,token))
            state='settled' if d.outcome=='inserted' else 'paid'
            self.db.execute('UPDATE orders SET state=?,expired_before=? WHERE order_id=?',(state,d.after,order))
            return state
