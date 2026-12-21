"""Read-only join of Iceglass mailbox with independent authenticated callbacks."""
from dataclasses import dataclass
import math
from typing import Protocol
from uuid import UUID, uuid5

from iceglass_commercial_miner import Authority, Journal, Hit, Order, STANCE, BENCH,     stable, need, uid, integer, profile, inventory
from iceglass_commercial_workface import ORDERS

NAMESPACE=UUID('e8a20231-ec50-4fd5-9902-1c3816fcab81')

@dataclass(frozen=True)
class Mailbox:
    schema:int
    complete:bool
    player:str
    profile:int
    observed_tick:int
    position:tuple
    action:str
    grade:int
    marker:str|None=None
    attacker:str|None=None
    hit_tick:int|None=None

@dataclass(frozen=True)
class Callback:
    # Supplied only by the native registered event observer, not by storage.
    event:str
    player:str
    session:str
    world:str
    tick:int
    native_kind:str
    trigger_value:int|None
    marker:str|None
    serial:str|None
    position:tuple
    authenticated:bool
    grounded:bool
    accepted:bool

class NativeIngress(Authority,Protocol):
    def mailbox(self)->Mailbox|None: ...
    def independent_callback(self,request:Mailbox)->Callback|None: ...

@dataclass(frozen=True)
class Submitted:
    nonce:str
    action:str
    order:Order|None

def exact_feet(position,where):
    return (type(position) is tuple and len(position)==3
            and all(type(x) is float and math.isfinite(x) for x in position)
            and tuple(map(math.floor,position))==where
            and math.dist(position,(where[0]+.5,where[1],where[2]+.5))<=.72)

def nonce(c):
    return str(uuid5(NAMESPACE,'/'.join((c.world,c.session,c.player,c.event))))

def dispatch(journal:Journal, host:NativeIngress)->Submitted:
    # Mailbox itself is only an observation. No grant from a client-issued
    # string, trigger, fabricated storage value, offline session, or tag.
    r=stable(host.mailbox)
    need(type(r) is Mailbox and integer(r.schema,1,1) and r.complete is True
         and uid(r.player) and integer(r.profile,1) and integer(r.observed_tick,0,2147483000)
         and type(r.action) is str and integer(r.grade,0,3),'malformed or incomplete mailbox')
    strike=r.action=='strike'
    where=STANCE if strike else BENCH
    need(exact_feet(r.position,where),'mailbox stance changed')
    c=stable(host.independent_callback,r)
    need(type(c) is Callback and all(uid(s) for s in (c.event,c.player,c.session,c.world))
         and c.player==r.player and c.world==journal.world
         and integer(c.tick,max(0,r.observed_tick-1),r.observed_tick)
         and c.position==where and all(v is True for v in (c.authenticated,c.grounded,c.accepted)),
         'missing independent exact authenticated callback')
    p=profile(host,r.player,where)
    need((p.player,p.session,p.world,p.tick,p.profile_id)==(c.player,c.session,c.world,r.observed_tick,r.profile),
         'callback session, profile or world changed')
    token=nonce(c)
    if strike:
        need(c.native_kind=='direct_interaction_attack' and c.trigger_value is None and
             r.grade==0 and uid(r.marker) and r.marker==c.marker and r.attacker==r.player
             and integer(r.hit_tick,c.tick,c.tick) and uid(c.serial),'native attack correlation failed')
        order=journal.strike(host,Hit(token,c.player,c.session,c.world,c.tick,c.marker,c.serial,STANCE,True,True),expected_profile=p)
    else:
        need(c.native_kind=='plain_owic_order_trigger' and integer(c.trigger_value,1,8) and
             ORDERS[c.trigger_value]==(r.action,r.grade) and
             r.marker is None and r.attacker is None and r.hit_tick is None and c.marker is None,
             'native bench trigger correlation failed')
        i=inventory(host,p)
        if r.action=='issue':
            need(c.serial is None and i.free_slots,'no proven free issue delivery slot')
            order=journal.issue(host,c.player,token,min(i.free_slots),expected_profile=p)
        else:
            need(uid(c.serial) and i.tool is not None and i.tool.serial==c.serial,'native tool serial changed')
            order=journal.forge(host,c.player,token,r.action,r.grade,expected_profile=p)
    # Never clear persistent storage here. Host must separately settle its exact
    # atomic receipt if an order exists, then acknowledge/clear its exact mailbox.
    return Submitted(token,r.action,order)
